"""경로는 실행 위치와 관계없이 프로젝트 루트를 기준으로 정한다."""

import os
from decimal import Decimal, InvalidOperation
from pathlib import Path

from dotenv import load_dotenv

ROOT_DIR = Path(__file__).resolve().parent.parent
FRONTEND_DIR = ROOT_DIR / "frontend"
TESTS_DIR = ROOT_DIR / "data" / "tests"
LINGUISTICS_DIR = ROOT_DIR / "data" / "linguistics"
EMOTIONS_DIR = ROOT_DIR / "data" / "emotions"
KOTE_DIR = ROOT_DIR / "data" / "training" / "raw" / "kote"
MODEL_PATH = ROOT_DIR / "models" / "emotion_svm.joblib"
MODEL_RECEIPT = ROOT_DIR / "data" / "training" / "processed" / "emotion_svm.local.json"
REPORTS_DIR = ROOT_DIR / "reports"
load_dotenv(ROOT_DIR / ".env", encoding="utf-8-sig")

APP_NAME = os.getenv("APP_NAME", "").strip() or "마음의 언어"
GREETING = os.getenv("APP_GREETING", "").strip() or (
    "안녕하세요. 오늘은 어떤 하루를 보내셨나요?\n편안하게 이야기해 주세요."
)
MESSAGE_LIMIT = 2000


def _limit(name, default, maximum):
    try:
        return min(maximum, max(0, int(os.getenv(name, str(default)))))
    except ValueError:
        return 0  # Invalid limits must not silently enable spending.


CHAT_MODE = os.getenv("CHAT_MODE", "development").strip().lower()
OPENAI_MODEL = os.getenv("OPENAI_MODEL", "gpt-6-luna").strip()
OUTPUT_LIMIT = _limit("OPENAI_MAX_OUTPUT_TOKENS", 256, 1024)
REQUEST_LIMIT = _limit("AI_SESSION_REQUESTS", 12, 100)
TOKEN_LIMIT = _limit("AI_SESSION_TOKENS", 30000, 200000)
PROCESS_LIMIT = _limit("AI_PROCESS_REQUESTS", 40, 200)


def _amount(name: str, default: str) -> Decimal:
    try:
        value = Decimal(os.getenv(name, default))
        if value.is_finite() and Decimal("0.000001") <= value <= 10000:
            return value
    except InvalidOperation:
        pass
    return Decimal(0)


# Estimated local cost, not a balance check. Rates are USD per million tokens.
PROCESS_USD = _amount("AI_PROCESS_BUDGET_USD", "0.10")
INPUT_RATE = _amount("AI_INPUT_USD_PER_MILLION", "0.125")
OUTPUT_RATE = _amount("AI_OUTPUT_USD_PER_MILLION", "0.50")
