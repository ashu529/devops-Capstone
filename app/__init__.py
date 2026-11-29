"""Flask application factory, logging configuration, and error handlers."""

import logging
import sys
import time
from logging.handlers import RotatingFileHandler
from pathlib import Path
from flask import Flask, render_template, request

from app.config import Config
from app.db import close_db, init_db
from app.routes import main_bp


def _configure_logging(app):
    """Configure console and rotating file logging for the application."""
    log_level_name = str(app.config.get("LOG_LEVEL", "INFO")).upper()
    log_level = getattr(logging, log_level_name, logging.INFO)

    formatter = logging.Formatter(
        "%(asctime)s [%(levelname)s] %(name)s: %(message)s"
    )

    app.logger.setLevel(log_level)

    stream_handlers = [
        handler
        for handler in app.logger.handlers
        if isinstance(handler, logging.StreamHandler)
        and not isinstance(handler, RotatingFileHandler)
    ]
    if stream_handlers:
        for handler in stream_handlers:
            handler.setLevel(log_level)
            handler.setFormatter(formatter)
    else:
        stream_handler = logging.StreamHandler(sys.stdout)
        stream_handler.setLevel(log_level)
        stream_handler.setFormatter(formatter)
        app.logger.addHandler(stream_handler)

    if not app.config.get("TESTING"):
        log_dir = Path(app.config["LOG_DIR"])
        log_dir.mkdir(parents=True, exist_ok=True)
        log_file = log_dir / "campusflow.log"

        has_file = any(
            isinstance(handler, RotatingFileHandler)
            and Path(handler.baseFilename) == log_file
            for handler in app.logger.handlers
        )
        if not has_file:
            file_handler = RotatingFileHandler(
                log_file, maxBytes=1_048_576, backupCount=3, encoding="utf-8"
            )
            file_handler.setLevel(log_level)
            file_handler.setFormatter(formatter)
            app.logger.addHandler(file_handler)


def _register_error_handlers(app):
    """Register user-friendly HTTP error pages."""

    @app.errorhandler(400)
    def bad_request(error):
        return (
            render_template(
                "error.html",
                code=400,
                title="Bad Request",
                message=getattr(error, "description", "The request was invalid."),
            ),
            400,
        )

    @app.errorhandler(404)
    def not_found(error):
        return (
            render_template(
                "error.html",
                code=404,
                title="Page Not Found",
                message=getattr(
                    error, "description", "The requested resource was not found."
                ),
            ),
            404,
        )

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.exception("Unhandled server error: %s", error)
        return (
            render_template(
                "error.html",
                code=500,
                title="Internal Server Error",
                message="Something went wrong on the server. Please try again.",
            ),
            500,
        )


def _register_request_hooks(app):
    """Register request metrics tracking and baseline HTTP security headers."""
    app.extensions["campusflow_start_time"] = time.monotonic()
    app.extensions["campusflow_requests_total"] = 0

    @app.before_request
    def count_request():
        app.extensions["campusflow_requests_total"] += 1

    @app.after_request
    def apply_security_headers(response):
        response.headers.setdefault("X-Content-Type-Options", "nosniff")
        response.headers.setdefault("X-Frame-Options", "SAMEORIGIN")
        response.headers.setdefault(
            "Referrer-Policy", "strict-origin-when-cross-origin"
        )
        if request.path in ("/health", "/metrics"):
            response.headers["Cache-Control"] = "no-store"
        return response


def create_app(test_config=None):
    """Create and configure a CampusFlow Flask application instance."""
    app = Flask(__name__)
    app.config.from_object(Config)

    if test_config:
        app.config.update(test_config)

    if app.config.get("ENV") == "production":
        app.config["DEBUG"] = False

    _configure_logging(app)
    app.teardown_appcontext(close_db)
    app.register_blueprint(main_bp)
    _register_error_handlers(app)
    _register_request_hooks(app)

    with app.app_context():
        init_db()

    if (
        app.config.get("ENV") == "production"
        and not app.config.get("SECRET_KEY_CONFIGURED")
        and not app.config.get("TESTING")
    ):
        app.logger.warning(
            "CAMPUSFLOW_SECRET_KEY is not set in production; using an ephemeral key."
        )

    app.logger.info(
        "CampusFlow application initialized (env=%s, version=%s, color=%s, database=%s)",
        app.config.get("ENV"),
        app.config.get("APP_VERSION"),
        app.config.get("DEPLOYMENT_COLOR"),
        app.config["DATABASE_PATH"],
    )
    return app
