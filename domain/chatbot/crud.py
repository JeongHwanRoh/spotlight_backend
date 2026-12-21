"""챗봇용 DB 조회 함수

여기서는 SELECT 만 하고, 문장 생성·해석은 LLM 에 맡긴다.
모델은 dashboard 도메인의 ORM 모델을 그대로 재사용한다.
"""

import re

from sqlalchemy import case, func, or_, select
from sqlalchemy.orm import Session

from domain.chatbot.config import SERVICE_ALIASES, ChatbotConfig
from domain.chatbot.schemas import CodeKind
from domain.dashboard.models import District, Dong, Service

# 코드 형식: 자치구 5자리 숫자 / 행정동 8자리 숫자 / 업종 'CS' + 6자리 숫자
_DISTRICT_CODE = re.compile(r"^\d{5}$")
_DONG_CODE = re.compile(r"^\d{8}$")
_SERVICE_CODE = re.compile(r"^[A-Z]{2}\d{6}$")

# 검색어 끝에 붙은 말 중 검색에 방해되는 표현 ("카페 업종" → "카페")
_NOISE_SUFFIXES = ("업종코드", "업종", "코드", "가게")


# ---------------------------------------------------------------------------
# 0. 유틸리티 함수
# ---------------------------------------------------------------------------

# 공백 제거 + 영문 대문자화 (코드 비교용)
def _normalize(keyword: str) -> str:
    kw = re.sub(r"\s+", "", keyword or "") # keyword가 빈 문자열인 경우 ""로 대체
    for suffix in _NOISE_SUFFIXES:  # 불필요한 접미사(노이즈) 1회 제거
        if kw.endswith(suffix) and len(kw) > len(suffix):
            kw = kw[: -len(suffix)]
            break
    return kw.upper() if re.fullmatch(r"[A-Za-z]{2}\d{6}", kw) else kw # 영문자 2자리 + 숫자 6자리 패턴일때만 대문자 변환



# 지역 검색어 패턴 생성 함수
"""
'성수동' 은 실제 행정동명이 '성수1가1동', '성수2가3동' 등이라 그대로는 검색되지 않는다.
그래서 끝의 '동'/'구' 를 뗀 어간('성수')도 함께 검색한다.
단, '중구'처럼 2글자는 어간('중')이 너무 넓어지므로 3글자 이상일 때만 뗀다.
"""
def _region_patterns(kw: str) -> list[str]:

    patterns = [kw]
    if len(kw) >= 3 and kw[-1] in ("동", "구"):
        patterns.append(kw[:-1])
    return patterns


# 업종 검색어 패턴 생성 함수
# 업종 검색어 패턴: 원문 + 별칭(SERVICE_ALIASES)
def _service_patterns(kw: str) -> list[str]:
    patterns = [kw]
    for alias in SERVICE_ALIASES.get(kw, []):
        if alias not in patterns:
            patterns.append(alias)
    return patterns


# 정렬 우선순위 생성 함수
# 정확히 일치 → 앞부분 일치 → 그 외 순으로 정렬
def _rank(column, patterns: list[str]):
    return case(
        (column.in_(patterns), 0), 
        (or_(*[column.startswith(p, autoescape=True) for p in patterns]), 1),
        else_=2,
    )

# ---------------------------------------------------------------------------
# 1. 자치구 검색 함수
# ---------------------------------------------------------------------------
def _search_districts(db: Session, kw: str, limit: int) -> list[dict]:
    if _DISTRICT_CODE.match(kw):
        cond = District.district_code == kw
        patterns = [kw]
    else:
        patterns = _region_patterns(kw)
        cond = or_(*[District.district_name.contains(p, autoescape=True) for p in patterns])

    stmt = (
        select(District.district_code, District.district_name)
        .where(cond)
        .order_by(_rank(District.district_name, patterns), District.district_name)
        .limit(limit)
    )
    return [
        {"type": "district", "code": r.district_code, "name": r.district_name}
        for r in db.execute(stmt).all()
    ]

