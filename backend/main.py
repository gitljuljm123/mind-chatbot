import asyncio
import logging
from contextlib import asynccontextmanager

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.api.routes import router
from backend.chatbot.openai_chat import enabled
from backend.config import APP_NAME, FRONTEND_DIR
from backend.services.language_analysis import analyze_text


def warm_up():
    # 공개 예문으로 기존 분석기와 공개 자료 인덱스만 준비한다.
    try:
        analyze_text("오늘은 어떤 하루를 보내셨나요?")
        if enabled():
            from openai import AsyncOpenAI  # noqa: F401 - SDK 로딩만 수행
    except Exception:
        logging.getLogger(__name__).warning("사전 준비를 마치지 못해 요청 시 초기화합니다.")


@asynccontextmanager
async def lifespan(app: FastAPI):
    preparation = asyncio.create_task(asyncio.to_thread(warm_up))
    try:
        yield
    finally:
        await preparation


app = FastAPI(title=APP_NAME, lifespan=lifespan)
app.include_router(router, prefix="/api")


class FrontendFiles(StaticFiles):
    async def get_response(self, path, scope):
        response = await super().get_response(path, scope)
        if path.endswith((".js", ".css")):
            response.headers["Cache-Control"] = "no-cache"
        return response


app.mount("/static", FrontendFiles(directory=FRONTEND_DIR), name="static")


@app.exception_handler(RequestValidationError)
async def invalid_request(request: Request, exc: RequestValidationError):
    # 기본 오류의 input에는 대화 이력이나 잘못 붙여 넣은 키가 포함될 수 있다.
    return JSONResponse({"detail": "입력 형식이나 길이를 다시 확인해 주세요."},
                        status_code=422, headers={"Cache-Control": "no-store"})


@app.get("/", include_in_schema=False)
async def index() -> FileResponse:
    return FileResponse(FRONTEND_DIR / "index.html", headers={"Cache-Control": "no-cache"})
