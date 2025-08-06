# app/__init__.py
from flask import Flask, request, flash, redirect, url_for, jsonify
from werkzeug.middleware.proxy_fix import ProxyFix
from werkzeug.exceptions import RequestEntityTooLarge
from .conf import limiter, init_limiter, configure_logging
from flask_limiter.errors import RateLimitExceeded
from .utils.response_utils import json_error

import os
from dotenv import load_dotenv

load_dotenv()


def create_app():
    base_dir = os.path.abspath(os.path.dirname(__file__))
    app = Flask(
        __name__,
        template_folder=os.path.join(base_dir, "templates"),
        static_folder=os.path.join(base_dir, "static"),
    )
    app.wsgi_app = ProxyFix(app.wsgi_app, x_for=1)

    app.secret_key = os.getenv("SECRET_KEY")
    app.config["MAX_CONTENT_LENGTH"] = int(
        os.getenv("MAX_CONTENT_LENGTH", 10 * 1024 * 1024)
    )

    configure_logging(app)
    init_limiter(app)

    from . import routes

    app.register_blueprint(routes.bp)

    @app.before_request
    def log_request_info():
        path = request.path
        if path.startswith("/static"):
            return  # Не логируем статику

        app.logger.info(
            f"REQUEST: {request.method} {path} | IP: {request.remote_addr} | UA: {request.headers.get('User-Agent', '-')}"
        )

    @app.after_request
    def log_response_info(response):
        status = response.status_code
        if status >= 400:
            app.logger.warning(
                f"[{request.remote_addr}] {request.method} {request.path} -> {status} | UA: {request.headers.get('User-Agent', '-')}"
            )
        return response

    @app.errorhandler(RequestEntityTooLarge)
    def handle_request_entity_too_large(e):
        app.logger.warning("Размер запроса превышает лимит")
        return json_error("Файл слишком большой. Максимальный размер: 10 МБ", 413)

    @app.errorhandler(RateLimitExceeded)
    def handle_rate_limit(e):
        app.logger.warning(f"Лимит запросов превышен: {e}")
        return json_error("Превышен лимит запросов. Попробуйте позже.", 429)

    @app.errorhandler(Exception)
    def handle_error(e):
        app.logger.exception(f"Глобальная ошибка: {e}")
        return json_error("Внутренняя ошибка сервера", 500)

    app.logger.info("Приложение Flask создано и настроено")
    return app
