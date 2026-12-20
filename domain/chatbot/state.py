"""그래프 전체가 공유하는 State 정의"""
from typing import Annotated

from langchain_core.messages import AnyMessage
from langgraph.graph.message import add_messages
from typing_extensions import TypedDict


class ChatState(TypedDict):
    # 대화 기록. add_messages 리듀서가 노드가 반환한 '새 메시지'를 기존 목록 뒤에 붙여 준다.
    # (목차작성 AI 처럼 노드 안에서 리스트를 직접 append 하고 전체를 반환할 필요가 없다)
    messages: Annotated[list[AnyMessage], add_messages]

    # 화면에서 선택된 지역·업종 맥락 (ChatContext.model_dump() 결과). 시스템 프롬프트에 주입된다.
    context: dict
