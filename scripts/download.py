#!/usr/bin/env python3
"""
ファイルをダウンロードするスクリプト

curlやwgetがインストールされていない環境でも、
Pythonの標準ライブラリのみでファイルをダウンロードできます。

Usage:
    python scripts/download.py <URL> [保存先ファイル名]

Examples:
    # URLからファイル名を自動取得して保存
    python scripts/download.py https://example.com/file.zip

    # 保存先ファイル名を指定
    python scripts/download.py https://example.com/file.zip myfile.zip

    # リダイレクト先からダウンロード（自動追跡）
    python scripts/download.py https://github.com/user/repo/releases/download/v1.0/file.zip
"""

import sys
import urllib.request
import urllib.error
from pathlib import Path
from urllib.parse import urlparse, unquote


def get_filename_from_url(url: str) -> str:
    """URLからファイル名を取得"""
    parsed = urlparse(url)
    path = unquote(parsed.path)
    filename = Path(path).name
    return filename if filename else "downloaded_file"


def download(url: str, dest_path: str | None = None) -> None:
    """
    URLからファイルをダウンロードする

    Args:
        url: ダウンロードするURL
        dest_path: 保存先ファイル名（省略時はURLから自動取得）
    """
    # 保存先ファイル名の決定
    if dest_path:
        filename = dest_path
    else:
        filename = get_filename_from_url(url)

    print(f"ダウンロード中: {url}")
    print(f"保存先: {filename}")

    try:
        # リダイレクトを自動追跡してダウンロード
        request = urllib.request.Request(
            url,
            headers={
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
            },
        )

        with urllib.request.urlopen(request, timeout=60) as response:
            # Content-Lengthがあれば表示
            content_length = response.headers.get("Content-Length")
            if content_length:
                size_mb = int(content_length) / (1024 * 1024)
                print(f"ファイルサイズ: {size_mb:.2f} MB")

            # ファイルに保存
            with open(filename, "wb") as f:
                # チャンク単位で読み込み（大きなファイル対応）
                chunk_size = 8192
                downloaded = 0
                while True:
                    chunk = response.read(chunk_size)
                    if not chunk:
                        break
                    f.write(chunk)
                    downloaded += len(chunk)

                    # 進捗表示
                    if content_length:
                        percent = (downloaded / int(content_length)) * 100
                        print(f"\r進捗: {percent:.1f}%", end="", flush=True)

            if content_length:
                print()  # 改行

        print(f"完了: {filename} をダウンロードしました")

    except urllib.error.HTTPError as e:
        print(f"エラー: HTTPエラー {e.code} - {e.reason}", file=sys.stderr)
        sys.exit(1)
    except urllib.error.URLError as e:
        print(f"エラー: URLエラー - {e.reason}", file=sys.stderr)
        sys.exit(1)
    except TimeoutError:
        print("エラー: タイムアウトしました", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"エラー: ダウンロード中に問題が発生しました: {e}", file=sys.stderr)
        sys.exit(1)


def show_usage() -> None:
    """使用方法を表示"""
    print("使用方法: python scripts/download.py <URL> [保存先ファイル名]")
    print()
    print("例:")
    print("  python scripts/download.py https://example.com/file.zip")
    print("  python scripts/download.py https://example.com/file.zip myfile.zip")


def main():
    """メイン処理"""
    # 引数チェック
    if len(sys.argv) < 2:
        print("エラー: URLを指定してください", file=sys.stderr)
        print()
        show_usage()
        sys.exit(1)

    if sys.argv[1] in ("-h", "--help"):
        show_usage()
        sys.exit(0)

    url = sys.argv[1]
    dest_path = sys.argv[2] if len(sys.argv) > 2 else None

    # URLの検証（簡易的）
    if not url.startswith(("http://", "https://")):
        print(f"エラー: 無効なURL: {url}", file=sys.stderr)
        print("URLは http:// または https:// で始まる必要があります", file=sys.stderr)
        sys.exit(1)

    download(url, dest_path)


if __name__ == "__main__":
    main()
