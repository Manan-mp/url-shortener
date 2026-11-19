from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy.orm import Session

from app.db import get_db
from app.models import Link
from app.schemas.link import CreateLinkRequest, LinkListResponse, LinkResponse
from app.services import links_service

router = APIRouter(prefix="/links", tags=["links"])


def serialize_link(link: Link, request: Request) -> LinkResponse:
    return LinkResponse(
        id=link.id,
        code=link.code,
        short_url=f"{str(request.base_url).rstrip('/')}/r/{link.code}",
        long_url=link.long_url,
        created_at=link.created_at,
        expires_at=link.expires_at,
        tags=link.tags,
    )


@router.post("", response_model=LinkResponse, status_code=status.HTTP_201_CREATED)
def create_link(payload: CreateLinkRequest, request: Request, db: Session = Depends(get_db)) -> LinkResponse:
    link = links_service.create_link(db, payload)
    return serialize_link(link, request)


@router.get("", response_model=LinkListResponse)
def list_links(
    request: Request,
    limit: int = 50,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> LinkListResponse:
    if not 1 <= limit <= 100:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="limit must be 1..100")
    if offset < 0:
        raise HTTPException(status_code=status.HTTP_422_UNPROCESSABLE_ENTITY, detail="offset must be non-negative")
    links = links_service.list_links(db, limit=limit, offset=offset)
    return LinkListResponse(items=[serialize_link(link, request) for link in links], limit=limit, offset=offset)


@router.get("/{link_id}", response_model=LinkResponse)
def get_link(link_id: int, request: Request, db: Session = Depends(get_db)) -> LinkResponse:
    link = links_service.get_link_by_id(db, link_id)
    if link is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="link not found")
    return serialize_link(link, request)
