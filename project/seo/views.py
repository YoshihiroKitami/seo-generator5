"""
SEO記事作成アプリのビュー
"""

import base64
import io
import json
import logging
import zipfile
from datetime import datetime

from django.contrib import messages
from django.core.files.base import ContentFile
from django.http import HttpResponse, JsonResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_http_methods, require_POST

from .forms import ContentForm, KeywordForm, OutlineForm
from .models import Article, ArticleImage
from .services import gemini

logger = logging.getLogger(__name__)


def article_list(request):
    """記事一覧"""
    articles = Article.objects.all().order_by("-created_at")
    return render(request, "seo/article_list.html", {"articles": articles})


def article_create(request):
    """キーワード入力・記事作成開始"""
    if request.method == "POST":
        form = KeywordForm(request.POST)
        if form.is_valid():
            keyword = form.cleaned_data["keyword"]
            # 記事を作成
            article = Article.objects.create(keyword=keyword, status="draft")
            messages.success(request, f"キーワード「{keyword}」で記事を作成しました。")
            return redirect("seo:article_outline", pk=article.pk)
    else:
        form = KeywordForm()

    return render(request, "seo/article_create.html", {"form": form})


def article_outline(request, pk):
    """構成案編集"""
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        form = OutlineForm(request.POST, instance=article)
        if form.is_valid():
            form.save()
            messages.success(request, "構成案を保存しました。")
            return redirect("seo:article_images", pk=article.pk)
    else:
        form = OutlineForm(instance=article)

    return render(
        request, "seo/article_outline.html", {"article": article, "form": form}
    )


def article_images(request, pk):
    """画像生成・選択"""
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        # 画像選択の処理
        featured_id = request.POST.get("featured_image")
        if featured_id:
            # すべての画像のis_featuredをFalseに
            article.images.update(is_featured=False)
            # 選択された画像をアイキャッチに設定
            article.images.filter(pk=featured_id).update(is_featured=True)
            messages.success(request, "アイキャッチ画像を設定しました。")

        # ステータスを更新
        article.status = "images"
        article.save()
        return redirect("seo:article_content", pk=article.pk)

    return render(request, "seo/article_images.html", {"article": article})


def article_content(request, pk):
    """本文生成・編集"""
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        form = ContentForm(request.POST, instance=article)
        if form.is_valid():
            article = form.save(commit=False)
            article.status = "content"
            article.save()
            messages.success(request, "本文を保存しました。")
            return redirect("seo:article_preview", pk=article.pk)
    else:
        form = ContentForm(instance=article)

    return render(
        request, "seo/article_content.html", {"article": article, "form": form}
    )


def article_preview(request, pk):
    """プレビュー確認"""
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        article.status = "completed"
        article.save()
        messages.success(request, "記事を完成しました。")
        return redirect("seo:article_list")

    return render(request, "seo/article_preview.html", {"article": article})


def article_detail(request, pk):
    """記事詳細"""
    article = get_object_or_404(Article, pk=pk)
    return render(request, "seo/article_detail.html", {"article": article})


def article_delete(request, pk):
    """記事削除"""
    article = get_object_or_404(Article, pk=pk)

    if request.method == "POST":
        keyword = article.keyword
        article.delete()
        messages.success(request, f"記事「{keyword}」を削除しました。")
        return redirect("seo:article_list")

    return render(request, "seo/article_delete.html", {"article": article})


def article_export(request, pk):
    """記事エクスポート"""
    article = get_object_or_404(Article, pk=pk)

    export_type = request.GET.get("type", "zip")

    if export_type == "md":
        # Markdownファイルのみ
        response = HttpResponse(article.content, content_type="text/markdown")
        filename = f"{article.keyword.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.md"
        response["Content-Disposition"] = f'attachment; filename="{filename}"'
        return response

    # ZIPファイル
    buffer = io.BytesIO()
    with zipfile.ZipFile(buffer, "w", zipfile.ZIP_DEFLATED) as zf:
        # Markdownファイル
        md_content = f"# {article.title}\n\n{article.content}"
        zf.writestr("article.md", md_content)

        # メタデータ
        metadata = {
            "keyword": article.keyword,
            "title": article.title,
            "meta_description": article.meta_description,
            "outline": article.outline,
            "created_at": article.created_at.isoformat(),
            "updated_at": article.updated_at.isoformat(),
        }
        zf.writestr("metadata.json", json.dumps(metadata, ensure_ascii=False, indent=2))

        # 画像ファイル
        for i, image in enumerate(article.images.all()):
            if image.image:
                ext = image.image.name.split(".")[-1]
                filename = f"images/image_{i + 1}.{ext}"
                if image.is_featured:
                    filename = f"images/featured.{ext}"
                zf.writestr(filename, image.image.read())

    buffer.seek(0)
    response = HttpResponse(buffer.read(), content_type="application/zip")
    filename = f"{article.keyword.replace(' ', '_')}_{datetime.now().strftime('%Y%m%d')}.zip"
    response["Content-Disposition"] = f'attachment; filename="{filename}"'
    return response


