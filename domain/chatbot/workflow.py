"""챗봇 LangGraph 워크플로우 

    START → agent ──(tool_calls 있음)──→ tools ─┐
              ↑                                   │
              └───────────────────────────────────┘
              └──(tool_calls 없음)──→ END

- agent : LLM 이 질문을 해석하고, 필요한 tool 을 고르거나 최종 답변을 만든다.
- tools : LLM 이 고른 tool 을 실행하고 결과를 ToolMessage 로 대화에 붙인다.
          → 다시 agent 로 돌아가서 LLM 이 tool 결과를 보고 답변한다. (tool_result 기반 답변)

- BaseChatModel: LLM  채팅 모델의 공통 인터페이스> 내부 상속 계층을 통해 Pydantic의 BaseModel 사용한다.
  -> 그래프 로직을 크게 바꾸지 않고 OpenAI, Claude, Qwen 등의 호환 모델로 교체 가능

- ChatOpenAI: OpenAI 의 GPT 계열 채팅 모델 구현체
- TOOLS: LLM 에 등록할 도구들의 목록
- ChatbotConfigError: 챗봇 설정 문제를 나타내는 예외 클래스
- build_chat_graph: BaseChatModel 을 받아 챗봇 그래프를 조립하는 함수
- get_chat_graph: 서버 실행 중 그래프를 한 번만 만들어 재사용하는 함수
- ChatState: 챗봇 대화 상태를 나타내는 클래스
- START: 그래프 시작 노드
- END: 그래프 종료 노드
- ToolNode: LLM 에 등록할 도구를 실행하는 노드 클래스
- tools_condition: 마지막 AIMessage 에 tool_calls 가 있는지 확인하는 조건 함수
- ChatbotConfig: 챗봇 설정 정보를 담고 있는 클래스
- ChatbotConfigError: 챗봇 설정 문제를 나타내는 예외 클래스
- ChatbotConfigError.__init__: 누락된 환경변수 정보를 받아 초기화하는 생성자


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
    # missing_variable 정보를 받아 초기화한 후 어떤 환경변수가 누락되었는지 출력
    def __init__(self, missing_variable: str):
        self.missing_variable = missing_variable
        super().__init__(f"{missing_variable} 환경변수가 설정되지 않았습니다.")   


# BaseChatModel 을 받아 그래프를 조립하는 함수
# - llm: LLM 채팅 모델 (BaseChatModel)
# - 반환값: 조립된 StateGraph
def build_chat_graph(llm: BaseChatModel):
    """llm 을 받아 그래프를 조립한다. (테스트 시 가짜 LLM 을 넣을 수 있도록 분리)"""
    llm_with_tools = llm.bind_tools(TOOLS)

    def agent(state: ChatState) -> dict:
        system = SystemMessage(build_system_prompt(state.get("context"))) # 시스템 메시지 생성(prompt.build_system_prompt)
        response = llm_with_tools.invoke([system, *state["messages"]]) # response 생성
        return {"messages": [response]}
    
    print("상태값 확인",agent(ChatState()))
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
