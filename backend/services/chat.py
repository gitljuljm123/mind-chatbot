"""분석, 검색, 응답 생성을 연결할 진입점. 요청 간 대화 상태를 보관하지 않는다."""

from backend.chatbot.development import development_reply
from backend.schemas.chat import ChatResponse


async def reply_to(message: str) -> ChatResponse:
    # 현재는 키 유무에 관계없이 로컬 개발 응답만 사용한다.
    return ChatResponse(reply=development_reply(message))
