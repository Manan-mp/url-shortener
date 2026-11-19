from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import RedirectResponse
from sqlalchemy.orm import Session

from app.db import get_db
from app.services import links_service

router = APIRouter(prefix="/r", tags=["redirect"])


@router.get("/{code}", status_code=status.HTTP_302_FOUND)
def redirect_by_code(code: str, db: Session = Depends(get_db)) -> RedirectResponse:
    link = links_service.get_link_by_code(db, code)
    if link is None or (link.expires_at is not None and link.expires_at <= datetime.now(timezone.utc)):
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="link not found")
    return RedirectResponse(url=link.long_url, status_code=status.HTTP_302_FOUND)
