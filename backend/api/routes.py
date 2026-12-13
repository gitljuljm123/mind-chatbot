from fastapi import APIRouter

from backend import config
from backend.api.psychology_tests import router as tests_router
from backend.schemas.chat import ChatRequest, ChatResponse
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
async def chat(request: ChatRequest) -> ChatResponse:
    return await reply_to(request.message)
