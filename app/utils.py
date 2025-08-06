# app/utils.py
import os
import re
import time
from uuid import uuid4
import filetype
import mimetypes
import requests
from typing import List, Dict, Any
from flask import current_app, request
from werkzeug.utils import secure_filename

EMAIL_REGEX = re.compile(r"^[^@]+@[^@]+\.[^@]+$")
PHONE_REGEX = re.compile(r"^\+?[0-9\s\-\(\)]{7,20}$")


def allowed_file(filename):
    ALLOWED_EXTENSIONS = {"pdf", "png", "jpg", "jpeg", "xlsx", "xls"}
    return "." in filename and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS


def is_valid_file(file):
    allowed_mime_types = {
        "application/pdf",
        "image/jpeg",
        "image/png",
        "application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",  # xlsx
        "application/vnd.ms-excel",  # xls
    }

    head = file.read(262)
    file.seek(0)
    kind = filetype.guess(head)

    if kind:
        return kind.mime in allowed_mime_types
    else:
        # Fallback — проверка по расширению
        guessed_mime, _ = mimetypes.guess_type(file.filename)
        return guessed_mime in allowed_mime_types


def clean_filename(filename):
    ext = os.path.splitext(filename)[1].lower()
    return f"upload_{uuid4().hex}{ext}"


def validate_form_fields(form):
    required_fields = {
        "company": "Название компании",
        "contact": "Контактное лицо",
        "email": "Email",
        "phone": "Телефон",
        "config": "Конфигурация 1С",
        "description": "Описание задачи",
    }

    errors = []

    for field, label in required_fields.items():
        value = form.get(field, "").strip()
        if not value:
            errors.append(f"Поле «{label}» обязательно для заполнения.")

    email = form.get("email", "").strip()
    if email and not EMAIL_REGEX.match(email):
        errors.append("Некорректный формат email.")

    phone = form.get("phone", "").strip()
    if phone and not PHONE_REGEX.match(phone):
        errors.append("Некорректный формат телефона.")

    return errors


def verify_recaptcha(recaptcha_response, action="submit"):

    secret_key = os.getenv("RECAPTCHA_SECRET_KEY")
    verify_url = "https://www.google.com/recaptcha/api/siteverify"
    payload = {
        "secret": secret_key,
        "response": recaptcha_response,
        "remoteip": request.remote_addr,
    }

    try:
        r = requests.post(verify_url, data=payload)
        result = r.json()
        current_app.logger.debug(f"Ответ от Google reCAPTCHA: {result}")

        # Проверка успешности капчи
        if not result.get("success"):
            current_app.logger.warning(f"Ошибка проверки reCAPTCHA: {result}")
            return False

        # Проверка действия (если action != 'submit', то запрос отклоняется)
        if result.get("action") != action:
            current_app.logger.warning(
                f"Неверное действие reCAPTCHA: {result.get('action')}"
            )
            return False

        # Проверка score (значение меньше 0.5 — подозрительно)
        if result.get("score", 0) < 0.5:
            current_app.logger.warning(
                f"Низкий score reCAPTCHA ({result.get('score')}) — бот"
            )
            return False

        return True

    except Exception as e:
        current_app.logger.exception("Ошибка запроса к Google reCAPTCHA")
        return False
