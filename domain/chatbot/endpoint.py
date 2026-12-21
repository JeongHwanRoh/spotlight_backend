import logging

from fastapi import APIRouter, HTTPException

from domain.chatbot import service
from domain.chatbot.workflow import ChatbotConfigError
from domain.chatbot.schemas import ChatRequest, ChatResponse

logger = logging.getLogger(__name__)

# API Router 지정
router = APIRouter(
    prefix="/api/chatbot",
    tags=["chatbot"],
)


# 1. 챗봇 대화 API
# - 대화 기록은 DB 에 저장하지 않고, 프런트가 messages 배열 전체(최근 대화)를 매번 보낸다.
# - 일반 def 로 선언하면 FastAPI 가 스레드풀에서 실행하므로 LLM 호출이 이벤트 루프를 막지 않는다.
@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest):
    if request.messages[-1].role != "user":
        raise HTTPException(status_code=400, detail="마지막 메시지는 사용자(user) 메시지여야 합니다.")

    try:
        return service.run_chat(request.messages, request.context)
    except ChatbotConfigError as e:
        raise HTTPException(status_code=500, detail=str(e))
    except Exception:
        logger.exception("챗봇 응답 생성 실패")
        raise HTTPException(status_code=502, detail="챗봇 응답 생성 중 오류가 발생했습니다.")
