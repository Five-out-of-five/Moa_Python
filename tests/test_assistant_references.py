"""어시스턴트 근거는 답변이 실제로 다룬 카드·업무·투표만 남긴다."""

from app.domains.assistant.schemas import AssistantContext
from app.domains.assistant.service import build_references

# 2026-11-29 운영 방 9 의 카드 제목 일부
CONTEXT = AssistantContext.model_validate(
    {
        "cards": [
            {"id": 1, "title": "회의는 매일 아침에 하자"},
            {"id": 2, "title": "코드 리뷰어 1명과 필수 체크리스트 도입을 통한 효율과 품질 병행"},
            {"id": 3, "title": "핵심 업무 시간 보호를 위한 격일 아침 메신저 싱크 진행"},
            {"id": 4, "title": "문서는 노션에만 쓰기"},
            {"id": 5, "title": "배포는 금요일에 하기"},
            {"id": 6, "title": "주 3회 15분 아침 회의 (수정 채택)"},
        ],
        "tasks": [{"id": 7, "title": "배포 체크리스트 정리"}],
        "votes": [{"id": 8, "title": "회의 요일"}],
    }
)
ALL = {"card": [1, 2, 3, 4, 5, 6], "task": [7], "vote": [8]}


def _ids(refs: dict, kind: str) -> list[int]:
    return [item["id"] for item in refs[kind]]


def test_mood_answer_drops_all_cards():
    # 운영에서 실제로 나온 답: 기분만 말했는데 카드가 전부 근거로 붙었다.
    # 기분 답의 "1명" 에 카드 제목의 "1명과" 가 걸리면 안 된다.
    refs = build_references(ALL, CONTEXT, "팀원들의 기분은 피곤함 1명, 좋음 1명으로 확인됩니다.")
    assert refs == {"cards": [], "tasks": [], "votes": []}


def test_keeps_only_cards_the_answer_talks_about():
    answer = "배포 관련 의견으로는 금요일 오후 배포가 좋았다는 의견이 있고, 노션에 문서를 모으자는 의견도 있습니다."
    refs = build_references(ALL, CONTEXT, answer)
    assert _ids(refs, "cards") == [4, 5]
    assert _ids(refs, "tasks") == [7]  # '배포' 가 언급됨
    assert _ids(refs, "votes") == []  # '회의 요일' 의 '요일' 이 '금요일' 안에 걸리면 안 된다


def test_paraphrased_mentions_still_count():
    # 제목을 그대로 쓰지 않고 바꿔 말해도 핵심 단어가 있으면 남긴다.
    answer = "아침에 메신저로 격일 공유하자는 제안과, 리뷰어를 줄이고 체크리스트를 쓰자는 제안이 있습니다."
    assert _ids(build_references(ALL, CONTEXT, answer), "cards") == [1, 2, 3, 6]


def test_without_answer_keeps_every_known_id():
    # 답변을 넘기지 않으면 예전처럼 방에 있는 ID 만 거른다.
    refs = build_references({"card": [1, 99], "task": [], "vote": []}, CONTEXT)
    assert _ids(refs, "cards") == [1]
