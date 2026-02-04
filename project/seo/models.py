from django.db import models


class Article(models.Model):
    """SEO記事モデル"""

    STATUS_CHOICES = [
        ("draft", "下書き"),
        ("outline", "構成案作成中"),
        ("images", "画像生成中"),
        ("content", "本文作成中"),
        ("completed", "完成"),
    ]

    keyword = models.CharField("キーワード", max_length=255)
    title = models.CharField("タイトル", max_length=255, blank=True)
    meta_description = models.TextField("メタディスクリプション", blank=True)
    outline = models.JSONField("構成案", default=list)
    content = models.TextField("本文", blank=True)
    status = models.CharField(
        "ステータス", max_length=20, choices=STATUS_CHOICES, default="draft"
    )
    created_at = models.DateTimeField("作成日時", auto_now_add=True)
    updated_at = models.DateTimeField("更新日時", auto_now=True)

    class Meta:
        verbose_name = "記事"
        verbose_name_plural = "記事"
        ordering = ["-created_at"]

    def __str__(self):
        return self.title or self.keyword

    def get_status_display_class(self):
        """ステータスに応じたCSSクラスを返す"""
        status_classes = {
            "draft": "badge-ghost",
            "outline": "badge-info",
            "images": "badge-warning",
            "content": "badge-primary",
            "completed": "badge-success",
        }
        return status_classes.get(self.status, "badge-ghost")


class ArticleImage(models.Model):
    """記事画像モデル"""

    article = models.ForeignKey(
        Article, on_delete=models.CASCADE, related_name="images", verbose_name="記事"
    )
    image = models.ImageField("画像", upload_to="article_images/")
    alt_text = models.CharField("代替テキスト", max_length=255, blank=True)
    is_featured = models.BooleanField("アイキャッチ", default=False)
    prompt = models.TextField("生成プロンプト", blank=True)
    created_at = models.DateTimeField("作成日時", auto_now_add=True)

    class Meta:
        verbose_name = "記事画像"
        verbose_name_plural = "記事画像"
        ordering = ["-is_featured", "-created_at"]

    def __str__(self):
        return f"{self.article.keyword} - {self.alt_text or '画像'}"
