# app/conf.py
import os
import redis
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address

import logging
from logging.handlers import RotatingFileHandler

limiter = None


def init_limiter(app):
    global limiter

    host = os.getenv("REDIS_HOST", "localhost")
    port = int(os.getenv("REDIS_PORT", "6379"))
    db = int(os.getenv("REDIS_DB", 0))
    password = os.getenv("REDIS_PASSWORD", None)

    if password:
        uri = f"redis://:{password}@{host}:{port}/{db}"
    else:
        uri = f"redis://{host}:{port}/{db}"

    try:
        redis.Redis(
            host=host, port=port, db=db, password=password, socket_connect_timeout=2
        ).ping()
        app.logger.info("Limiter использует Redis")
    except Exception as e:
        uri = "memory://"
        app.logger.warning(f"Redis недоступен, fallback: {e}")

    limiter = Limiter(
        key_func=get_remote_address,
        app=app,
        storage_uri=uri,
        headers_enabled=True,
        in_memory_fallback_enabled=True,
    )

    app.logger.debug(f"Limiter настроен с URI: {uri}")
    return limiter


def configure_logging(app):
    log_level = logging.INFO if not app.debug else logging.DEBUG
    log_dir = os.getenv("LOG_DIRECTORY", "logs")

    if not os.path.exists(log_dir):
        os.makedirs(log_dir)

    for handler in app.logger.handlers:
        app.logger.removeHandler(handler)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)
    console_format = logging.Formatter(
        "[%(asctime)s] %(levelname)s in %(module)s: %(message)s"
    )
    console_handler.setFormatter(console_format)

    file_handler = RotatingFileHandler(
        os.path.join(log_dir, "app.log"),
        maxBytes=10_000_000,
        backupCount=5,
        encoding="utf-8",
    )
    file_handler.setLevel(log_level)
    file_format = logging.Formatter(
        "[%(asctime)s] %(levelname)s: %(message)s [in %(pathname)s:%(lineno)d]"
    )
    file_handler.setFormatter(file_format)

    error_handler = RotatingFileHandler(
        os.path.join(log_dir, "error.log"),
        maxBytes=5_000_000,
        backupCount=3,
        encoding="utf-8",
    )
    error_handler.setLevel(logging.ERROR)
    error_handler.setFormatter(file_format)

    app.logger.addHandler(console_handler)
    app.logger.addHandler(file_handler)
    app.logger.addHandler(error_handler)
    app.logger.setLevel(log_level)

    app.logger.info("Логирование инициализировано")
