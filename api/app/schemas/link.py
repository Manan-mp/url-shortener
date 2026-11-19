from datetime import datetime, timezone
from typing import Annotated
from urllib.parse import urlsplit

from pydantic import BaseModel, Field, field_validator


class CreateLinkRequest(BaseModel):
    long_url: Annotated[str, Field(min_length=1, max_length=2048)]
    expires_at: datetime | None = None
    tags: Annotated[list[str], Field(default_factory=list, max_length=10)]

    @field_validator("long_url")
    @classmethod
    def validate_destination(cls, value: str) -> str:
        if any(ord(character) <= 31 or ord(character) == 127 for character in value):
            raise ValueError("long_url must not contain control characters")

        normalized = value.strip()
        if "\\" in normalized:
            raise ValueError("long_url must not contain backslashes")

        parsed = urlsplit(normalized)
        if parsed.scheme.lower() not in {"http", "https"}:
            raise ValueError("long_url must use http or https")
        if not parsed.hostname:
            raise ValueError("long_url must include a host")
        if parsed.username or parsed.password:
            raise ValueError("long_url must not include userinfo")
        return normalized

    @field_validator("expires_at")
    @classmethod
    def validate_expiry(cls, value: datetime | None) -> datetime | None:
        if value is None:
            return value
        if value.tzinfo is None:
            raise ValueError("expires_at must include a timezone")
        if value <= datetime.now(timezone.utc):
            raise ValueError("expires_at must be in the future")
        return value

    @field_validator("tags")
    @classmethod
    def validate_tags(cls, values: list[str]) -> list[str]:
        normalized = [tag.strip() for tag in values]
        if any(not tag or len(tag) > 32 for tag in normalized):
            raise ValueError("each tag must be between 1 and 32 characters")
        return normalized


class LinkResponse(BaseModel):
    id: int
    code: str
    short_url: str
    long_url: str
    created_at: datetime
    expires_at: datetime | None
    tags: list[str]


class LinkListResponse(BaseModel):
    items: list[LinkResponse]
    limit: int
    offset: int
