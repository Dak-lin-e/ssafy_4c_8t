import sqlite3

from fastapi import APIRouter, Depends, HTTPException, Response

from app.repositories.database_place_repository import DatabasePlaceRepository
from app.schemas.chat import ChatRequest, ChatResponse
from app.services.chatbot import ChatbotService
from database.connection import get_db


router = APIRouter(prefix="/api/v1/chat", tags=["챗봇"])


@router.post("", response_model=ChatResponse, summary="여행 코스 추천")
def ask_chatbot(request: ChatRequest, db: sqlite3.Connection = Depends(get_db)):
    repository = DatabasePlaceRepository(db)
    try:
        return ChatbotService(repository, db).reply(request.session_id, request.message)
    except RuntimeError as error:
        raise HTTPException(status_code=503, detail=str(error)) from error
    except Exception as error:
        raise HTTPException(status_code=502, detail="OpenAI 응답을 생성하지 못했습니다.") from error

@router.delete("/{session_id}", status_code=204, summary="대화 기억 삭제")
def clear_chat_memory(session_id: str, db: sqlite3.Connection = Depends(get_db)):
    ChatbotService(DatabasePlaceRepository(db), db).forget(session_id)
    return Response(status_code=204)
