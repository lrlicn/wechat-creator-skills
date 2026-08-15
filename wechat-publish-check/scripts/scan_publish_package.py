#!/usr/bin/env python3
"""扫描公众号文章目录中的 HTML、图片引用和明显发布风险。"""

from __future__ import annotations

import argparse
import re
import sys
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlparse


class ImageParser(HTMLParser):
    """收集图片标签，便于做资源存在性检查。"""

    def __init__(self) -> None:
        super().__init__()
        self.images: list[tuple[str, str | None]] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        if tag.lower() != "img":
            return
        values = dict(attrs)
        self.images.append((values.get("src", "") or "", values.get("alt")))


def is_remote(value: str) -> bool:
    """判断图片路径是否为远程地址或内嵌数据。"""
    parsed = urlparse(value)
    return bool(parsed.scheme or value.startswith("//"))


def scan_html(path: Path, root: Path) -> list[tuple[str, str, str]]:
    """检查单个 HTML 文件，返回级别、位置和问题描述。"""
    findings: list[tuple[str, str, str]] = []
    try:
        text = path.read_text(encoding="utf-8")
    except UnicodeDecodeError:
        return [("P0", str(path), "文件不是 UTF-8，无法稳定复制到公众号编辑器")]

    parser = ImageParser()
    try:
        parser.feed(text)
    except Exception as exc:  # pragma: no cover - HTMLParser 的容错兜底
        findings.append(("P0", str(path), f"HTML 解析失败：{exc}"))

    if "<html" not in text.lower() or "<body" not in text.lower():
        findings.append(("P1", str(path), "缺少 html 或 body 根标签，预览工具可能无法正确加载"))
    if re.search(r"<script\b|<link[^>]+stylesheet", text, flags=re.I):
        findings.append(("P0", str(path), "包含脚本或外部样式依赖，不适合直接复制到公众号"))
    if re.search(r"width\s*:\s*\d{4,}px", text, flags=re.I):
        findings.append(("P1", str(path), "存在过大的固定宽度，手机端可能出现横向滚动"))

    for index, (src, alt) in enumerate(parser.images, start=1):
        location = f"{path} 图片#{index}"
        if not src:
            findings.append(("P0", location, "图片缺少 src 路径"))
        if alt is None or not alt.strip():
            findings.append(("P1", location, "图片缺少有意义的 alt 文本"))
        if src and not is_remote(src) and not src.startswith("data:"):
            image_path = (path.parent / src.lstrip("./")).resolve()
            try:
                image_path.relative_to(root.resolve())
            except ValueError:
                findings.append(("P0", location, "图片路径指向文章目录之外，发布时可能泄露本地路径"))
            else:
                if not image_path.exists():
                    findings.append(("P0", location, f"图片资源不存在：{src}"))
    return findings


def main() -> int:
    parser = argparse.ArgumentParser(description="检查公众号文章发布目录")
    parser.add_argument("--root", required=True, type=Path, help="文章目录")
    args = parser.parse_args()
    root = args.root.resolve()
    if not root.exists() or not root.is_dir():
        print(f"P0 {root}: 目录不存在或不是目录")
        return 2

    findings: list[tuple[str, str, str]] = []
    html_files = sorted(root.rglob("*.html"))
    if not html_files:
        findings.append(("P1", str(root), "未找到 HTML 排版稿；如果文章是纯文字，请在结果中说明原因"))
    for path in html_files:
        findings.extend(scan_html(path, root))

    if findings:
        for level, location, message in findings:
            print(f"{level} | {location} | {message}")
    else:
        print("PASS | 未发现可由静态扫描确定的问题")

    return 1 if any(level == "P0" for level, _, _ in findings) else 0


if __name__ == "__main__":
    sys.exit(main())
