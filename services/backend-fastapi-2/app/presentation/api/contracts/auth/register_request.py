from pydantic import BaseModel, Field, field_validator


_ALLOWED_REGISTRATION_ROLES = {"user", "volunteer"}


class RegisterRequest(BaseModel):
    email: str = Field(min_length=3)
    password: str = Field(min_length=8)
    role_name: str = Field(default="user", description="Допустимые роли при регистрации: user, volunteer")
    org_id: int | None = Field(default=None, description="ID организации (не указывать или оставить пустым если не нужно)")

    @field_validator("role_name")
    @classmethod
    def role_must_be_allowed(cls, v: str) -> str:
        if v not in _ALLOWED_REGISTRATION_ROLES:
            raise ValueError(f"Роль '{v}' недоступна при регистрации. Допустимые роли: {_ALLOWED_REGISTRATION_ROLES}")
        return v

    @field_validator("org_id")
    @classmethod
    def org_id_must_be_positive(cls, v: int | None) -> int | None:
        if v is not None and v <= 0:
            raise ValueError("org_id должен быть положительным числом или отсутствовать")
        return v
