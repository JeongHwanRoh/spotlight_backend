"""챗봇 요청/응답 및 tool 인자 스키마 (목차작성 AI 의 models.py 역할)"""
from typing import Literal

from pydantic import BaseModel, Field

# ---------------------------------------------------------------------------
# 1. API 요청/응답 스키마 (프런트 타입과 맞춰 camelCase 사용 — dashboard 스키마와 동일한 규칙)
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    """대화 메시지 1건. DB 에 저장하지 않으므로 프런트가 대화 기록을 들고 있다가 매 요청마다 보낸다."""

    role: Literal["user", "assistant"]
    content: str = Field(..., min_length=1, max_length=2000)


class ChatContext(BaseModel):
    """챗봇 지역 설정 화면(UI-11)·대시보드에서 선택된 맥락. 모두 선택값."""

    districtName: str | None = None
    dongName: str | None = None
    serviceCode: str | None = None
    serviceName: str | None = None


class ChatRequest(BaseModel):
    messages: list[ChatMessage] = Field(..., min_length=1)
    context: ChatContext | None = None


class ToolCallTrace(BaseModel):
    """디버깅용: 이번 응답에서 LLM 이 어떤 tool 을 어떤 인자로 호출했는지"""

    name: str
    args: dict


class ChatResponse(BaseModel):
    answer: str
    toolCalls: list[ToolCallTrace] = []


# ---------------------------------------------------------------------------
# 2. Tool 인자 스키마 (LLM 이 채우는 값 → Pydantic 으로 검증)
# ---------------------------------------------------------------------------

CodeKind = Literal["district", "dong", "service", "all"]


class LookupCodeInput(BaseModel):
    keyword: str = Field(
        ...,
        min_length=1,
        max_length=30,
        description=(
            "찾을 이름 또는 코드. 사용자가 말한 표현을 그대로 넣는다. "
            "예: '성수동', '강남구', '역삼1동', '카페', '커피-음료', 'CS100010', '11200650'"
        ),
    )
    kind: CodeKind = Field(
        "all",
        description=(
            "검색 대상. district=자치구, dong=행정동, service=업종, all=전체. "
            "질문에서 대상이 분명하면 지정하고(예: '~동' → dong, '~구' → district, 업종명 → service), "
            "애매하면 all."
        ),
    )
