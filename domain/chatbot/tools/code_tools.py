"""코드 매핑 tool
챗봇이 서울시 자치구·행정동·업종의 이름과 코드를 조회할 때 사용하는 도구이다.

예를 들어 사용자가 “성수동이 어느 구야?”라고 물으면:
LLM이 lookup_code 호출을 선택한다.
도구가 keyword="성수동", kind="dong"을 받아 crud.py에 DB 조회를 요청한다.
조회 결과를 LLM에 전달하고, LLM이 이를 바탕으로 답변한다.


tool 은 '인자 검증 → crud/service 호출 → 작은 JSON 반환' 만 한다.
본문 로직은 crud.search_codes 에 있으므로, 나중에 MCP 서버로 옮길 때도 이 파일만 바꾸면 된다.
"""
import logging

from langchain_core.tools import tool
from sqlalchemy.exc import SQLAlchemyError

from db.database import SessionLocal
from domain.chatbot import crud
from domain.chatbot.schemas import CodeKind, LookupCodeInput

logger = logging.getLogger(__name__)


@tool("lookup_code", args_schema=LookupCodeInput)
def lookup_code(keyword: str, kind: CodeKind = "all") -> dict:
    """서울시 자치구·행정동·업종의 이름과 코드를 서로 찾아준다.

    이럴 때 사용한다:
    - 행정동이 어느 자치구에 속하는지 물을 때 (예: "성수동이 어느 구야?")
    - 업종 코드나 업종명을 물을 때 (예: "카페 업종 코드가 뭐야?", "CS100010이 무슨 업종이야?")
    - 자치구에 속한 행정동이나 지역 코드를 물을 때 (예: "반포동 코드 알려줘")
    - 다른 분석을 하기 전에 사용자가 말한 지역·업종 이름을 코드로 바꿔야 할 때

    사용하지 않는다: 매출·점포수 같은 수치 질문 (이 tool 은 이름·코드만 돌려준다).

    결과가 여러 건이면 모두 근거로 쓰고, 어느 것인지 애매하면 사용자에게 확인한다.
    결과가 없으면 더 짧은 표현이나 비슷한 말로 한 번 더 호출할 수 있다.
    """
    try:
        with SessionLocal() as db:
            return crud.search_codes(db, keyword, kind)
    except SQLAlchemyError:
        logger.exception("lookup_code DB 조회 실패: keyword=%s kind=%s", keyword, kind)
        return {"keyword": keyword, "kind": kind, "results": [], "error": "데이터베이스 조회 중 오류가 발생했습니다."}
