import logging

from werkzeug.exceptions import HTTPException

from app.utils.responses import error_response

logger = logging.getLogger(__name__)


class APIError(Exception):
    """Application-level error with HTTP status and optional field errors."""

    def __init__(self, message, status_code=400, errors=None):
        super().__init__(message)
        self.message = message
        self.status_code = status_code
        self.errors = errors or {}


def register_error_handlers(app):
    @app.errorhandler(APIError)
    def handle_api_error(err):
        return error_response(err.message, err.status_code, err.errors or None)

    @app.errorhandler(404)
    def handle_not_found(_):
        return error_response("Resource not found", 404)

    @app.errorhandler(405)
    def handle_method_not_allowed(_):
        return error_response("Method not allowed", 405)

    @app.errorhandler(HTTPException)
    def handle_http_exception(err):
        return error_response(err.description or err.name, err.code)

    @app.errorhandler(Exception)
    def handle_unexpected_error(err):
        logger.exception("Unhandled exception: %s", err)
        if app.debug or app.testing:
            return error_response(str(err), 500)
        return error_response("Internal server error", 500)
