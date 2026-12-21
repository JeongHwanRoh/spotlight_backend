"""챗봇이 사용할 tool 목록

새 tool(compare_areas, get_sales_trend, recommend_services 등)을 만들면 여기 TOOLS 에 추가한다.
workflow.py 는 이 목록만 보고 LLM 에 tool 을 등록하므로 그래프 코드는 고칠 필요가 없다.
"""
from domain.chatbot.tools.code_tools import lookup_code

TOOLS = [
    lookup_code,
]
