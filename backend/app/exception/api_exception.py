from app.exception.error_code import ErrorCode


class ApiException(Exception):
    def __init__(self, error_code: ErrorCode, **message_params: object):
        self.error_code = error_code
        self.message = error_code.message_template.format(**message_params)
        super().__init__(self.message)
