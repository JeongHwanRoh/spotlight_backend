"""API 요청 ↔ LangGraph 실행 연결

- 프런트에서 받은 메시지(role/content)를 LangChain 메시지로 바꿔 그래프를 실행하고,
- 마지막 AI 답변과 이번 턴의 tool 호출 이력을 돌려준다.
"""
from langchain_core.messages import AIMessage, BaseMessage, HumanMessage

from domain.chatbot.config import ChatbotConfig
from domain.chatbot.graph import get_chat_graph
from domain.chatbot.schemas import ChatContext, ChatMessage, ChatResponse, ToolCallTrace


def _to_langchain(messages: list[ChatMessage]) -> list[BaseMessage]:
    converted: list[BaseMessage] = []
    for m in messages[-ChatbotConfig.MAX_HISTORY:]:
        converted.append(HumanMessage(m.content) if m.role == "user" else AIMessage(m.content))
    return converted


def _text_of(message: BaseMessage) -> str:
    """AIMessage.content 가 문자열이 아닌 블록 리스트로 오는 모델도 있어 텍스트만 모은다."""
    content = message.content
    if isinstance(content, str):
        return content
    return "".join(
        block.get("text", "") if isinstance(block, dict) else str(block) for block in content
    )


def run_chat(messages: list[ChatMessage], context: ChatContext | None) -> ChatResponse:
    history = _to_langchain(messages)

    result = get_chat_graph().invoke(
        {"messages": history, "context": context.model_dump(exclude_none=True) if context else {}},
        config={"recursion_limit": ChatbotConfig.RECURSION_LIMIT},
    )

    # 이번 턴에 새로 생긴 메시지만 (AI tool 호출 → ToolMessage → ... → 최종 AI 답변)
    new_messages = result["messages"][len(history):]

    tool_calls = [
        ToolCallTrace(name=call["name"], args=call["args"])
        for m in new_messages
        if isinstance(m, AIMessage)
        for call in m.tool_calls
    ]
    answer = _text_of(new_messages[-1]) if new_messages else ""

    return ChatResponse(answer=answer, toolCalls=tool_calls)
