"""
Gemini API連携サービス

Google AI Studio（gemini-3-flash-preview, gemini-3-pro-image-preview）を使用して
構成案生成、本文生成、画像生成を行う。
"""

import base64
import json
import logging
import re
from io import BytesIO
from typing import List, Optional, TypedDict

from django.conf import settings
from PIL import Image

import google.generativeai as genai

logger = logging.getLogger(__name__)


class OutlineItem(TypedDict):
    """構成案の見出し項目"""

    id: str
    level: str
    text: str
    children: list


class OutlineResult(TypedDict):
    """構成案生成結果"""

    title: str
    meta_description: str
    outline: List[OutlineItem]


def get_client():
    """Gemini APIクライアントを取得"""
    api_key = settings.GOOGLE_API_KEY
    if not api_key:
        raise ValueError("GOOGLE_API_KEYが設定されていません。.envファイルを確認してください。")
    genai.configure(api_key=api_key)
    return genai


def generate_outline(keyword: str) -> OutlineResult:
    """
    キーワードから構成案を生成する

    Args:
        keyword: SEO対象のキーワード

    Returns:
        タイトル、メタディスクリプション、構成案を含む辞書
    """
    client = get_client()

    prompt = f"""あなたはSEOに精通したコンテンツプランナーです。
以下のキーワードに対して、SEOに最適化された記事の構成案を作成してください。

キーワード: {keyword}

以下の要件を満たしてください：
1. タイトルは32文字以内で、キーワードを含む魅力的なものにする
2. メタディスクリプションは120〜160文字で、記事の概要を説明する
3. 構成案はH2見出しを3〜6個程度、各H2の下にH3見出しを1〜3個程度含める
4. 見出しはSEOを意識しつつ、読者にとって価値のある内容を示す

出力は以下のJSON形式で返してください。他の説明文は不要です。

{{
    "title": "記事タイトル",
    "meta_description": "メタディスクリプション（120-160文字）",
    "outline": [
        {{
            "id": "h2-1",
            "level": "h2",
            "text": "見出し1",
            "children": [
                {{
                    "id": "h3-1-1",
                    "level": "h3",
                    "text": "小見出し1-1",
                    "children": []
                }}
            ]
        }}
    ]
}}"""

    model = client.GenerativeModel("gemini-2.5-flash-preview-05-20")
    response = model.generate_content(prompt)

    # レスポンスからJSONを抽出
    text = response.text
    # コードブロックがある場合は除去
    if "```json" in text:
        text = text.split("```json")[1].split("```")[0]
    elif "```" in text:
        text = text.split("```")[1].split("```")[0]

    result = json.loads(text.strip())
    return result


def generate_content(keyword: str, title: str, outline: list) -> str:
    """
    構成案に基づいて本文を生成する

    Args:
        keyword: SEO対象のキーワード
        title: 記事タイトル
        outline: 構成案（見出しの配列）

    Returns:
        Markdown形式の本文
    """
    client = get_client()

    # 構成案を見やすい形式に変換
    outline_text = _format_outline_for_prompt(outline)

    prompt = f"""あなたはSEOに精通したプロのライターです。
以下の構成案に基づいて、SEOに最適化された記事本文を作成してください。

キーワード: {keyword}
タイトル: {title}

構成案:
{outline_text}

以下の要件を満たしてください：
1. 各見出しの下に適切な本文を記述する（200〜400文字程度）
2. キーワードを自然に散りばめる（キーワード密度2〜3%程度）
3. 読者にとって価値のある具体的な情報を提供する
4. 段落は適切に分け、読みやすい文章にする
5. 必要に応じて箇条書きや番号付きリストを使用する

Markdown形式で出力してください。タイトル（H1）は含めないでください。
見出しはH2、H3を使用してください。"""

    model = client.GenerativeModel("gemini-2.5-flash-preview-05-20")
    response = model.generate_content(prompt)

    return response.text


def _format_outline_for_prompt(outline: list, level: int = 0) -> str:
    """構成案をプロンプト用にフォーマット"""
    result = []
    indent = "  " * level

    for item in outline:
        prefix = "##" if item["level"] == "h2" else "###"
        result.append(f"{indent}{prefix} {item['text']}")

        if item.get("children"):
            result.append(_format_outline_for_prompt(item["children"], level + 1))

    return "\n".join(result)


def generate_images(keyword: str, title: str, count: int = 3) -> List[dict]:
    """
    記事用の画像を生成する

    Args:
        keyword: SEO対象のキーワード
        title: 記事タイトル
        count: 生成する画像の数

    Returns:
        生成された画像情報のリスト（base64エンコードされた画像データを含む）
    """
    client = get_client()

    # 画像生成用のプロンプトを作成
    prompts = [
        f"Professional blog header image for article about {keyword}. Clean, modern, minimalist design. High quality, 16:9 aspect ratio. No text.",
        f"Infographic style illustration explaining {keyword} concepts. Professional, clean design. No text overlays.",
        f"Abstract visualization representing {keyword} theme. Modern, professional style suitable for business blog. No text.",
    ]

    images = []
    model = client.GenerativeModel("gemini-2.0-flash-preview-image-generation")

    for i, prompt in enumerate(prompts[:count]):
        try:
            response = model.generate_content(
                prompt,
                generation_config={
                    "response_mime_type": "image/png",
                },
            )

            # 画像データを取得
            if response.candidates and response.candidates[0].content.parts:
                for part in response.candidates[0].content.parts:
                    if hasattr(part, "inline_data") and part.inline_data:
                        image_data = part.inline_data.data
                        images.append(
                            {
                                "data": base64.b64encode(image_data).decode("utf-8"),
                                "prompt": prompt,
                                "alt_text": f"{keyword}に関する画像 {i + 1}",
                                "mime_type": "image/png",
                            }
                        )
                        break
        except Exception as e:
            logger.error(f"画像生成エラー (プロンプト {i + 1}): {e}")
            continue

    return images


def generate_single_image(prompt: str) -> Optional[dict]:
    """
    単一の画像を生成する

    Args:
        prompt: 画像生成プロンプト

    Returns:
        生成された画像情報、または失敗時はNone
    """
    client = get_client()
    model = client.GenerativeModel("gemini-2.0-flash-preview-image-generation")

    try:
        response = model.generate_content(
            prompt,
            generation_config={
                "response_mime_type": "image/png",
            },
        )

        if response.candidates and response.candidates[0].content.parts:
            for part in response.candidates[0].content.parts:
                if hasattr(part, "inline_data") and part.inline_data:
                    image_data = part.inline_data.data
                    return {
                        "data": base64.b64encode(image_data).decode("utf-8"),
                        "prompt": prompt,
                        "mime_type": "image/png",
                    }
    except Exception as e:
        logger.error(f"画像生成エラー: {e}")
        return None

    return None
