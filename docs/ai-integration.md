# 生成AI組み込みガイド

このドキュメントでは、DjangoプロジェクトにGemini、OpenAI等の生成AIを組み込む方法を説明します。

## デフォルトプロバイダー

**このプロジェクトでは、特に指定がない場合はGeminiをデフォルトのAIプロバイダーとして使用します。**

理由：
- 100万〜200万トークンの長いコンテキスト対応
- Google AI Studioで手軽に始められる
- コストパフォーマンスに優れる

## 推奨モデル一覧

### Gemini（Google）

| モデルID | 特徴 | 推奨用途 | コンテキスト長 |
|---------|------|---------|--------------|
| **`gemini-3-pro-preview`** | 最新・最高性能 | デフォルト | 100万トークン |
| `gemini-2.5-pro` | 安定版・高性能 | 無料版使用時の代替 | 200万トークン |
| `gemini-2.5-flash` | 高速・低コスト・高性能のバランス | コスト重視の本番環境 | 100万トークン |

**デフォルト**: `gemini-3-pro-preview`

**重要**: `gemini-3-pro-preview`は有料モデルです。Google AI Studioの無料版を使用している場合は、`gemini-2.5-pro`に切り替えてください。

**⚠️ 使用禁止モデル**: `gemini-2.0-flash`、`gemini-1.5-pro`、`gemini-1.5-flash`などの旧バージョンは使用しないでください。必ず`gemini-3-pro-preview`、`gemini-2.5-pro`、`gemini-2.5-flash`のいずれかを使用してください。

**認証方法**:
- Google AI Studio: `GOOGLE_API_KEY`（APIキー）
- Vertex AI: `GOOGLE_APPLICATION_CREDENTIALS`（サービスアカウント）

詳細は[Gemini API利用ガイド](gemini-setup.md)を参照してください。

### OpenAI

| モデルID | 特徴 | 推奨用途 | コンテキスト長 |
|---------|------|---------|--------------|
| **`gpt-5`** | 最新・最高性能（2025年8月リリース） | デフォルト | 272Kトークン |
| `gpt-5-mini` | 高速・低コスト | コスト重視の本番環境 | 272Kトークン |
| `gpt-5-nano` | 超軽量・超低コスト | 簡易タスク | 272Kトークン |
| `o3-mini` | 推論特化（最新） | 推論タスク | - |
| `o4-mini` | 推論特化（軽量・高速） | コスト重視の推論タスク | - |

**デフォルト**: `gpt-5`

**重要**: GPT-5は前世代モデルを大幅に上回る性能を持ち、特に数学（AIME 2025で94.6%）、コーディング（SWE-bench Verifiedで74.9%）で優れた結果を出しています。ハルシネーションも約45%減少しています。

**認証方法**: `OPENAI_API_KEY`（APIキー）

## 推奨Pythonライブラリ

### Gemini（Google）

```bash
# Google AI Studio用
pip install google-generativeai

# Vertex AI用
pip install google-cloud-aiplatform
```

または`requirements.txt`に追加：

```
google-generativeai
# または
google-cloud-aiplatform
```

### OpenAI

```bash
pip install openai
```

または`requirements.txt`に追加：

```
openai
```

## 環境変数設定

`.env`ファイルに以下を追加：

```env
# Gemini（Google AI Studio）
GOOGLE_API_KEY=your-google-api-key-here

# Gemini（Vertex AI）
GOOGLE_APPLICATION_CREDENTIALS=google-credentials.json

# OpenAI
OPENAI_API_KEY=your-openai-api-key-here
```

## 基本的な使用例

### Gemini

```python
import os
import google.generativeai as genai

# APIキーを設定
genai.configure(api_key=os.environ.get('GOOGLE_API_KEY'))

# モデルを使用
model = genai.GenerativeModel('gemini-3-pro-preview')
response = model.generate_content("こんにちは")
print(response.text)
```

詳細なサンプルコードは[Gemini API利用ガイド](gemini-setup.md)を参照してください。

