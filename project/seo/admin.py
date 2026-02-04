from django.contrib import admin

from .models import Article, ArticleImage


class ArticleImageInline(admin.TabularInline):
    """記事画像のインライン表示"""

    model = ArticleImage
    extra = 0
    fields = ("image", "alt_text", "is_featured", "prompt")
    readonly_fields = ("prompt",)


@admin.register(Article)
class ArticleAdmin(admin.ModelAdmin):
    """記事の管理画面"""

    list_display = ("keyword", "title", "status", "created_at", "updated_at")
    list_filter = ("status", "created_at")
    search_fields = ("keyword", "title", "content")
    readonly_fields = ("created_at", "updated_at")
    inlines = [ArticleImageInline]
    fieldsets = (
        ("基本情報", {"fields": ("keyword", "title", "meta_description", "status")}),
        ("構成案", {"fields": ("outline",), "classes": ("collapse",)}),
        ("本文", {"fields": ("content",), "classes": ("collapse",)}),
        ("日時", {"fields": ("created_at", "updated_at")}),
    )


@admin.register(ArticleImage)
class ArticleImageAdmin(admin.ModelAdmin):
    """記事画像の管理画面"""

    list_display = ("article", "alt_text", "is_featured", "created_at")
    list_filter = ("is_featured", "created_at")
    search_fields = ("alt_text", "prompt")
    readonly_fields = ("created_at",)
