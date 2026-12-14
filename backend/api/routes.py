from fastapi import APIRouter, Response
from fastapi.concurrency import run_in_threadpool

from backend import config
from backend.chatbot.budget import budget
from backend.chatbot.openai_chat import enabled
from backend.api.psychology_tests import router as tests_router
from backend.schemas.chat import AnalyzedChatResponse, ChatRequest, ChatResponse
from backend.schemas.language import AnalysisRequest, LanguageAnalysis
from backend.services.language_analysis import analyze_message, analyze_text
from backend.services.chat import reply_to

router = APIRouter()
router.include_router(tests_router)


@router.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@router.get("/config")
async def public_config() -> dict[str, str | int]:
    # 환경변수 전체를 반환하지 않고 화면에 필요한 값만 공개한다.
    return {
        "name": config.APP_NAME,
        "greeting": config.GREETING,
        "message_limit": config.MESSAGE_LIMIT,
    }


@router.post("/chat/session")
async def start_chat(response: Response) -> dict:
    """Issue only an opaque, short-lived budget ID. No external request."""
    response.headers["Cache-Control"] = "no-store"
    return {"session": budget.create() if enabled() else None}


@router.post("/chat")
async def chat(request: ChatRequest, response: Response,
               analyze: bool = False) -> AnalyzedChatResponse | ChatResponse:
    response.headers["Cache-Control"] = "no-store"
    analysis = None
    unavailable = False
    if analyze or request.session:
        try:
            analysis = await run_in_threadpool(analyze_message, request.message)
        except Exception:
            # 분석기 실패와 단순 번호 입력을 구분하고 대화와 안전 안내는 유지한다.
            unavailable = True
    reply = await reply_to(request, analysis)
    if request.session and reply.mode in ("openai", "fallback"):
        reply.usage = budget.summary(request.session)
    if not analyze:
        return reply
    return AnalyzedChatResponse(**reply.model_dump(), analysis=analysis, analysis_unavailable=unavailable)


@router.post("/analyze")
def analyze(request: AnalysisRequest, response: Response) -> LanguageAnalysis:
    response.headers["Cache-Control"] = "no-store"
    return analyze_text(request.text)
