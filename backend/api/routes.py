from fastapi import APIRouter, Response
from fastapi.concurrency import run_in_threadpool

from backend import config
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


@router.post("/chat")
async def chat(request: ChatRequest, response: Response,
               analyze: bool = False) -> AnalyzedChatResponse | ChatResponse:
    response.headers["Cache-Control"] = "no-store"
    reply = await reply_to(request.message)
    if not analyze:
        return reply
    analysis = await run_in_threadpool(analyze_message, request.message)
    return AnalyzedChatResponse(**reply.model_dump(), analysis=analysis)


@router.post("/analyze")
def analyze(request: AnalysisRequest, response: Response) -> LanguageAnalysis:
    response.headers["Cache-Control"] = "no-store"
    return analyze_text(request.text)
