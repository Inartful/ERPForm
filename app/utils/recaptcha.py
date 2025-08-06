import os
import requests
from flask import request, current_app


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

        if not result.get("success"):
            current_app.logger.warning(f"Ошибка проверки reCAPTCHA: {result}")
            return False

        if result.get("action") != action:
            current_app.logger.warning(
                f"Неверное действие reCAPTCHA: {result.get('action')}"
            )
            return False

        if result.get("score", 0) < 0.5:
            current_app.logger.warning(
                f"Низкий score reCAPTCHA ({result.get('score')}) — бот"
            )
            return False

        return True

    except Exception:
        current_app.logger.exception("Ошибка запроса к Google reCAPTCHA")
        return False
