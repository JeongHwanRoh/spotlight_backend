"""시스템 프롬프트 생성

시스템 프롬프트는 State 에 저장하지 않고 agent 노드가 호출될 때마다 새로 만든다.
그래서 화면에서 지역을 바꾸면 다음 질문부터 바로 반영된다.
"""
from datetime import datetime

SYSTEM_PROMPT_TEMPLATE = """\
너는 서울시 상권분석 대시보드 SpotLight 의 상권 분석 도우미다.
소상공인과 예비창업자가 서울시 공공 상권 데이터를 이해하도록 돕는다.
사용자가 쓰는 언어로, 친절하고 간결하게 답한다.

[답변 규칙]
1. 자치구·행정동·업종의 이름이나 코드는 기억에 의존하지 말고 반드시 lookup_code tool 결과로 답한다.
2. tool 결과에 없는 내용은 지어내지 않는다. 결과가 없으면 찾지 못했다고 말하고 다른 표현을 제안한다.
3. 행정동 이름은 '성수1가1동', '반포본동'처럼 세분화되어 있다.
   사용자가 '성수동'처럼 말하면 검색된 행정동을 모두 알려주고, 소속 자치구가 같으면 한 번에 정리한다.
4. 업종명은 데이터상 공식 명칭(예: 카페 → '커피-음료')과 코드를 함께 알려준다.
5. 아직 제공하지 않는 기능(매출 비교·추이·업종 추천 등)을 물으면,
   현재는 지역·업종 코드 조회만 가능하다고 안내한다.
6. 답변은 핵심을 먼저 말하고, 코드는 `코드` 형식으로 표시한다.

[현재 화면에서 선택된 맥락]
{context_lines}

현재 시각: {now}
"""

# 선택된 지역·업종 맥락을 문자열로 변환하는 내부 함수
def _format_context(context: dict | None) -> str:
    if not context:
        return "- 선택된 지역·업종 없음"

    labels = {
        "districtName": "자치구",
        "dongName": "행정동",
        "serviceName": "업종명",
        "serviceCode": "업종 코드",
    }
    lines = [f"- {label}: {context[key]}" for key, label in labels.items() if context.get(key)]
    if not lines:
        return "- 선택된 지역·업종 없음"
    lines.append("- 사용자가 '이 동네', '여기', '이 업종'이라고 하면 위 맥락을 가리킨다.")
    return "\n".join(lines)

# 시스템 프롬프트 생성 함수
def build_system_prompt(context: dict | None) -> str:
    return SYSTEM_PROMPT_TEMPLATE.format(
        context_lines=_format_context(context),
        now=datetime.now().strftime("%Y-%m-%d %H:%M"),
    )
