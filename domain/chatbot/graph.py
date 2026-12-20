"""챗봇 LangGraph 워크플로우 (목차작성 AI 의 workflow.py 역할)

    START → agent ──(tool_calls 있음)──→ tools ─┐
              ↑                                   │
              └───────────────────────────────────┘
              └──(tool_calls 없음)──→ END

- agent : LLM 이 질문을 해석하고, 필요한 tool 을 고르거나 최종 답변을 만든다.
- tools : LLM 이 고른 tool 을 실행하고 결과를 ToolMessage 로 대화에 붙인다.
          → 다시 agent 로 돌아가서 LLM 이 tool 결과를 보고 답변한다. (tool_result 기반 답변)
"""
import os
from functools import lru_cache

from langchain_core.language_models import BaseChatModel
from langchain_core.messages import SystemMessage
from langchain_openai import ChatOpenAI
from langgraph.graph import END, START, StateGraph
from langgraph.prebuilt import ToolNode, tools_condition

from domain.chatbot.config import ChatbotConfig
from domain.chatbot.prompts import build_system_prompt
from domain.chatbot.state import ChatState
from domain.chatbot.tools import TOOLS


class ChatbotConfigError(RuntimeError):
    """API 키 누락 등 설정 문제"""


def build_chat_graph(llm: BaseChatModel):
    """llm 을 받아 그래프를 조립한다. (테스트 시 가짜 LLM 을 넣을 수 있도록 분리)"""
    llm_with_tools = llm.bind_tools(TOOLS)

    def agent(state: ChatState) -> dict:
        system = SystemMessage(build_system_prompt(state.get("context")))
        response = llm_with_tools.invoke([system, *state["messages"]])
        # add_messages 리듀서가 붙여 주므로 '새 메시지'만 반환한다.
        return {"messages": [response]}

    graph_builder = StateGraph(ChatState)
    graph_builder.add_node("agent", agent)
    graph_builder.add_node("tools", ToolNode(TOOLS))

    graph_builder.add_edge(START, "agent")
    # tools_condition: 마지막 AIMessage 에 tool_calls 가 있으면 "tools", 없으면 END
    graph_builder.add_conditional_edges("agent", tools_condition, {"tools": "tools", END: END})
    graph_builder.add_edge("tools", "agent")

    return graph_builder.compile()


@lru_cache(maxsize=1)
def get_chat_graph():
    """서버 실행 중 그래프는 한 번만 만들어 재사용한다. (첫 요청 시 생성)"""
    if not os.getenv("OPENAI_API_KEY"):
        raise ChatbotConfigError("OPENAI_API_KEY 가 설정되지 않았습니다. backend/.env 를 확인하세요.")

    llm = ChatOpenAI(model=ChatbotConfig.MODEL_NAME, temperature=ChatbotConfig.TEMPERATURE)
    return build_chat_graph(llm)
