from collections.abc import Callable
from functools import wraps
from typing import Any, TypeVar

ReturnType = TypeVar("ReturnType")


def transactional(method: Callable[..., ReturnType]) -> Callable[..., ReturnType]:
    @wraps(method)
    def run_in_transaction(self: Any, *args: Any, **kwargs: Any) -> ReturnType:
        with self.db_session.begin():
            return method(self, *args, **kwargs)

    return run_in_transaction
