"""경로는 실행 위치와 관계없이 프로젝트 루트를 기준으로 정한다."""

import os
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
TESTS_DIR = ROOT_DIR / "data" / "tests"
load_dotenv(ROOT_DIR / ".env", encoding="utf-8-sig")

APP_NAME = os.getenv("APP_NAME", "").strip() or "Mind Chatbot"
GREETING = os.getenv("APP_GREETING", "").strip() or "오늘은 어떤 하루였나요?"
MESSAGE_LIMIT = 2000
