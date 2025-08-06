# app/services/form_handler.py
from flask import (
    url_for,
    current_app,
    request,
)

from app.utils.files import allowed_file, clean_filename, is_valid_file_bytes
from ..utils.common_form import validate_and_extract_form, render_docx_from_form_data
from ..utils.sheets import append_submission_to_sheet
from docx.shared import Inches
from datetime import datetime
from docx import Document
from pathlib import Path
from io import BytesIO
import os
import uuid

DOCX_FOLDER = os.getenv("DOCX_FOLDER", "docx")


def handle_form_submission(request, app):
    error, form = validate_and_extract_form(request, recaptcha_action="submit")
    if error:
        return error, 400

    # Создание директории для заявки
    now = datetime.now()
    timestamp = now.strftime("%Y-%m-%d_%H-%M-%S")
    unique_id = uuid.uuid4().hex[:8]

    submission_folder_name = f"{timestamp}_{unique_id}"
    submission_dir = Path(DOCX_FOLDER) / submission_folder_name
    submission_dir.mkdir(parents=True, exist_ok=True)

    # Сохраняем файлы
    uploaded_files = []
    if "files" in request.files:
        files = request.files.getlist("files")

        if len(files) > 5:
            return "Можно загрузить не более 5 файлов", 400

        for file in files:
            if file and allowed_file(file.filename):
                file_bytes = file.read()
                file.seek(0)

                if not is_valid_file_bytes(file_bytes, file.filename):
                    return "Недопустимый MIME-тип файла", 400

                filename = clean_filename(file.filename)
                filepath = submission_dir / filename
                file.save(filepath)

                uploaded_files.append(
                    {
                        "filename": filename,
                        "filepath": filepath,
                        "bytes": file_bytes,
                        "mimetype": file.mimetype,
                    }
                )

    # Генерация DOCX
    try:
        doc, markdown = render_docx_from_form_data(form)
    except ValueError as e:
        return str(e), 400

    markdown_path = submission_dir / f"tz_{unique_id}.md"
    with open(markdown_path, "w", encoding="utf-8") as f:
        f.write(markdown)

    # Вставляем картинки
    # image_files = [
    #     f for f in uploaded_files if f["mimetype"] in ("image/jpeg", "image/png")
    # ]
    # if image_files:
    #     doc.add_page_break()
    #     doc.add_paragraph("ПРИЛОЖЕНИЕ:", style="Heading 2")

    #     for file_info in image_files:
    #         try:
    #             image_stream = BytesIO(file_info["bytes"])
    #             doc.add_picture(image_stream, width=Inches(5))
    #         except Exception:
    #             continue

    #     with open(docx_path, "wb") as f:
    #         doc.save(f)

    # Запись в таблицу
    submitted_at = datetime.now().isoformat(sep=" ", timespec="seconds")
    files = request.files.getlist("files")
    has_attachments = "Есть" if any(f and f.filename for f in files) else "Нет"

    # relative_path = os.path.relpath(docx_path, DOCX_FOLDER)
    # download_url = f"{request.host_url.strip('/')}" + url_for(
    #     "main.download_file", filepath=relative_path
    # )

    append_submission_to_sheet(
        [
            submitted_at,
            form.get("company"),
            form.get("contact"),
            form.get("phone"),
            form.get("email"),
            form.get("config"),
            form.get("description"),
            markdown,
            has_attachments,
        ]
    )

    return True
