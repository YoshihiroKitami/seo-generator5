#!/usr/bin/env python3
"""
zipファイルを展開するスクリプト

unzipコマンドがインストールされていない環境でも、
Pythonの標準ライブラリのみでzipファイルを展開できます。

Usage:
    python scripts/unzip.py <zipファイル> [展開先ディレクトリ]

Examples:
    # カレントディレクトリに展開
    python scripts/unzip.py archive.zip

    # 指定ディレクトリに展開
    python scripts/unzip.py archive.zip ./output

    # 絶対パスで指定
    python scripts/unzip.py /path/to/archive.zip /path/to/output
"""

import sys
import zipfile
from pathlib import Path


def unzip(zip_path: str, dest_path: str | None = None) -> None:
    """
    zipファイルを展開する

    Args:
        zip_path: 展開するzipファイルのパス
        dest_path: 展開先ディレクトリ（省略時はカレントディレクトリ）
    """
    zip_file = Path(zip_path)

    # zipファイルの存在確認
    if not zip_file.exists():
        print(f"エラー: ファイルが見つかりません: {zip_path}", file=sys.stderr)
        sys.exit(1)

    # zipファイルかどうかの確認
    if not zipfile.is_zipfile(zip_file):
        print(f"エラー: 有効なzipファイルではありません: {zip_path}", file=sys.stderr)
        sys.exit(1)

    # 展開先ディレクトリの決定
    if dest_path:
        dest_dir = Path(dest_path)
    else:
        dest_dir = Path.cwd()

    # 展開先ディレクトリの作成
    dest_dir.mkdir(parents=True, exist_ok=True)

    print(f"展開中: {zip_file.name}")
    print(f"展開先: {dest_dir.resolve()}")

    try:
        with zipfile.ZipFile(zip_file, "r") as zf:
            # ファイル一覧を取得
            file_list = zf.namelist()
            total_files = len(file_list)

            print(f"ファイル数: {total_files}")
            print("-" * 40)

            # ファイルを展開
            for i, file_name in enumerate(file_list, 1):
                zf.extract(file_name, dest_dir)
                # 進捗表示（ディレクトリは除く）
                if not file_name.endswith("/"):
                    print(f"  [{i}/{total_files}] {file_name}")

            print("-" * 40)
            print(f"完了: {total_files}個のファイルを展開しました")

    except zipfile.BadZipFile:
        print(f"エラー: zipファイルが破損しています: {zip_path}", file=sys.stderr)
        sys.exit(1)
    except PermissionError as e:
        print(f"エラー: 書き込み権限がありません: {e}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"エラー: 展開中に問題が発生しました: {e}", file=sys.stderr)
        sys.exit(1)


def show_usage() -> None:
    """使用方法を表示"""
    print("使用方法: python scripts/unzip.py <zipファイル> [展開先ディレクトリ]")
    print()
    print("例:")
    print("  python scripts/unzip.py archive.zip")
    print("  python scripts/unzip.py archive.zip ./output")


def main():
    """メイン処理"""
    # 引数チェック
    if len(sys.argv) < 2:
        print("エラー: zipファイルを指定してください", file=sys.stderr)
        print()
        show_usage()
        sys.exit(1)

    if sys.argv[1] in ("-h", "--help"):
        show_usage()
        sys.exit(0)

    zip_path = sys.argv[1]
    dest_path = sys.argv[2] if len(sys.argv) > 2 else None

    unzip(zip_path, dest_path)


if __name__ == "__main__":
    main()
