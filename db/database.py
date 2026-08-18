# database.py
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, declarative_base

# DB 접속 URL 설정
# 형식: mysql+pymysql://<DB사용자>:<비밀번호>@<호스트>:<포트>/<DB이름>
MYSQL_URL = "mysql+pymysql://root:12345@localhost:3307/spotlight"

# DB 엔진 생성
engine = create_engine(
    MYSQL_URL,
    pool_recycle=3600, # 오랜 시간 커넥션이 없을 때 절단 방지
    pool_pre_ping=True  # 쿼리 실행 전 연결 상태 사전 체크
)

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()

# FastAPI 라우터에서 사용할 DB 세션 의존성(Dependency)
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()