### OpenAI

```python
import os
from openai import OpenAI

# クライアントを初期化
client = OpenAI(api_key=os.environ.get('OPENAI_API_KEY'))

# チャット補完
response = client.chat.completions.create(
    model="gpt-5",
    messages=[
        {"role": "user", "content": "こんにちは"}
    ]
)
print(response.choices[0].message.content)
```

## コスト最適化のヒント

### モデル選択

- **開発・テスト環境**: 軽量モデル（`gemini-2.5-flash`, `gpt-5-mini`）
- **本番環境**: 用途に応じて選択
  - 一般的なタスク: 軽量モデル（`gpt-5-mini`, `gemini-2.5-flash`）
  - 複雑なタスク: 高性能モデル（`gemini-3-pro-preview`, `gpt-5`）
  - 推論タスク: 推論特化モデル（`o3-mini`, `o4-mini`）

### トークン数の最適化

- 不要な履歴を含めない
- プロンプトを簡潔にする
- 出力長を制限する（`max_tokens`パラメータ）

### キャッシュ活用

- 繰り返し使用するプロンプトはキャッシュを検討
- データベースに結果を保存して再利用

## MarkdownレンダリングとHTML表示

### 生成AIの出力形式

生成AIの出力テキストは**Markdown形式**であることが多いため、HTML画面に表示する際は以下の対応が必要です。

### Markdownライブラリの導入

Pythonで最も使われているMarkdownライブラリは`markdown`です：

```bash
# Linux/macOS
venv/bin/pip install markdown

# Windows (Git Bash)
venv/Scripts/pip.exe install markdown
```

または`requirements.txt`に追加：

```
markdown
```

### 基本的な使用例

```python
import markdown

# AIからのMarkdownテキスト
ai_response = """
# タイトル

これは**太字**です。
これは*斜体*です。

- リスト項目1
- リスト項目2
"""

# HTMLに変換
html_content = markdown.markdown(ai_response)

# テンプレートに渡す
context = {
    'ai_response_html': html_content
}
```

### テンプレートでの表示

```html
{% extends "base_sidebar.html" %}

{% block content %}
<div class="prose max-w-none">
    {{ ai_response_html|safe }}
</div>
{% endblock %}
```

### スタイリングの重要性

**重要**: MarkdownをHTMLに変換しただけでは、見出しやリストなどの装飾が適用されません。TailwindCSSの`prose`クラスを使用することで、自動的に適切なスタイルが適用されます。

#### TailwindCSSのproseクラス

`base.html`または`base_sidebar.html`には既にTailwind Typography（`@tailwindcss/typography`）が含まれていないため、以下のいずれかの方法でスタイルを適用してください：

**方法1: CDN経由でTypography pluginを追加（推奨）**

`base.html`または個別テンプレートの`<head>`内に追加：

```html
<script src="https://cdn.jsdelivr.net/npm/@tailwindcss/typography@0.5/dist/index.min.js"></script>
```

その後、テンプレートで：

```html
<div class="prose prose-slate max-w-none">
    {{ ai_response_html|safe }}
</div>
```

**方法2: カスタムCSSで最低限のスタイルを適用**

個別テンプレートまたはbase.htmlの`<style>`内に追加：

