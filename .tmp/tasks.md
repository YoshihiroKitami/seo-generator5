# SEOオウンドメディア作成アプリ - タスク一覧

## フェーズ1: 基盤構築

### 1.1 Djangoアプリの作成
- [x] seoアプリを作成
- [x] settings.pyにアプリを追加
- [x] MEDIA設定を追加

### 1.2 モデルの実装
- [x] Articleモデルの作成
- [x] ArticleImageモデルの作成
- [x] マイグレーションの実行

### 1.3 requirements.txtの更新
- [x] google-generativeaiパッケージの追加
- [x] Pillowの追加（画像処理用）

## フェーズ2: ビュー・URL・フォームの実装

### 2.1 URLルーティング
- [x] seo/urls.pyの作成
- [x] config/urls.pyへの組み込み

### 2.2 ビュー関数の実装
- [x] article_list: 記事一覧
- [x] article_create: キーワード入力・記事作成
- [x] article_outline: 構成案編集
- [x] article_images: 画像生成・選択
- [x] article_content: 本文生成・編集
- [x] article_preview: プレビュー
- [x] article_export: エクスポート
- [x] article_delete: 記事削除

### 2.3 APIビューの実装
- [x] generate_outline_api: 構成案生成API
- [x] generate_content_api: 本文生成API
- [x] generate_images_api: 画像生成API
- [x] update_outline_api: 構成案更新API

## フェーズ3: テンプレートの実装

### 3.1 基本テンプレート
- [x] seo/article_list.html
- [x] seo/article_create.html
- [x] seo/article_outline.html
- [x] seo/article_images.html
- [x] seo/article_content.html
- [x] seo/article_preview.html

## フェーズ4: Gemini API連携

### 4.1 サービス層の実装
- [x] seo/services/gemini.py: Gemini API連携
  - [x] 構成案生成機能
  - [x] 本文生成機能
  - [x] 画像生成機能

## フェーズ5: エクスポート機能

### 5.1 エクスポート機能の実装
- [x] ZIPファイル生成
- [x] Markdownファイル出力
- [x] 画像ファイルのバンドル

## フェーズ6: 動作確認

### 6.1 テスト
- [ ] 各画面の動作確認
- [ ] API呼び出しの確認
- [ ] エクスポート機能の確認
