import re
from typing import List, Dict, Any
from uuid import uuid4


def html_to_md(text: str) -> str:
    text = re.sub(r"<b>(.*?)</b>", r"**\1**", text)
    text = re.sub(r"<i>(.*?)</i>", r"*\1*", text)
    text = re.sub(r"<br ?/?>", "\n", text)
    return text.strip()


def render_list(items: List[Dict[str, Any]], style: str, level: int = 0) -> str:
    md_lines = []
    indent = "    " * level
    for i, item in enumerate(items):
        prefix = f"{i+1}." if style == "ordered" else "-"
        line = f"{indent}{prefix} {html_to_md(item['content'])}"
        md_lines.append(line)

        if item.get("items"):
            md_lines.append("")  # Пустая строка перед подсписком
            md_lines.append(render_list(item["items"], style, level + 1))
            md_lines.append("")  # Пустая строка после подсписка

    return "\n".join(md_lines)


def editorjs_to_markdown(blocks: List[Dict[str, Any]]) -> str:
    output = []
    for block in blocks:
        btype = block["type"]
        data = block["data"]

        if btype == "header":
            level = data.get("level", 1)
            output.append(f"{'#' * level} {html_to_md(data['text'])}")

        elif btype == "paragraph":
            output.append(html_to_md(data["text"]))

        elif btype == "list":
            output.append(render_list(data["items"], data["style"]))

        output.append("")

    return "\n".join(output).strip()


def generate_id():
    return uuid4().hex[:12]


def markdown_to_html(text):
    text = re.sub(r"\*\*(.*?)\*\*", r"<b>\1</b>", text)
    text = re.sub(r"\*(.*?)\*", r"<i>\1</i>", text)
    return text.strip()


def parse_list(lines, ordered=False):
    stack = []
    root = []

    for line in lines:
        indent = len(line) - len(line.lstrip(" "))
        content = line.lstrip(" -0123456789.").strip()
        content = markdown_to_html(content)
        item = {"content": content, "items": []}

        while stack and stack[-1][0] >= indent:
            stack.pop()

        if stack:
            stack[-1][1]["items"].append(item)
        else:
            root.append(item)

        stack.append((indent, item))

    return {
        "id": generate_id(),
        "type": "list",
        "data": {"style": "ordered" if ordered else "unordered", "items": root},
    }


def markdown_to_editorjs(md_text):
    lines = md_text.strip().split("\n")
    blocks = []
    i = 0

    while i < len(lines):
        line = lines[i].strip()

        if not line:
            i += 1
            continue

        # Headers
        if line.startswith("#"):
            level = len(line) - len(line.lstrip("#"))
            text = line.lstrip("#").strip()
            blocks.append(
                {
                    "id": generate_id(),
                    "type": "header",
                    "data": {"text": markdown_to_html(text), "level": level},
                }
            )
            i += 1

        # Ordered list
        elif re.match(r"\d+\.", line):
            list_lines = []
            while i < len(lines) and (
                re.match(r"\s*\d+\.", lines[i]) or lines[i].startswith("  ")
            ):
                list_lines.append(lines[i])
                i += 1
            blocks.append(parse_list(list_lines, ordered=True))

        # Unordered list
        elif line.startswith("-") or line.startswith("  -"):
            list_lines = []
            while i < len(lines) and (
                lines[i].strip().startswith("-") or lines[i].startswith("  ")
            ):
                list_lines.append(lines[i])
                i += 1
            blocks.append(parse_list(list_lines, ordered=False))

        # Paragraph
        else:
            para_lines = [line]
            i += 1
            while (
                i < len(lines)
                and lines[i].strip()
                and not lines[i].startswith(("#", "-", "1."))
            ):
                para_lines.append(lines[i].strip())
                i += 1
            paragraph = " ".join(para_lines)
            blocks.append(
                {
                    "id": generate_id(),
                    "type": "paragraph",
                    "data": {"text": markdown_to_html(paragraph)},
                }
            )

    return blocks
