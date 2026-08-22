from sqlalchemy import delete, select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.tokens import TokenModel


class TokenRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.sesion = session

    async def create_or_update(self, user_id: int, hashed_token: str) -> None:
        token_data = {"user_id": user_id, "hashed_token": hashed_token}
        stmt = insert(TokenModel).values(**token_data)
        stmt = stmt.on_conflict_do_update(index_elements=["user_id"], set_=token_data)
        await self.sesion.execute(stmt)

    async def get(self, user_id: int) -> TokenModel | None:
        stmt = select(TokenModel).where(TokenModel.user_id == user_id)
        res = await self.sesion.execute(stmt)
        token = res.scalar_one_or_none()

        return token

    async def delete(self, user_id: int) -> bool:
        stmt = (
            delete(TokenModel)
            .where(TokenModel.user_id == user_id)
            .returning(TokenModel.user_id)
        )
        res = await self.sesion.execute(stmt)
        deleted_id = res.scalar_one_or_none()
        await self.sesion.flush()

        return deleted_id is not None
