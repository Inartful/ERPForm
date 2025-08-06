# app/utils/response_utils.py
from flask import jsonify


def json_success(message: str = "", data: dict = None, code: int = 200):
    response = {"status": "success", "message": message}
    if data:
        response["data"] = data
    return jsonify(response), code


def json_error(message: str = "Произошла ошибка", code: int = 400):
    return jsonify({"status": "error", "message": message}), code
