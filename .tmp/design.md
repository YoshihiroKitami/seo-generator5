# SEOオウンドメディア作成アプリ - 設計書

## アプリケーション構成

### Djangoアプリ
- **seo**: SEO記事作成の全機能を担当

## URL設計

| URL | ビュー | 説明 |
|-----|--------|------|
| `/` | `article_list` | 記事一覧（トップページ） |
| `/articles/new/` | `article_create` | キーワード入力・記事作成開始 |
| `/articles/<id>/` | `article_detail` | 記事詳細・プレビュー |
| `/articles/<id>/outline/` | `article_outline` | 構成案編集 |
| `/articles/<id>/images/` | `article_images` | 画像生成・選択 |
| `/articles/<id>/content/` | `article_content` | 本文生成・編集 |
| `/articles/<id>/preview/` | `article_preview` | プレビュー確認 |
| `/articles/<id>/export/` | `article_export` | エクスポート |
| `/articles/<id>/delete/` | `article_delete` | 記事削除 |

### API エンドポイント（Ajax用）
| URL | メソッド | 説明 |
|-----|----------|------|
| `/api/generate-outline/` | POST | 構成案生成 |
| `/api/generate-content/` | POST | 本文生成 |
| `/api/generate-images/` | POST | 画像生成 |
| `/api/update-outline/` | POST | 構成案更新 |
| `/api/regenerate-image/<id>/` | POST | 画像再生成 |

## モデル設計

### Article
```python
class Article(models.Model):
    STATUS_CHOICES = [
        ('draft', '下書き'),
        ('outline', '構成案作成中'),
        ('images', '画像生成中'),
        ('content', '本文作成中'),
        ('completed', '完成'),
    ]

    keyword = models.CharField('キーワード', max_length=255)
    title = models.CharField('タイトル', max_length=255, blank=True)
    meta_description = models.TextField('メタディスクリプション', blank=True)
    outline = models.JSONField('構成案', default=list)
    content = models.TextField('本文', blank=True)
    status = models.CharField('ステータス', max_length=20, choices=STATUS_CHOICES, default='draft')
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
    updated_at = models.DateTimeField('更新日時', auto_now=True)
```

### ArticleImage
```python
class ArticleImage(models.Model):
    article = models.ForeignKey(Article, on_delete=models.CASCADE, related_name='images')
    image = models.ImageField('画像', upload_to='article_images/')
    alt_text = models.CharField('代替テキスト', max_length=255, blank=True)
    is_featured = models.BooleanField('アイキャッチ', default=False)
    prompt = models.TextField('生成プロンプト', blank=True)
    created_at = models.DateTimeField('作成日時', auto_now_add=True)
```

## 構成案（outline）のJSON構造

```json
[
    {
        "id": "h2-1",
        "level": "h2",
        "text": "見出し1",
        "children": [
            {
                "id": "h3-1-1",
                "level": "h3",
                "text": "小見出し1-1",
                "children": []
            }
        ]
    }
]
```

## Gemini API連携

### 使用モデル
- テキスト生成: `gemini-3-flash-preview`
- 画像生成: `gemini-3-pro-image-preview`

### 構成案生成プロンプト
```
あなたはSEOに精通したコンテンツプランナーです。
以下のキーワードに対して、SEOに最適化された記事の構成案を作成してください。

キーワード: {keyword}

出力形式: JSON
{
    "title": "記事タイトル",
    "meta_description": "メタディスクリプション（120-160文字）",
    "outline": [
        {"level": "h2", "text": "見出し"},
        ...
    ]
}
```

### 本文生成プロンプト
```
あなたはSEOに精通したライターです。
以下の構成案に基づいて、SEOに最適化された本文を作成してください。

キーワード: {keyword}
タイトル: {title}
構成案: {outline}

Markdown形式で出力してください。
```

### 画像生成プロンプト
```
記事のアイキャッチ画像を生成してください。
テーマ: {keyword}
スタイル: プロフェッショナル、クリーン、モダン
```

## テンプレート構成

```
templates/
└── seo/
    ├── article_list.html      # 記事一覧
    ├── article_create.html    # キーワード入力
    ├── article_outline.html   # 構成案編集
    ├── article_images.html    # 画像生成・選択
    ├── article_content.html   # 本文編集
    ├── article_preview.html   # プレビュー
    └── components/
        ├── _outline_tree.html # 構成案ツリー表示
        └── _image_card.html   # 画像カード
```

## 静的ファイル

### メディアファイル設定
画像アップロード用にMEDIA_ROOTを設定:
```python
MEDIA_URL = '/media/'
MEDIA_ROOT = BASE_DIR / 'media'
```

## エクスポート機能

### ZIPファイル構成
```
article_export.zip
├── article.md           # Markdown本文
├── images/
│   ├── featured.png     # アイキャッチ画像
│   ├── image_1.png
│   └── image_2.png
└── metadata.json        # メタ情報
```

## JavaScript機能

### 構成案編集
- ドラッグ&ドロップによる並び替え（Sortable.js CDN使用）
- 見出しの追加・編集・削除

### リアルタイムプレビュー
- Markdown→HTMLレンダリング（marked.js CDN使用）

### API呼び出し
- fetch APIを使用したAjax通信
- ローディング表示
- エラーハンドリング
