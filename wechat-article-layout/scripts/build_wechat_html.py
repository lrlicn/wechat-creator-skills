#!/usr/bin/env python3
"""将常用 Markdown 基础语法转换为微信公众号可复制的内联 HTML。"""

from __future__ import annotations

import argparse
import html
import re
from pathlib import Path


THEME = {
    "text": "#333975",
    "primary": "#4B5CC4",
    "muted": "#7E98DC",
    "surface": "#F2F4FC",
    "border": "#CBD5F2",
}


def inline_text(value: str) -> str:
    """转义文本并处理有限的行内强调语法。"""
    escaped = html.escape(value, quote=False)
    escaped = re.sub(r"`([^`]+)`", r'<code style="padding:2px 5px;background:#F2F4FC;color:#333975;">\1</code>', escaped)
    escaped = re.sub(r"\*\*([^*]+)\*\*", rf'<strong style="color:{THEME["primary"]};">\1</strong>', escaped)
    escaped = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", escaped)
    return escaped


def render_image(alt: str, src: str) -> str:
    """生成带安全尺寸和说明文字的图片块。"""
    safe_alt = html.escape(alt, quote=True)
    safe_src = html.escape(src, quote=True)
    return (
        '<section style="margin:10px 0 8px;overflow:hidden;">'
        f'<img src="{safe_src}" alt="{safe_alt}" '
        'style="display:block;width:100%;max-width:100%;height:auto;">'
        f'<p style="margin:0;color:{THEME["muted"]};font-size:13px;line-height:1.8;text-align:center;">'
        f'{safe_alt}</p></section>'
    )


def render_markdown(source: str) -> str:
    """按行解析标题、段落、列表、引用、图片和分隔线。"""
    output: list[str] = []
    paragraph: list[str] = []
    list_items: list[str] = []
    list_type: str | None = None

    def flush_paragraph() -> None:
        if paragraph:
            text = " ".join(part.strip() for part in paragraph)
            output.append(
                f'<p style="margin:0 0 20px;color:{THEME["text"]};font-size:17px;line-height:2.0;">'
                f"{inline_text(text)}</p>"
            )
            paragraph.clear()

    def flush_list() -> None:
        nonlocal list_type
        if not list_items:
            return
        tag = "ol" if list_type == "ol" else "ul"
        items = "".join(
            f'<li style="margin:0 0 8px;line-height:1.9;">{inline_text(item)}</li>'
            for item in list_items
        )
        output.append(
            f'<{tag} style="margin:0 0 20px;padding-left:1.4em;color:{THEME["text"]};font-size:17px;">{items}</{tag}>'
        )
        list_items.clear()
        list_type = None

    for raw_line in source.splitlines():
        line = raw_line.rstrip()
        if not line.strip():
            flush_paragraph()
            flush_list()
            continue

        image_match = re.fullmatch(r"!\[([^]]*)\]\(([^)]+)\)", line.strip())
        if image_match:
            flush_paragraph()
            flush_list()
            output.append(render_image(image_match.group(1), image_match.group(2)))
            continue

        heading_match = re.match(r"^(#{1,3})\s+(.+)$", line)
        if heading_match:
            flush_paragraph()
            flush_list()
            level = len(heading_match.group(1))
            text = inline_text(heading_match.group(2).strip())
            if level == 1:
                output.append(
                    f'<h1 style="margin:0 0 22px;color:{THEME["text"]};font-size:27px;line-height:1.45;">{text}</h1>'
                )
            else:
                output.append(
                    f'<h{level} style="margin:28px 0 18px;color:{THEME["primary"]};font-size:21px;line-height:1.55;">{text}</h{level}>'
                )
            continue

        if re.fullmatch(r"-{3,}", line.strip()):
            flush_paragraph()
            flush_list()
            output.append(f'<div style="height:1px;margin:22px 0;background:{THEME["border"]};"></div>')
            continue

        quote_match = re.match(r"^>\s?(.*)$", line)
        if quote_match:
            flush_paragraph()
            flush_list()
            output.append(
                f'<blockquote style="margin:0 0 20px;padding:14px 16px;border-left:4px solid {THEME["primary"]};background:{THEME["surface"]};color:{THEME["text"]};line-height:1.9;">{inline_text(quote_match.group(1))}</blockquote>'
            )
            continue

        unordered = re.match(r"^[-*]\s+(.+)$", line)
        ordered = re.match(r"^\d+[.)]\s+(.+)$", line)
        if unordered or ordered:
            flush_paragraph()
            current_type = "ul" if unordered else "ol"
            if list_type and list_type != current_type:
                flush_list()
            list_type = current_type
            list_items.append((unordered or ordered).group(1))
            continue

        flush_list()
        paragraph.append(line)

    flush_paragraph()
    flush_list()
    return "\n".join(output)


def build_document(body: str, title: str) -> str:
    """包装完整 HTML 文档，所有关键样式保持内联。"""
    safe_title = html.escape(title, quote=True)
    return (
        '<!doctype html><html lang="zh-CN"><head><meta charset="UTF-8">'
        '<meta name="viewport" content="width=device-width,initial-scale=1">'
        f"<title>{safe_title}</title></head>"
        f'<body style="margin:0;background:{THEME["surface"]};">'
        f'<main style="box-sizing:border-box;width:100%;max-width:900px;margin:0 auto;padding:24px 18px 36px;background:#FFFFFF;color:{THEME["text"]};font-family:-apple-system,BlinkMacSystemFont,Segoe UI,PingFang SC,Microsoft YaHei,sans-serif;overflow-wrap:anywhere;">'
        f"{body}</main></body></html>"
    )


def main() -> int:
    parser = argparse.ArgumentParser(description="生成公众号基础排版 HTML")
    parser.add_argument("input", type=Path, help="UTF-8 Markdown 文件")
    parser.add_argument("output", type=Path, help="输出 HTML 文件")
    parser.add_argument("--title", default="公众号文章", help="HTML title")
    args = parser.parse_args()

    source = args.input.read_text(encoding="utf-8")
    result = build_document(render_markdown(source), args.title)
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_text(result, encoding="utf-8", newline="\n")
    print(f"已生成：{args.output}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
