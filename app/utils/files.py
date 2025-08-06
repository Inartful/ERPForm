from uuid import uuid4
import os
import filetype
import mimetypes


def allowed_file(filename):
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "xlsx", "xls", "doc", "docx"}
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def is_valid_file_bytes(file_bytes, filename):
    allowed_mime_types = {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
        "application/vnd.ms-excel",
        "application/msword",
        "application/vnd.openxmlformats-officedocument.wordprocessingml.document",
    }
    kind = filetype.guess(file_bytes[:262])
    if kind:
        return kind.mime in allowed_mime_types
    guessed_mime, _ = mimetypes.guess_type(filename)
    return guessed_mime in allowed_mime_types


def clean_filename(filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"upload_{uuid4().hex}{ext}"
