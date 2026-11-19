from sqlalchemy import func, select

from app.db import SessionLocal, engine
from app.models import ClickEvent, Link

def main() -> None:
    engine.echo = True
    with SessionLocal() as db:
        rows = db.execute(
            select(Link.code, func.count(ClickEvent.id).label("click_count"))
            .outerjoin(ClickEvent, ClickEvent.link_id == Link.id)
            .group_by(Link.id, Link.code)
            .order_by(Link.id)
            .limit(100)
            .offset(0)
        )
        for code, click_count in rows:
            print(f"code={code} click_count={click_count}")


if __name__ == "__main__":
    main()
