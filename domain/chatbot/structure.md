# 전체 실행 흐름

```text
사용자 질문
    ↓
endpoint.py       : API 요청 수신
    ↓
service.py        : 메시지 변환 및 그래프 실행
    ↓
workflow.py       : LLM이 질문 해석 및 도구 선택
    ↓
schemas.py        : 도구 입력값 검증 (LookupCodeInput)
    ↓
code_tools.py     : DB 세션 생성 및 조회 함수 호출
    ↓
crud.py           : 검색어 가공 및 SQL 쿼리 실행
    ↓
Database          : 조회 결과 반환
    ↓
code_tools.py     : 조회 결과(dict) 반환
    ↓
workflow.py       : ToolMessage 전달 및 LLM 답변 생성
    ↓
service.py        : 응답 데이터 구성
    ↓
endpoint.py       : API 응답 반환
    ↓
사용자