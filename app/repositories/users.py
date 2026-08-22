from sqlalchemy import delete, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import UserModel
from app.schemas.users import UserCreateSchema


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, user_data: UserCreateSchema) -> UserModel:
        user = UserModel(**user_data.model_dump())
        self.session.add(user)
        await self.session.flush()
        await self.session.refresh(user)

        return user

    async def get_by_email(self, email: str) -> UserModel | None:
        stmt = select(UserModel).where(UserModel.email == email)
        res = await self.session.execute(stmt)
        user = res.scalar_one_or_none()

        return user

    async def get_by_id(self, user_id: int) -> UserModel | None:
        stmt = select(UserModel).where(UserModel.id == user_id)
        res = await self.session.execute(stmt)
        user = res.scalar_one_or_none()

        return user

    async def delete(self, user_id: int) -> bool:
        stmt = delete(UserModel).where(UserModel.id == user_id).returning(UserModel.id)
        res = await self.session.execute(stmt)
        deleted_id = res.scalar_one_or_none()

        return deleted_id is not None