```html
<style>
.markdown-content h1 {
    font-size: 2em;
    font-weight: bold;
    margin-top: 1em;
    margin-bottom: 0.5em;
}
.markdown-content h2 {
    font-size: 1.5em;
    font-weight: bold;
    margin-top: 0.8em;
    margin-bottom: 0.4em;
}
.markdown-content h3 {
    font-size: 1.25em;
    font-weight: bold;
    margin-top: 0.6em;
    margin-bottom: 0.3em;
}
.markdown-content p {
    margin-bottom: 1em;
}
/* リストの基本スタイル */
.markdown-content ul,
.markdown-content ol {
    margin-left: 1.5em;
    margin-bottom: 1em;
    padding-left: 1em;
}
.markdown-content ul {
    list-style-type: disc;
    list-style-position: outside;
}
.markdown-content ol {
    list-style-type: decimal;
    list-style-position: outside;
}
.markdown-content li {
    margin-bottom: 0.5em;
    padding-left: 0.25em;
}
/* ネストされたリスト */
.markdown-content ul ul,
.markdown-content ol ul {
    list-style-type: circle;
    margin-top: 0.5em;
    margin-bottom: 0.5em;
}
.markdown-content ul ul ul,
.markdown-content ol ul ul {
    list-style-type: square;
}
.markdown-content ol ol,
.markdown-content ul ol {
    margin-top: 0.5em;
    margin-bottom: 0.5em;
}
.markdown-content strong {
    font-weight: bold;
}
.markdown-content em {
    font-style: italic;
}
.markdown-content code {
    background-color: #f3f4f6;
    padding: 0.2em 0.4em;
    border-radius: 0.25em;
    font-family: monospace;
}
.markdown-content pre {
    background-color: #f3f4f6;
    padding: 1em;
    border-radius: 0.5em;
    overflow-x: auto;
    margin-bottom: 1em;
}
.markdown-content pre code {
    background-color: transparent;
    padding: 0;
}
</style>

<div class="markdown-content">
    {{ ai_response_html|safe }}
</div>
```

### 推奨事項

- **セキュリティ**: `|safe`フィルタを使用する前に、ユーザー入力が含まれていないことを確認してください
- **文字サイズ**: 見出し（h1〜h3）は必ず適切なサイズに設定
- **装飾**: 太字（`<strong>`）、斜体（`<em>`）は視認性向上のため必須
- **リスト**: `list-style-type`、`list-style-position`、`padding-left`、`margin-left`を設定して箇条書きや番号付きリストを正しく表示（TailwindCSSのリセットCSSにより、これらを明示的に指定しないと行頭文字や字下げが表示されません）
- **コードブロック**: 背景色と等幅フォントで読みやすく

## セキュリティのベストプラクティス

1. **APIキーの管理**
   - APIキーは`.env`ファイルで管理
   - **絶対にGitにコミットしない**（`.gitignore`に含まれています）
   - 本番環境では環境変数として設定

2. **ユーザー入力の検証**
   - ユーザー入力を検証・サニタイズする
   - プロンプトインジェクション攻撃に注意

3. **レート制限**
   - APIの利用制限を設定
   - 過度なリクエストを防ぐ

4. **エラーハンドリング**
   - API呼び出しは必ずtry-exceptでラップ
   - エラーメッセージをユーザーに適切に表示

5. **Markdown表示時のセキュリティ**
   - AIの出力のみを表示する場合は`|safe`を使用可能
   - ユーザー入力が混在する場合は、XSS攻撃を防ぐため`bleach`などでサニタイズ

## トラブルシューティング

### APIキーが無効というエラーが出る

- APIキーが正しく設定されているか確認してください
- `.env`ファイルが正しく読み込まれているか確認してください
- 各プロバイダーの管理画面でAPIキーが有効化されているか確認してください

### モジュールが見つからないというエラーが出る

必要なパッケージがインストールされているか確認してください：

```bash
# Linux/macOS
venv/bin/pip install google-generativeai openai

# Windows (Git Bash)
venv/Scripts/pip.exe install google-generativeai openai
```

### レート制限エラーが出る

無料枠の制限に達した可能性があります。少し時間を置いてから再試行するか、有料プランへのアップグレードを検討してください。

## 参考リンク

### Gemini
- [Google AI Studio](https://aistudio.google.com/)
- [Google AI Python SDK ドキュメント](https://ai.google.dev/tutorials/python_quickstart)
- [Vertex AI ドキュメント](https://cloud.google.com/vertex-ai/docs)

### OpenAI
- [OpenAI Platform](https://platform.openai.com/)
- [OpenAI Python SDK ドキュメント](https://github.com/openai/openai-python)
- [OpenAI API リファレンス](https://platform.openai.com/docs/api-reference)
