"""경로는 실행 위치와 관계없이 프로젝트 루트를 기준으로 정한다."""

import os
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
