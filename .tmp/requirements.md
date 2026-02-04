# SEOオウンドメディア作成アプリ - 要件定義書

## 概要
キーワードを入力するだけで、SEOに最適化された記事を効率的に作成できるWebアプリケーション。
構成案の作成から画像生成、本文執筆、プレビュー、エクスポートまでを一貫して行える。

## 技術スタック
- **バックエンド**: Django 6.0
- **フロントエンド**: TailwindCSS v4 + daisyUI v5 (CDN)
- **データベース**: SQLite3（開発）/ PostgreSQL（本番）
- **AI API**: Google AI Studio
  - テキスト生成: `gemini-3-flash-preview`
  - 画像生成: `gemini-3-pro-image-preview`

## MVP機能（必須）

### 1. キーワード入力機能
- キーワード入力フォーム
- 入力キーワードに基づく構成案の自動生成

### 2. 構成案作成・編集機能
- 構成案の自動生成（Gemini API）
- 構成案の確認画面
- 見出しの追加・編集・削除
- 見出しの並び替え（ドラッグ&ドロップ）

### 3. 画像生成機能
- AI画像生成（3枚生成）
- 生成画像の確認・選択

### 4. 本文記事作成機能
- 構成案に基づく本文の自動生成
- Markdown形式での出力

### 5. プレビュー機能
- Markdown形式でのリアルタイムプレビュー
- 見出しの適切な表示（H1〜H4）
- 生成画像の表示

### 6. エクスポート機能
- ZIPファイルでの一括ダウンロード（記事+画像）
- MDファイル単体でのダウンロード（テキストのみ）

## 画面遷移フロー

```
1. キーワード入力
      ↓
2. 構成案確認・編集
      ↓
3. 画像生成・確認
      ↓
4. 本文生成・編集
      ↓
5. プレビュー確認
      ↓
6. エクスポート
```

## データモデル

### Article（記事）
- id: 主キー
- keyword: キーワード（CharField）
- title: タイトル（CharField）
- meta_description: メタディスクリプション（TextField）
- outline: 構成案（JSONField）- 見出し構造を保持
- content: 本文（TextField）- Markdown形式
- status: ステータス（CharField）- draft/generating/completed
- created_at: 作成日時（DateTimeField）
- updated_at: 更新日時（DateTimeField）

### ArticleImage（記事画像）
- id: 主キー
- article: 記事（ForeignKey）
- image: 画像ファイル（ImageField）
- alt_text: 代替テキスト（CharField）
- is_featured: アイキャッチかどうか（BooleanField）
- prompt: 生成プロンプト（TextField）
- created_at: 作成日時（DateTimeField）

## API設計

### Gemini API連携
- 構成案生成: キーワードから見出し構造を生成
- 本文生成: 各見出しに対応する本文を生成
- 画像生成: 記事内容に基づく画像を生成

## 非機能要件
- レスポンシブデザイン対応（PC/スマホ）
- 日本語UI
- エラーハンドリング（API呼び出し失敗時）
- ローディング表示（生成中）
