import logging

from jwt.exceptions import DecodeError
from pwdlib import PasswordHash

from app.database import SessionDep
from app.exceptions.users import (
    InvalidCredentialsError,
    InvalidTokenError,
    UnauthorizedError,
    UserAlreadyExistError,
)
from app.schemas.tokens import TokenPair
from app.schemas.users import UserCreateSchema, UserInSchema, UserSchema
from app.services.dependencies import TokenRepoDep, UserRepoDep
from app.services.token import create_token_pair, decode_token

password_hash = PasswordHash.recommended()
DUMMY_HASH = password_hash.hash("dummypassword")
logger = logging.getLogger(__name__)


class AuthService:
    def __init__(
        self, session: SessionDep, token_repo: TokenRepoDep, user_repo: UserRepoDep
    ) -> None:
        self.session = session
        self.token_repo = token_repo
        self.user_repo = user_repo

    def _get_hash(self, string: str) -> str:
        return password_hash.hash(string)

    def _verify_password(self, plain_password: str, hashed_password: str) -> bool:
        return password_hash.verify(plain_password, hashed_password)

    async def signup(self, user_in: UserInSchema) -> TokenPair:
        user_from_db = await self.user_repo.get_by_email(user_in.email)

        if user_from_db:
            raise UserAlreadyExistError()

        password_hash = self._get_hash(user_in.password)
        username = user_in.email.split("@")[0]
        new_user_data = UserCreateSchema(
            email=user_in.email, hashed_password=password_hash, username=username
        )
        new_user = await self.user_repo.create(new_user_data)

        token_pair = create_token_pair(
            UserSchema.model_validate(new_user, from_attributes=True)
        )

        hashed_refresh = self._get_hash(token_pair.refresh)

        await self.token_repo.create_or_update(new_user.id, hashed_refresh)
        await self.session.commit()

        return token_pair

    async def login(self, user_in: UserInSchema) -> TokenPair:
        user_from_db = await self.user_repo.get_by_email(user_in.email)

        if user_from_db is None:
            self._verify_password(user_in.password, DUMMY_HASH)
            raise InvalidCredentialsError()

        is_pass_valid = self._verify_password(
            user_in.password, user_from_db.hashed_password
        )

        if not is_pass_valid:
            raise InvalidCredentialsError()

        user_data = UserSchema.model_validate(user_from_db, from_attributes=True)
        token_pair = create_token_pair(user_data)
        hashed_refresh = self._get_hash(token_pair.refresh)

        await self.token_repo.create_or_update(user_from_db.id, hashed_refresh)
        await self.session.commit()

        return token_pair

    async def refresh(self, refresh_token: str) -> TokenPair:
        try:
            payload = decode_token(refresh_token)
        except DecodeError as e:
            logger.warning(f"Invalid Token:{type(e)!s}")
            raise InvalidTokenError()

        if payload.get("type") != "refresh":
            logger.warning("Invalid Token Type")
            raise InvalidTokenError()

        sub = payload.get("sub")

        if not sub:
            logger.warning("Sub is not defined")
            raise InvalidTokenError()

        user_id = int(sub)

        token_from_db = await self.token_repo.get(user_id)

        if not token_from_db:
            logger.warning("Token is not in DB")
            raise InvalidTokenError()

        is_valid = self._verify_password(refresh_token, token_from_db.hashed_token)

        if not is_valid:
            logger.warning("Token is not matching")
            raise InvalidTokenError()

        user_from_db = await self.user_repo.get_by_id(user_id)

        if not user_from_db:
            logger.warning("User is not found")
            raise UnauthorizedError()

        user_data = UserSchema.model_validate(user_from_db, from_attributes=True)
        token_pair = create_token_pair(user_data)
        hashed_refresh = self._get_hash(token_pair.refresh)

        await self.token_repo.create_or_update(user_data.id, hashed_refresh)
        await self.session.commit()

        return token_pair

    async def logout(self, refresh_token: str) -> None:
        try:
            payload = decode_token(refresh_token)
            sub = payload.get("sub")
            if sub:
                await self.token_repo.delete(int(sub))
                await self.session.commit()
        except Exception:
            pass