# ==============================
# API エンドポイント
# ==============================


@require_POST
def api_generate_outline(request):
    """構成案生成API"""
    try:
        data = json.loads(request.body)
        article_id = data.get("article_id")
        article = get_object_or_404(Article, pk=article_id)

        # 構成案を生成
        result = gemini.generate_outline(article.keyword)

        # 記事を更新
        article.title = result.get("title", "")
        article.meta_description = result.get("meta_description", "")
        article.outline = result.get("outline", [])
        article.status = "outline"
        article.save()

        return JsonResponse(
            {
                "success": True,
                "title": article.title,
                "meta_description": article.meta_description,
                "outline": article.outline,
            }
        )
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無効なリクエストです。"}, status=400)
    except ValueError as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)
    except Exception as e:
        logger.error(f"構成案生成エラー: {e}")
        return JsonResponse(
            {"success": False, "error": f"構成案の生成中にエラーが発生しました: {str(e)}"},
            status=500,
        )


@require_POST
def api_generate_content(request):
    """本文生成API"""
    try:
        data = json.loads(request.body)
        article_id = data.get("article_id")
        article = get_object_or_404(Article, pk=article_id)

        # 本文を生成
        content = gemini.generate_content(
            article.keyword, article.title, article.outline
        )

        # 記事を更新
        article.content = content
        article.status = "content"
        article.save()

        return JsonResponse({"success": True, "content": content})
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無効なリクエストです。"}, status=400)
    except ValueError as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)
    except Exception as e:
        logger.error(f"本文生成エラー: {e}")
        return JsonResponse(
            {"success": False, "error": f"本文の生成中にエラーが発生しました: {str(e)}"},
            status=500,
        )


@require_POST
def api_generate_images(request):
    """画像生成API"""
    try:
        data = json.loads(request.body)
        article_id = data.get("article_id")
        article = get_object_or_404(Article, pk=article_id)

        # 画像を生成
        images = gemini.generate_images(article.keyword, article.title)

        # 画像を保存
        saved_images = []
        for i, img_data in enumerate(images):
            # Base64デコード
            image_bytes = base64.b64decode(img_data["data"])

            # ArticleImageを作成
            article_image = ArticleImage(
                article=article,
                alt_text=img_data.get("alt_text", f"画像 {i + 1}"),
                prompt=img_data.get("prompt", ""),
                is_featured=(i == 0),  # 最初の画像をアイキャッチに
            )

            # 画像ファイルを保存
            filename = f"{article.keyword.replace(' ', '_')}_{i + 1}.png"
            article_image.image.save(filename, ContentFile(image_bytes), save=True)

            saved_images.append(
                {
                    "id": article_image.pk,
                    "url": article_image.image.url,
                    "alt_text": article_image.alt_text,
                    "is_featured": article_image.is_featured,
                }
            )

        return JsonResponse({"success": True, "images": saved_images})
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無効なリクエストです。"}, status=400)
    except ValueError as e:
        return JsonResponse({"success": False, "error": str(e)}, status=400)
    except Exception as e:
        logger.error(f"画像生成エラー: {e}")
        return JsonResponse(
            {"success": False, "error": f"画像の生成中にエラーが発生しました: {str(e)}"},
            status=500,
        )


@require_POST
def api_update_outline(request):
    """構成案更新API"""
    try:
        data = json.loads(request.body)
        article_id = data.get("article_id")
        outline = data.get("outline")
        title = data.get("title")
        meta_description = data.get("meta_description")

        article = get_object_or_404(Article, pk=article_id)

        if outline is not None:
            article.outline = outline
        if title is not None:
            article.title = title
        if meta_description is not None:
            article.meta_description = meta_description

        article.save()

        return JsonResponse({"success": True})
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無効なリクエストです。"}, status=400)
    except Exception as e:
        logger.error(f"構成案更新エラー: {e}")
        return JsonResponse(
            {"success": False, "error": str(e)},
            status=500,
        )


@require_POST
def api_regenerate_image(request, image_id):
    """画像再生成API"""
    try:
        data = json.loads(request.body)
        prompt = data.get("prompt")

        image = get_object_or_404(ArticleImage, pk=image_id)

        if not prompt:
            prompt = image.prompt

        # 画像を再生成
        result = gemini.generate_single_image(prompt)

        if result is None:
            return JsonResponse(
                {"success": False, "error": "画像の生成に失敗しました。"}, status=500
            )

        # 画像を更新
        image_bytes = base64.b64decode(result["data"])
        filename = f"{image.article.keyword.replace(' ', '_')}_regenerated.png"
        image.image.save(filename, ContentFile(image_bytes), save=True)
        image.prompt = prompt
        image.save()

        return JsonResponse(
            {"success": True, "url": image.image.url, "prompt": image.prompt}
        )
    except json.JSONDecodeError:
        return JsonResponse({"success": False, "error": "無効なリクエストです。"}, status=400)
    except Exception as e:
        logger.error(f"画像再生成エラー: {e}")
        return JsonResponse(
            {"success": False, "error": str(e)},
            status=500,
        )
