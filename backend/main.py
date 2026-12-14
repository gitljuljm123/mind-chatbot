from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from backend.api.routes import router
from backend.config import APP_NAME, FRONTEND_DIR

app = FastAPI(title=APP_NAME)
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
