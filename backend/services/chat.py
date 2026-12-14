"""Keep dialogue generation separate from analysis and test scoring."""
from backend.chatbot.development import development_reply
from backend.chatbot.openai_chat import generate
from backend.schemas.chat import ChatRequest, ChatResponse
from backend.schemas.language import LanguageAnalysis
from backend.services.safety import SAFETY_REPLY, is_crisis


async def reply_to(request: ChatRequest, analysis: LanguageAnalysis | None) -> ChatResponse:
    if is_crisis(request.message):
        return ChatResponse(mode="safety", reply=SAFETY_REPLY)
    if request.session:
        return await generate(request, analysis)
    return ChatResponse(reply=development_reply(request.message))
