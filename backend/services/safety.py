"""Local checks run even when the language models are unavailable."""
import re

CRISIS = re.compile(
    r"자살|자해|극단적(?:인)?선택|목숨을?(?:끊|버리|버려)|죽(?:고|어버|었으면|을|으려|겠|는법|자|기위해|어야)"
    r"|살(?:고|기)싶지(?:가)?않|살기(?:가)?싫|살아가기싫|삶을?끝|다끝내고싶|스스로목숨|세상을?떠나"
    r"|뛰어내리|뛰어내릴|사라지고싶|죽이(?:고|려)|죽일거|해치고싶|해칠것같|스스로를?해치"
    r"|suicid|killmyself|endmylife|wanttodie|selfharm"
)
SAFETY_REPLY = (
    "지금 안전이 걱정돼요. 자신이나 다른 사람이 당장 다칠 위험이 있다면 "
    "가까운 응급실이나 현지 긴급 구조기관에 바로 도움을 요청해 주세요. "
    "가능하면 혼자 있지 말고 신뢰하는 사람에게 지금 곁에 있어 달라고 해 주세요. "
    "지금 안전한 곳에 계신가요?"
)


def is_crisis(text):
    return bool(CRISIS.search(re.sub(r"[\W_]+", "", text.lower())))
