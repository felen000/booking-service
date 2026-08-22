from pydantic import BaseModel


class TokenPayload(BaseModel):
    sub: str


class AccessTokenPayload(TokenPayload):
    email: str
    is_admin: bool


class RefreshTokenPayload(TokenPayload):
    pass


class AccessToken(BaseModel):
    access_token: str
    token_type: str


class TokenPair(BaseModel):
    access: str
    refresh: str
