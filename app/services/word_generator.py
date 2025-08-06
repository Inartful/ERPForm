# app/services/word_generator.py
from flask import (
    current_app,
    request,
)

from ..utils.common_form import validate_and_extract_form, render_docx_from_form_data
from io import BytesIO


def handle_word_generation(request, app):
    error, form = validate_and_extract_form(
        request, recaptcha_action="download_word", skip_field_validation=True
    )
    if error:
        return error, 400

    try:
        doc, _ = render_docx_from_form_data(form)
    except ValueError as e:
        return str(e), 400

    output_stream = BytesIO()
    doc.save(output_stream)
    output_stream.seek(0)

    return output_stream
