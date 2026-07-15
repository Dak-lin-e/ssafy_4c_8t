from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.routers import places


app = FastAPI(
    title="광주·전라권 지역정보 API",
    description=(
        "한국관광공사 TourAPI 데이터를 활용한 "
        "지역정보 공유 서비스 API"
    ),
    version="1.0.0",
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(places.router)


@app.get("/")
def root():
    return {
        "message": "FastAPI 서버가 정상 실행 중입니다.",
        "docs": "/docs",
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok",
    }