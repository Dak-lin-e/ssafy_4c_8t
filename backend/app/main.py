from fastapi import FastAPI


app = FastAPI(
    title="광주 지역정보 공유 커뮤니티 API",
    version="1.0.0",
)


@app.get("/")
def read_root():
    return {
        "message": "FastAPI 서버가 정상적으로 실행되었습니다."
    }


@app.get("/health")
def health_check():
    return {
        "status": "ok"
    }