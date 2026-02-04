# Render.com デプロイガイド

このドキュメントでは、Render.comへのDjangoアプリケーションのデプロイ方法を説明します。

## 前提条件

- GitHubまたはGitLabにリポジトリがプッシュされていること
- Render.comのアカウントがあること

## デプロイ手順

1. `build.sh`に実行権限を付与してコミット

   **Linux/macOS:**
   ```bash
   chmod +x build.sh
   git add build.sh
   git commit -m "Add execute permission to build.sh"
   git push
   ```

   **Windows:**
   ```bash
   git add --chmod=+x build.sh
   git commit -m "Add execute permission to build.sh"
   git push
   ```

   > **Note:** Windowsでも`git add --chmod=+x`でGit上に実行権限を記録できます。Render（Linux環境）でデプロイ時に正しく権限が適用されます。

2. Render.comダッシュボードで「New」→「Blueprint」を選択

3. リポジトリを選択して接続

4. 自動的にWebサービスとPostgreSQLデータベースが作成される

## 環境変数

### 自動設定される環境変数

`render.yaml`で以下の環境変数が自動設定されます：

| 変数名 | 説明 |
|--------|------|
| `DATABASE_URL` | PostgreSQLへの接続文字列（自動設定） |
| `SECRET_KEY` | セキュアなランダム値（自動生成） |
| `DEBUG` | `False`（本番環境） |
| `ALLOWED_HOSTS` | `.onrender.com` |

### 手動で追加が必要な環境変数

ローカル開発環境の`.env`ファイルに設定している環境変数のうち、以下のものはRender.comダッシュボードから手動で追加する必要があります。

**AIに確認を依頼する方法:**

デプロイ前に、生成AIに以下のように依頼してください：

> 「ローカルの`.env`ファイルを確認して、Renderに追加が必要な環境変数を教えて」

AIがプロジェクトの`.env`ファイルを読み取り、`render.yaml`で自動設定されない環境変数（APIキーなど）をリストアップして説明します。

**よくある追加が必要な環境変数の例:**

| 変数名 | 説明 | 追加が必要な場合 |
|--------|------|------------------|
| `GOOGLE_API_KEY` | Google AI Studio (Gemini) のAPIキー | Gemini APIを使用している場合 |
| `GOOGLE_APPLICATION_CREDENTIALS` | GCPサービスアカウントのクレデンシャル | Vertex AIやGCPサービスを使用している場合 |

> **Note:** `SECRET_KEY`、`DEBUG`、`DATABASE_URL`、`ALLOWED_HOSTS`は`render.yaml`で自動設定されるため、手動追加は不要です。

### 環境変数の追加手順

1. Render.comダッシュボードでWebサービスを選択
2. 「Environment」タブを開く
3. 「Add Environment Variable」をクリック
4. 変数名と値を入力して保存

これにより、`render.yaml`にコミットせずに機密情報を安全に設定できます。

## 管理者ユーザーの作成

### 無料プランの場合（環境変数を使用）

無料プランではShell機能が利用できないため、環境変数を設定してビルド時に自動作成します。

1. Render.comダッシュボードでWebサービスを選択
2. 「Environment」タブを開く
3. 以下の環境変数を追加：

   | 変数名 | 値 |
   |--------|-----|
   | `DJANGO_SUPERUSER_USERNAME` | 管理者ユーザー名（例: `admin`） |
   | `DJANGO_SUPERUSER_PASSWORD` | 安全なパスワード |

4. 「Manual Deploy」→「Deploy latest commit」でデプロイを実行

ビルド時に`build.sh`が環境変数を読み取り、管理者ユーザーを自動作成します。

> **セキュリティ上の注意:** 管理者ユーザー作成後は、環境変数`DJANGO_SUPERUSER_PASSWORD`を削除することを推奨します。

### 有料プランの場合（Shellを使用）

有料プランではShell機能が利用できるため、コマンドで作成できます。

1. Render.comダッシュボードでWebサービスを選択
2. 「Shell」タブを開く
3. 以下のコマンドを実行：
   ```bash
   cd project
   python manage.py create_admin admin <パスワード>
   ```

## ヘルスチェック

`/healthz/`エンドポイントが設定済みです。

## 参考リンク

- [Render.com Django デプロイガイド](https://render.com/docs/deploy-django)
