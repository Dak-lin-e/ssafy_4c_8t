import sqlite3

import bcrypt
from fastapi import APIRouter, Depends, Header, HTTPException, status

from app.repositories.database_place_repository import DatabasePlaceRepository
from app.schemas.review import (
    ReviewCreate, ReviewDelete, ReviewListResponse, ReviewResponse, ReviewUpdate,
)
from database.connection import get_db

router = APIRouter(prefix="/api/v1/places/{content_id}/reviews", tags=["리뷰"])


def _password_matches(password: str, stored: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode(), stored.encode())
    except ValueError:  # Compatibility with old rows that stored plain text.
        return password == stored


def _serialize(row: sqlite3.Row, content_id: str, liked: bool = False) -> dict:
    return {
        "id": row["review_id"], "place_id": content_id,
        "nickname": row["nickname"] or "익명 여행자", "content": row["content"],
        "rating": row["rating"], "created_at": row["created_at"],
        "updated_at": row["updated_at"], "like_count": row["like_count"] or 0,
        "liked": liked,
    }


def _place_or_404(db: sqlite3.Connection, content_id: str) -> dict:
    place = DatabasePlaceRepository(db).find_by_content_id(content_id)
    if not place:
        raise HTTPException(404, "장소를 찾을 수 없습니다.")
    return place


@router.get("", response_model=ReviewListResponse)
def list_reviews(content_id: str, x_device_id: str | None = Header(None), db: sqlite3.Connection = Depends(get_db)):
    place = _place_or_404(db, content_id)
    rows = db.execute(
        """SELECT * FROM Review WHERE content_id = ? OR (content_id IS NULL AND tour_title = ?)
           ORDER BY review_id DESC""", (content_id, place["title"]),
    ).fetchall()
    liked_ids = set()
    if x_device_id and rows:
        liked_ids = {r["target_id"] for r in db.execute(
            "SELECT target_id FROM Like_Log WHERE target_type='REVIEW' AND device_id=?", (x_device_id,),
        )}
    count = len(rows)
    average = round(sum(r["rating"] for r in rows) / count, 1) if count else 0.0
    return {"place_id": content_id, "average_rating": average, "review_count": count,
            "items": [_serialize(r, content_id, r["review_id"] in liked_ids) for r in rows]}


@router.post("", response_model=ReviewResponse, status_code=status.HTTP_201_CREATED)
def create_review(content_id: str, payload: ReviewCreate, db: sqlite3.Connection = Depends(get_db)):
    place = _place_or_404(db, content_id)
    password_hash = bcrypt.hashpw(payload.password.encode(), bcrypt.gensalt()).decode()
    cursor = db.execute(
        """INSERT INTO Review
           (tour_category, tour_title, content_id, nickname, edit_password, content, rating)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (place["content_type_name"], place["title"], content_id, payload.nickname,
         password_hash, payload.content, payload.rating),
    )
    db.commit()
    row = db.execute("SELECT * FROM Review WHERE review_id=?", (cursor.lastrowid,)).fetchone()
    return _serialize(row, content_id)


@router.put("/{review_id}", response_model=ReviewResponse)
def update_review(content_id: str, review_id: int, payload: ReviewUpdate, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM Review WHERE review_id=? AND content_id=?", (review_id, content_id)).fetchone()
    if not row:
        raise HTTPException(404, "리뷰를 찾을 수 없습니다.")
    if not _password_matches(payload.password, row["edit_password"]):
        raise HTTPException(403, "비밀번호가 일치하지 않습니다.")
    db.execute("UPDATE Review SET content=?, rating=?, updated_at=datetime('now','localtime') WHERE review_id=?",
               (payload.content, payload.rating, review_id))
    db.commit()
    return _serialize(db.execute("SELECT * FROM Review WHERE review_id=?", (review_id,)).fetchone(), content_id)


@router.delete("/{review_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_review(content_id: str, review_id: int, payload: ReviewDelete, db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT * FROM Review WHERE review_id=? AND content_id=?", (review_id, content_id)).fetchone()
    if not row:
        raise HTTPException(404, "리뷰를 찾을 수 없습니다.")
    if not _password_matches(payload.password, row["edit_password"]):
        raise HTTPException(403, "비밀번호가 일치하지 않습니다.")
    db.execute("DELETE FROM Like_Log WHERE target_type='REVIEW' AND target_id=?", (review_id,))
    db.execute("DELETE FROM Review WHERE review_id=?", (review_id,))
    db.commit()


@router.post("/{review_id}/like")
def toggle_like(content_id: str, review_id: int, x_device_id: str = Header(...), db: sqlite3.Connection = Depends(get_db)):
    row = db.execute("SELECT review_id FROM Review WHERE review_id=? AND content_id=?", (review_id, content_id)).fetchone()
    if not row:
        raise HTTPException(404, "리뷰를 찾을 수 없습니다.")
    existing = db.execute("SELECT like_id FROM Like_Log WHERE target_type='REVIEW' AND target_id=? AND device_id=?",
                          (review_id, x_device_id)).fetchone()
    if existing:
        db.execute("DELETE FROM Like_Log WHERE like_id=?", (existing["like_id"],))
        liked = False
    else:
        db.execute("INSERT INTO Like_Log(target_type,target_id,device_id) VALUES('REVIEW',?,?)", (review_id, x_device_id))
        liked = True
    count = db.execute("SELECT COUNT(*) count FROM Like_Log WHERE target_type='REVIEW' AND target_id=?", (review_id,)).fetchone()["count"]
    db.execute("UPDATE Review SET like_count=? WHERE review_id=?", (count, review_id))
    db.commit()
    return {"review_id": review_id, "liked": liked, "like_count": count}
