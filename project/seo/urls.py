from django.urls import path

from . import views

app_name = "seo"

urlpatterns = [
    # 記事管理
    path("", views.article_list, name="article_list"),
    path("articles/new/", views.article_create, name="article_create"),
    path("articles/<int:pk>/", views.article_detail, name="article_detail"),
    path("articles/<int:pk>/outline/", views.article_outline, name="article_outline"),
    path("articles/<int:pk>/images/", views.article_images, name="article_images"),
    path("articles/<int:pk>/content/", views.article_content, name="article_content"),
    path("articles/<int:pk>/preview/", views.article_preview, name="article_preview"),
    path("articles/<int:pk>/export/", views.article_export, name="article_export"),
    path("articles/<int:pk>/delete/", views.article_delete, name="article_delete"),
    # API
    path("api/generate-outline/", views.api_generate_outline, name="api_generate_outline"),
    path("api/generate-content/", views.api_generate_content, name="api_generate_content"),
    path("api/generate-images/", views.api_generate_images, name="api_generate_images"),
    path("api/update-outline/", views.api_update_outline, name="api_update_outline"),
    path("api/regenerate-image/<int:image_id>/", views.api_regenerate_image, name="api_regenerate_image"),
]
