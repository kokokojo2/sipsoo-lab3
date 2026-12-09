import logging
import uuid
from contextvars import ContextVar

current = ContextVar("request_id", default="-")

logger = logging.getLogger("request")


class RequestIdFilter(logging.Filter):
    def filter(self, record):
        record.request_id = current.get()
        return True


class RequestIdMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        value = request.headers.get("X-Request-ID") or uuid.uuid4().hex
        token = current.set(value)
        try:
            response = self.get_response(request)
            logger.info("%s %s %s", request.method, request.path, response.status_code)
            response["X-Request-ID"] = value
            return response
        finally:
            current.reset(token)
