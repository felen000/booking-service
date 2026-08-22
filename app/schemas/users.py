from pydantic import BaseModel, EmailStr, Field


class UserBaseSchema(BaseModel):
    email: EmailStr


class UserInSchema(UserBaseSchema):
    password: str = Field(min_length=4)


class UserCreateSchema(UserBaseSchema):
    username: str | None = None
    hashed_password: str


class UserSchema(UserCreateSchema):
    id: int
    is_admin: bool = False
