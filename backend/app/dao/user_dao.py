from sqlalchemy import select

from app.dao.base_dao import BaseDao
from app.pojo.user_pojo import UserPojo


class UserDao(BaseDao[UserPojo]):
    pojo_class = UserPojo

    def select_by_email(self, email: str) -> UserPojo | None:
        return self.db_session.scalar(select(UserPojo).where(UserPojo.email == email))
