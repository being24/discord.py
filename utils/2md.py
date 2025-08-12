#!/usr/bin/env python3
"""
discord.py documentation RST to Markdown converter
Pandocを使用してRestructuredTextファイルをMarkdownに変換
from: https://gist.github.com/kota113/64ceab51471207d97c0e96a90dce32e7
BY kota113
"""

import os
import subprocess
import shutil
from pathlib import Path
import re


def convert_with_pandoc(rst_file, output_file):
    """Pandocを使用してRSTをMarkdownに変換"""
    try:
        # pandocコマンドを実行
        result = subprocess.run(
            [
                "pandoc",
                "-f",
                "rst",
                "-t",
                "gfm",  # GitHub Flavored Markdown
                "--wrap=none",  # 行の折り返しを無効化
                str(rst_file),
                "-o",
                str(output_file),
            ],
            capture_output=True,
            text=True,
            check=True,
        )
        return True, None
    except subprocess.CalledProcessError as e:
        return False, f"Pandoc error: {e.stderr}"
    except FileNotFoundError:
        return False, "Pandoc not found. Please install pandoc."


def post_process_markdown(md_content):
    """Markdownの後処理"""
    # Sphinxディレクティブの調整
    md_content = re.sub(r":::\s*\{[^}]*\}", "", md_content)  # sphinx directives
    md_content = re.sub(r":doc:`([^`]+)`", r"[\1](\1.md)", md_content)  # doc links
    md_content = re.sub(r":ref:`([^`]+)`", r"[\1](#\1)", md_content)  # ref links
    md_content = re.sub(r":exc:`([^`]+)`", r"`\1`", md_content)  # exception refs
    md_content = re.sub(r":class:`([^`]+)`", r"`\1`", md_content)  # class refs
    md_content = re.sub(r":func:`([^`]+)`", r"`\1`", md_content)  # function refs
    md_content = re.sub(r":meth:`([^`]+)`", r"`\1`", md_content)  # method refs
    md_content = re.sub(r":attr:`([^`]+)`", r"`\1`", md_content)  # attribute refs

    return md_content


def convert_rst_to_markdown(docs_dir="docs", output_dir="docs_markdown"):
    """RSTファイルをMarkdownに変換"""

    # 出力ディレクトリを作成
    output_path = Path(output_dir)
    output_path.mkdir(exist_ok=True)

    docs_path = Path(docs_dir)

    # .rstファイルを検索
    rst_files = list(docs_path.glob("**/*.rst"))
    print(f"Found {len(rst_files)} RST files")

    success_count = 0
    error_count = 0

    for rst_file in rst_files:
        # 相対パスを保持
        relative_path = rst_file.relative_to(docs_path)
        output_file = output_path / relative_path.with_suffix(".md")

        # 出力ディレクトリを作成
        output_file.parent.mkdir(parents=True, exist_ok=True)

        print(f"Converting: {rst_file}")

        # Pandocで変換を試行
        success, error = convert_with_pandoc(rst_file, output_file)

        if success:
            # 後処理
            try:
                with open(output_file, "r", encoding="utf-8") as f:
                    content = f.read()

                processed_content = post_process_markdown(content)

                with open(output_file, "w", encoding="utf-8") as f:
                    f.write(processed_content)

                print(f"  ✓ Converted: {relative_path}")
                success_count += 1
            except Exception as e:
                print(f"  ✗ Post-processing failed: {e}")
                error_count += 1
        else:
            print(f"  ✗ Conversion failed: {error}")
            error_count += 1

    print(f"\nConversion results: {success_count} success, {error_count} errors")

    # 画像とスタティックファイルをコピー
    copy_assets(docs_path, output_path)


def copy_assets(docs_path, output_path):
    """画像やスタティックファイルをコピー"""

    assets_to_copy = ["images", "_static"]

    for asset_dir in assets_to_copy:
        src = docs_path / asset_dir
        if src.exists():
            try:
                dst = output_path / asset_dir
                if dst.exists():
                    shutil.rmtree(dst)
                shutil.copytree(src, dst)
                print(f"Copied assets: {asset_dir}")
            except Exception as e:
                print(f"Failed to copy {asset_dir}: {e}")


def main():
    """メイン関数"""
    print("discord.py Documentation Converter")
    print("RST → Markdown")
    print("-" * 40)

    # Pandocの確認
    try:
        result = subprocess.run(
            ["pandoc", "--version"], capture_output=True, text=True, check=True
        )
        print(f"Using Pandoc: {result.stdout.split()[1]}")
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("Error: Pandoc not found!")
        print("Please install pandoc: https://pandoc.org/installing.html")
        return

    print()
    convert_rst_to_markdown()

    print("\nConversion completed!")
    print("Output directory: docs_markdown/")


if __name__ == "__main__":
    main()
