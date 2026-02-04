# Gemini / Antigravity 用開発ガイド

このファイルは Google Gemini CLI / Antigravity 用の設定ファイルです。
共通の開発ガイドは CLAUDE.md からインポートしています。

@/CLAUDE.md

---

## 言語設定
- **日本語出力**: TaskName, TaskSummary, TaskStatus などのタスク進行状況や、思考プロセス（Reasoning/Thought）、ユーザーへの説明は、原則としてすべて日本語で行ってください。

---

## Gemini / Antigravity 固有の設定

以下は Gemini CLI / Antigravity で使用する際の追加情報です。

### コマンド実行環境（プラットフォーム別）

Gemini CLI / Antigravity は基本的に **bash/Linuxコマンド体系** を使用します。

#### Linux / macOS
```bash
# 仮想環境のPythonを直接指定
venv/bin/python project/manage.py migrate
venv/bin/pip install -r requirements.txt
```

#### Windows

**推奨: WSL (Windows Subsystem for Linux) を使用**
```bash
# WSL内ではLinuxと同じコマンドが使用可能
venv/bin/python project/manage.py migrate
```

**PowerShellを使用する場合**

Antigravityがbashコマンドを実行しようとして失敗する場合があります。
その際は、チャットで以下のように指示してください：

> このプロジェクトではPowerShellを使用しています。PowerShellコマンドで実行してください。

PowerShellでのコマンド例：
```powershell
# PowerShell用のパス表記
venv\Scripts\python.exe project\manage.py migrate
venv\Scripts\pip.exe install -r requirements.txt
```

### Antigravity固有の機能

#### ターミナルコマンド自動実行ポリシー

Antigravityの設定で「Terminal Command Auto Execution」ポリシーを選択できます：
- **Ask**: すべてのコマンド実行前に確認を求める（安全）
- **Auto**: 標準的なコマンドは自動実行（推奨）
- **Agent Decides**: エージェントが確認の要否を判断

#### ブラウザ統合

Antigravityはブラウザを統合しており、開発サーバーの動作確認が可能です。
`~/.gemini/antigravity/browserAllowlist.txt` でアクセス許可するURLを設定できます。

### 「初期セットアップ」コマンド

ユーザーが「**初期セットアップ**」と入力した場合、CLAUDE.md の手順に従って自動実行してください。

**Windowsの場合の注意点**:
- WSL使用時: Linuxコマンドをそのまま使用
- PowerShell使用時: パス区切りを `\` に変更し、実行ファイルに `.exe` を付ける

### Gemini API の利用

このプロジェクトでGemini APIを使用する場合は、`docs/gemini-setup.md` を参照してください。
