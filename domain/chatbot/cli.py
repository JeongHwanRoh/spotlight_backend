"""챗봇 로컬 테스트용 CLI (CLI 기반 챗봇의 main.py 역할)

backend 폴더에서 실행한다.

    # 1) LLM 없이 DB 코드 검색만 확인
    python -m domain.chatbot.cli --search 성수동 dong
    python -m domain.chatbot.cli --search 카페 service

    # 2) LLM + tool 호출까지 대화로 확인 (OPENAI_API_KEY 필요)
    python -m domain.chatbot.cli
"""
import json
import sys

from domain.chatbot.schemas import ChatContext, ChatMessage


def search_only(keyword: str, kind: str = "all") -> None:
    from db.database import SessionLocal
    from domain.chatbot.crud import search_codes

    with SessionLocal() as db:
        print(json.dumps(search_codes(db, keyword, kind), ensure_ascii=False, indent=2))


def chat_loop() -> None:
    from domain.chatbot.service import run_chat

    history: list[ChatMessage] = []
    context = ChatContext()  # 필요하면 ChatContext(districtName="성동구") 처럼 맥락을 넣어 테스트
    print("SpotLight 챗봇 테스트 (종료: q)")

    while True:
        user_input = input("\n👤 User : ").strip()
        if user_input.lower() in ("q", "quit", "exit"):
            break
        if not user_input:
            continue

        history.append(ChatMessage(role="user", content=user_input))
        response = run_chat(history, context)

        for call in response.toolCalls:
            print(f"   🔧 {call['name']}({json.dumps(call['args'], ensure_ascii=False)})")
        print(f"🤖 AI   : {response.answer}")
        history.append(ChatMessage(role="assistant", content=response.answer))


if __name__ == "__main__":
    if len(sys.argv) >= 3 and sys.argv[1] == "--search":
        search_only(sys.argv[2], sys.argv[3] if len(sys.argv) > 3 else "all")
    else:
        chat_loop()
