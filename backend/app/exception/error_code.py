from enum import Enum
from http import HTTPStatus


class ErrorCode(Enum):
    def __init__(self, http_status: HTTPStatus, message_template: str):
        self.http_status = http_status
        self.message_template = message_template
