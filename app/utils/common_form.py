# app/services/common_form.py

from flask import request, current_app
from app.utils.validators import validate_form_fields
from app.utils.recaptcha import verify_recaptcha
from app.utils.editorjs import editorjs_to_markdown
from markdown import markdown
from docx import Document
from html2docx import html2docx
from io import BytesIO
import bleach
import json
import tempfile
import subprocess
import shutil
import os
from typing import Tuple, Optional, Dict


ALLOWED_TAGS = [
    "p",
    "br",
    "h1",
    "h2",
    "h3",
    "h4",
    "h5",
    "h6",
    "ul",
    "ol",
    "li",
    "strong",
    "b",
    "em",
    "i",
    "u",
    "code",
    "pre",
    "blockquote",
    "table",
    "thead",
    "tbody",
    "tr",
    "th",
    "td",
]

ATTRS = {
    "th": ["colspan", "rowspan"],
    "td": ["colspan", "rowspan"],
}


def validate_and_extract_form(
    request, recaptcha_action: str, skip_field_validation: bool = False
) -> Tuple[Optional[str], Optional[Dict]]:
    form = request.form

    if form.get("nickname"):
        return "Подозрение на спам", None

    recaptcha_response = form.get("g_recaptcha_response")
    if not recaptcha_response or not verify_recaptcha(
        recaptcha_response, action=recaptcha_action
    ):
        return "Подтвердите, что вы не робот", None

    try:
        elapsed = int(form.get("form_time", 0))
        if elapsed < 5000:
            return "Слишком быстро", None
    except ValueError:
        return "Некорректный form_time", None

    if form.get("js_token") != "valid":
        return "Неверный JS токен", None

    if "requests" in request.headers.get("User-Agent", "").lower():
        return "User-Agent содержит 'requests'", None

    if not skip_field_validation:
        if not form.get("agree"):
            return "Нужно согласиться на обработку персональных данных.", None

        errors = validate_form_fields(form)
        if errors:
            return "<br>".join(errors), None

    return None, form


def render_docx_from_form_data(form: Dict) -> Document:
    json_data_raw = form.get("technical_text")
    if not json_data_raw:
        raise ValueError("Не передан json с содержимым Editor.js")

    try:
        json_data = json.loads(json_data_raw)
    except json.JSONDecodeError:
        raise ValueError("Ошибка при разборе JSON из Editor.js")

    markdown_text = editorjs_to_markdown(json_data["blocks"])

    contact = form.get("contact")
    email = form.get("email")
    phone = form.get("phone")
    company = form.get("company")

    footer_md = f"""
\n---

*Контактное лицо:* _{contact}, {email}, {phone}_\n  
*Организация:* _{company}_
"""
    markdown_text += footer_md

    # Попытка использовать Pandoc
    try:
        with tempfile.NamedTemporaryFile(
            mode="w+", suffix=".md", delete=False, encoding="utf-8"
        ) as md_file:

            md_file.write(markdown_text)
            md_path = md_file.name

        with tempfile.NamedTemporaryFile(suffix=".docx", delete=False) as docx_file:
            docx_path = docx_file.name

        subprocess.run(["pandoc", md_path, "-o", docx_path], check=True)

        doc = Document(docx_path)
        os.unlink(md_path)
        os.unlink(docx_path)
        return doc, markdown_text

    except (FileNotFoundError, subprocess.CalledProcessError):
        current_app.logger.info("Используется html2doc")
        # Pandoc недоступен — fallback на html2docx
        html_raw = markdown(markdown_text)
        html_text = bleach.clean(
            html_raw, tags=ALLOWED_TAGS, attributes=ATTRS, strip=True
        )
        docx_io = html2docx(html_text, title="Техническое задание")
        return Document(docx_io), markdown_text
