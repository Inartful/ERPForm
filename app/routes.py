# app/routes.py
from flask import (
    Blueprint,
    render_template,
    request,
    redirect,
    url_for,
    flash,
    jsonify,
    current_app,
    send_file,
)
from .services.form_handler import handle_form_submission
from .services.llm_client import handle_enhance_text
from .services.word_generator import handle_word_generation
from .utils.response_utils import json_success, json_error
from app.conf import limiter
import os

DOCX_FOLDER = os.getenv("DOCX_FOLDER", "docx")
bp = Blueprint("main", __name__)


@bp.route("/", methods=["GET"])
def index():
    current_app.logger.debug("Отображение формы на главной странице")
    return render_template("form.html", site_key=os.getenv("RECAPTCHA_SITE_KEY"))


@bp.route("/enhance", methods=["POST"])
@limiter.limit(os.getenv("RATE_LIMIT_ENHANCE", "3 per 10 minutes"))
def enhance():
    current_app.logger.info("Получен POST-запрос на /enhance")
    data = request.get_json()
    result = handle_enhance_text(data)

    if isinstance(result, tuple):
        message, code = result
        current_app.logger.warning("Произошла ошибка:" + message)
        return json_error(message, code)

    current_app.logger.info("Улучшение текста завершено")
    return json_success("Улучшение текста завершено", {"enhanced_json": result})


@bp.route("/submit", methods=["POST"])
@limiter.limit(os.getenv("RATE_LIMIT_SUBMIT", "3 per 10 minutes"))
def submit():
    current_app.logger.info("Получен POST-запрос на /submit")

    result = handle_form_submission(request, current_app)

    if isinstance(result, tuple):
        message, _ = result
        current_app.logger.warning("Произошла ошибка:" + message)
        return json_error(message)

    if result:
        current_app.logger.info("Заявка успешно отправлена")
        return json_success("Заявка успешно отправлена")
    else:
        current_app.logger.info("Не удалось отправить заявку")
        return json_error("Не удалось отправить заявку")


@bp.route("/generate-word", methods=["POST"])
@limiter.limit(os.getenv("RATE_LIMIT_DOWNLOAD", "3 per 10 minutes"))
def generate_word():
    current_app.logger.info("Получен POST-запрос на /generate-word")

    result = handle_word_generation(request, current_app)

    if isinstance(result, tuple):
        message, code = result
        current_app.logger.warning("Произошла ошибка:" + message)
        return json_error(message, code)

    current_app.logger.info("Файл отправлен")
    return send_file(
        result,
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        as_attachment=True,
        download_name="ТехническоеЗадание.docx",
    )
