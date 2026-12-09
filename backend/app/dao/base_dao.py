from typing import Generic, TypeVar

from sqlalchemy import select
from sqlalchemy.orm import Session

from app.pojo.base_pojo import BasePojo

PojoType = TypeVar("PojoType", bound=BasePojo)


class BaseDao(Generic[PojoType]):
    pojo_class: type[PojoType]

    def __init__(self, db_session: Session):
        self.db_session = db_session

    def insert(self, pojo: PojoType) -> PojoType:
        self.db_session.add(pojo)
        self.db_session.flush()
        return pojo

    def insert_all(self, pojos: list[PojoType]) -> list[PojoType]:
        self.db_session.add_all(pojos)
        self.db_session.flush()
        return pojos

    def select_by_id(self, pojo_id: int) -> PojoType | None:
        return self.db_session.get(self.pojo_class, pojo_id)

    def select_all(self) -> list[PojoType]:
        statement = select(self.pojo_class).order_by(self.pojo_class.id)
        return list(self.db_session.scalars(statement))
