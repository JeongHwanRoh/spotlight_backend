from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware      
from sqlalchemy.orm import Session
from sqlalchemy import text
from db.database import get_db
from domain.dashboard.endpoint import router as dashboard_router
from domain.chatbot.endpoint import router as chatbot_router


app = FastAPI(title="Spotlight API")

# 프런트엔드 CORS 연동 
origins = [
    "http://localhost:8087",
    "http://127.0.0.1:8087",
]           

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 대시보드 관련 API Router 등록
app.include_router(dashboard_router)

# 챗봇 관련 API Router 등록
app.include_router(chatbot_router)

@app.get("/")
def read_root():
    return {"message": "FastAPI Server Running"}

# DB 통신 테스트용 헬스체크 엔드포인트
@app.get("/api/health")
def check_db_health(db: Session = Depends(get_db)):
    try:
        # DB 연결 확인을 위한 최소 쿼리 실행
        result = db.execute(text("SELECT 1")).fetchone()
        
        return {
            "status": "online",
            "db_connection": "success",
            "result": result[0] if result else None
        }
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=f"Database Connection Failed: {str(e)}"
        )
if __name__ == "__main__":
    import uvicorn
    # 8088 포트로 서버 실행
    uvicorn.run("main:app", host="0.0.0.0", port=8088, reload=True)


