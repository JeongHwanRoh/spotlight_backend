from fastapi import FastAPI, Depends, HTTPException
from fastapi.middleware.cors import CORSMiddleware      
from sqlalchemy.orm import Session
from sqlalchemy import text
from db.database import get_db

app = FastAPI(title="Spotlight API")

# React(Next.js) dev server origin. FastAPI does not serve any business
# endpoints yet -- this app only exists so the frontend can verify CORS
# wiring against a real backend process.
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

@app.get("/")
def read_root():
    return {"message": "FastAPI Server Running"}

# DB 통신 테스트용 헬스체크 엔드포인트
@app.get("/api/health")
def check_db_health(db: Session = Depends(get_db)):
    try:
        # DB 연결 확인을 위한 최소 쿼리 실행
        result = db.execute(text("SELECT * FROM spotlight.TB_DONG")).fetchone()
        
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

""" 
아래에 실제 백엔드 연동 API 구현하면 됨.
 """