# ---------------------------------------------------------------------------
# 2. 행정동 검색 함수
# ---------------------------------------------------------------------------
def _search_dongs(db: Session, kw: str, limit: int) -> list[dict]:
    if _DONG_CODE.match(kw):
        cond = Dong.dong_code == kw
        patterns = [kw]
    else:
        patterns = _region_patterns(kw)
        cond = or_(*[Dong.dong_name.contains(p, autoescape=True) for p in patterns])

    stmt = (
        select(Dong.dong_code, Dong.dong_name, Dong.district_code, District.district_name)
        .join(District, Dong.district_code == District.district_code, isouter=True)
        .where(cond)
        .order_by(_rank(Dong.dong_name, patterns), Dong.dong_name)
        .limit(limit)
    )
    return [
        {
            "type": "dong",
            "code": r.dong_code,
            "name": r.dong_name,
            "district_code": r.district_code,
            "district_name": r.district_name,
        }
        for r in db.execute(stmt).all()
    ]


# ---------------------------------------------------------------------------
# 3. 업종 검색 함수
# ---------------------------------------------------------------------------
def _search_services(db: Session, kw: str, limit: int) -> list[dict]:
    # 주의: dashboard 모델에서 업종명 속성명이 'Service_name'(대문자 S)으로 정의되어 있다.
    name_col = Service.Service_name
    if _SERVICE_CODE.match(kw):
        cond = Service.service_code == kw
        patterns = [kw]
    else:
        patterns = _service_patterns(kw)
        cond = or_(*[name_col.contains(p, autoescape=True) for p in patterns])

    stmt = (
        select(Service.service_code, func.coalesce(name_col, Service.service_code).label("name"))
        .where(cond)
        .order_by(_rank(name_col, patterns), Service.service_code)
        .limit(limit)
    )
    return [{"type": "service", "code": r.service_code, "name": r.name} for r in db.execute(stmt).all()]


# ---------------------------------------------------------------------------
# 4. 자치구/행정동/업종 이름 ↔ 코드 매핑 검색 함수
# ---------------------------------------------------------------------------
"""자치구/행정동/업종 이름 ↔ 코드 매핑 검색

    Args:
        keyword: 이름 또는 코드 ('성수동', '강남구', '카페', 'CS100010', '11200650' 등)
        kind: 'district' | 'dong' | 'service' | 'all'
        limit: 대상별 최대 결과 수

    Returns:
        {"keyword", "kind", "results": [...], "truncated": bool, "note": str | None}
        - results 의 각 항목은 type(district/dong/service), code, name 을 갖고
          행정동은 소속 자치구(district_code, district_name)를 함께 갖는다.
""" 
def search_codes(
    db: Session,
    keyword: str,
    kind: CodeKind = "all",
    limit: int = ChatbotConfig.SEARCH_LIMIT,
) -> dict:

    kw = _normalize(keyword)
    if not kw:
        return {"keyword": keyword, "kind": kind, "results": [], "truncated": False, "note": "검색어가 비어 있습니다."}

    searchers = {
        "district": _search_districts,
        "dong": _search_dongs,
        "service": _search_services,
    }
    targets = list(searchers) if kind == "all" else [kind]

    results: list[dict] = []
    truncated = False
    for target in targets:
        rows = searchers[target](db, kw, limit + 1)  # 1건 더 조회해서 잘림 여부 판단
        if len(rows) > limit:
            truncated = True
            rows = rows[:limit]
        results.extend(rows)

    note = None
    if not results:
        note = "일치하는 결과가 없습니다. 다른 표현(예: '성수동' → '성수', '카페' → '커피')으로 다시 검색해 보세요."
    elif truncated:
        note = f"결과가 많아 대상별 상위 {limit}건만 표시했습니다. 더 구체적인 이름으로 검색하세요."

    return {"keyword": keyword, "kind": kind, "results": results, "truncated": truncated, "note": note}
