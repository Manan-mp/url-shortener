import secrets
from collections.abc import Sequence

from sqlalchemy import select
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import Session

from app.models import Link
from app.schemas.link import CreateLinkRequest


def create_link(db: Session, payload: CreateLinkRequest) -> Link:
    for _ in range(5):
        link = Link(
            code=secrets.token_urlsafe(6),
            long_url=payload.long_url,
            expires_at=payload.expires_at,
            tags=payload.tags,
            created_by="anonymous",
        )
        db.add(link)
        try:
            db.commit()
        except IntegrityError:
            db.rollback()
            continue
        db.refresh(link)
        return link
    raise RuntimeError("could not generate a unique link code")


def list_links(db: Session, *, limit: int, offset: int) -> Sequence[Link]:
    return db.scalars(select(Link).order_by(Link.id).limit(limit).offset(offset)).all()


def get_link_by_id(db: Session, link_id: int) -> Link | None:
    return db.get(Link, link_id)


def get_link_by_code(db: Session, code: str) -> Link | None:
    return db.scalar(select(Link).where(Link.code == code))
