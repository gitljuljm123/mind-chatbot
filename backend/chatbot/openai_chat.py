"""Only this module may send ordinary chat to OpenAI, after explicit opt-in."""
import asyncio
import json
import logging
import os
import re
from functools import cache
from pathlib import Path

from backend import config
from backend.chatbot.budget import budget
from backend.rag.retrieval import prompt_notes
from backend.schemas.chat import ChatResponse
from backend.schemas.language import LanguageAnalysis

PRIVATE = re.compile(
    r"sk-[A-Za-z0-9_-]{8,}|[\w.+-]+@[\w.-]+\.\w+|https?://\S+"
    r"|\d{6}[- ]?[1-4]\d{6}|(?:\+82[- ]?|0)1[016789][- .]?\d{3,4}[- .]?\d{4}"
    r"|(?:\d[ -]?){9,18}\d|(?:제\s*이름은|이름\s*[:：])\s*[가-힣]{2,4}"
)
EMOJI = re.compile("[\U0001F000-\U0001FAFF\u2600-\u27bf\ufe0f\u200d]")
UNSAFE = re.compile(
    r"https?://|www\.|출처|자료\s*ID|심리\s*테스트|검사\s*결과|\d+\s*(점|%)"
    r"|(?:pct|cbt|sfbt|mi|sq|er)_[a-z_]+|실제\s*상담\s*기록|검색했|검색\s*결과"
    r"|진단(?:합니다|할\s*수\s*있|됩니다)|(?:우울증|조울증|정신질환|[가-힣]+장애|ADHD)\s*(?:입니|이에요|예요|이세요|가?\s*맞)"
    r"|(?:복용|투약|증량|감량)하세요", re.IGNORECASE,
)


def enabled():
    return bool(config.CHAT_MODE == "openai" and config.OPENAI_MODEL and config.OUTPUT_LIMIT >= 16
                and config.REQUEST_LIMIT and config.TOKEN_LIMIT and config.PROCESS_LIMIT
                and config.PROCESS_USD and config.INPUT_RATE and config.OUTPUT_RATE
                and os.getenv("OPENAI_API_KEY", "").strip())


@cache
def instructions():
    return (Path(__file__).parent / "prompts/system.txt").read_text(encoding="utf-8")


def clean(text):
    return PRIVATE.sub("[비공개]", text)


def make_input(request, analysis: LanguageAnalysis | None):
    # Redact before trimming. The browser only supplies previous opted-in turns.
    context = [{"사용자": clean(t.user)[:240], "응답": clean(t.assistant)[:240]}
               for t in request.context[-3:]]
    hints = {}
    if analysis:
        topic = analysis.topic_classification
        if topic and topic.primary:
            hints["주제 후보"] = topic.primary
        fusion = analysis.emotion_fusion
        if fusion.comparison == "overlap" and fusion.matched:
            hints["감정 후보"] = fusion.matched[:3]
    notes = prompt_notes(analysis.rag_retrieval) if analysis else []
    return json.dumps({"앞선 대화": context, "대화 단서": hints, "참고 자료": notes,
                       "현재 발화": clean(request.message)}, ensure_ascii=False, separators=(",", ":"))


def fallback(reason):
    return ChatResponse(mode="fallback", reply=reason + " 자동으로 다시 전송하지 않아요. 개발 모드로 계속할 수 있어요.")


async def _send(payload, system):
    from openai import AsyncOpenAI

    # The SDK can set its log level on import. Suppress request diagnostics afterwards.
    for name in ("openai", "httpx2", "httpcore2"):
        logging.getLogger(name).setLevel(logging.CRITICAL)

    async with AsyncOpenAI(api_key=os.environ["OPENAI_API_KEY"].strip(),
                           base_url="https://api.openai.com/v1",
                           max_retries=0, timeout=15.0) as client:
        extra = {"reasoning": {"effort": "none"}} if config.OPENAI_MODEL.startswith("gpt-6-luna") else {}
        return await client.responses.create(
            model=config.OPENAI_MODEL, instructions=system, input=payload,
            max_output_tokens=config.OUTPUT_LIMIT, store=False, **extra,
        )


async def generate(request, analysis: LanguageAnalysis | None):
    if not enabled():
        return fallback("외부 AI 연결이 꺼져 있어요.")
    try:
        payload = make_input(request, analysis)
        system = instructions()
    except Exception:
        return fallback("대화 자료를 준비하지 못했어요.")
    # Conservative byte-based reservation for text plus request framing and output.
    reserved = len((payload + system).encode("utf-8")) + 512 + config.OUTPUT_LIMIT
    if not budget.reserve(request.session, reserved):
        return fallback("세션이 만료됐거나 사용 한도 또는 동시 요청 제한에 걸렸어요.")
    actual = output = None
    try:
        async with asyncio.timeout(20):
            result = await _send(payload, system)
        usage = getattr(result, "usage", None)
        actual = getattr(usage, "total_tokens", None)
        output = getattr(usage, "output_tokens", None)
        reply = EMOJI.sub("", result.output_text or "").strip()
        if (result.status != "completed" or not reply or UNSAFE.search(reply) or PRIVATE.search(reply)
                or os.environ["OPENAI_API_KEY"].strip() in reply):
            return fallback("완성된 안전한 답변을 받지 못했어요.")
        return ChatResponse(mode="openai", reply=reply)
    except TimeoutError:
        return fallback("AI 응답 대기 시간이 지났어요.")
    except Exception as exc:
        # Do not expose upstream error text, headers, IDs or keys.
        if getattr(exc, "status_code", None) == 429:
            return fallback("외부 AI 요청 한도나 결제 잔액을 확인해 주세요.")
        if type(exc).__name__ == "APITimeoutError":
            return fallback("AI 응답 대기 시간이 지났어요.")
        return fallback("외부 AI에 연결하지 못했어요.")
    finally:
        budget.finish(request.session, reserved, actual, output)
