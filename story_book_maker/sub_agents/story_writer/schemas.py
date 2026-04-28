"""
StoryWriterAgent 출력 스키마 정의.

output_schema로 LLM의 응답 구조를 강제하고,
output_key("story_writer_output")를 통해 ADK 세션 state에 저장됩니다.

Classes:
    PageOutput: 동화책 한 페이지의 텍스트·시각 정보·슬라이드 메타데이터.
    StoryWriterOutput: 5페이지 동화책 전체 구조 (PageOutput 리스트 포함).
"""

from typing import List
from pydantic import BaseModel, Field
from ...constants import MAX_TOTAL_DURATION_SECONDS, STORY_PAGE_COUNT


class PageOutput(BaseModel):
    """동화책 한 페이지의 콘텐츠 및 슬라이드 메타데이터.

    IllustratorAgent는 이 데이터를 읽어 이미지를 생성하고
    슬라이드쇼 타이밍을 결정합니다.
    """

    id: int = Field(
        description=(
            "페이지 번호 (1-based). "
            f"1 이상 {STORY_PAGE_COUNT} 이하의 정수여야 합니다."
        ),
        ge=1,
        le=STORY_PAGE_COUNT,
    )

    text: str = Field(
        description=(
            "해당 페이지에 표시될 어린이 동화 텍스트. "
            "5~8세를 대상으로 1~3문장 이내로 작성합니다. "
            "쉬운 단어와 리듬감 있는 문장을 사용하세요."
        ),
        min_length=1,
    )

    visual_description: str = Field(
        description=(
            "이미지 생성 AI(Illustrator)에게 전달되는 시각적 프롬프트. "
            "반드시 영어로 작성하며, 캐릭터의 행동·구도·배경·색감·화풍을 "
            "구체적으로 묘사합니다. "
            "예: 'A small white rabbit standing in front of a mushroom house, "
            "soft watercolor style, warm morning light'"
        ),
        min_length=10,
    )

    duration: int = Field(
        description=(
            "슬라이드쇼에서 이 페이지가 표시되는 시간(초). "
            f"2 이상 6 이하여야 하며, 모든 페이지의 합계는 "
            f"{MAX_TOTAL_DURATION_SECONDS}초 이하여야 합니다."
        ),
        ge=2,
        le=6,
    )


class StoryWriterOutput(BaseModel):
    """StoryWriterAgent의 최종 출력 — 동화책 전체 구조.

    ADK 세션 state의 ``story_writer_output`` 키에 저장되며,
    IllustratorAgent가 이를 참조하여 각 페이지 이미지를 생성합니다.
    """

    topic: str = Field(
        description=(
            "사용자가 요청한 동화의 테마 또는 주제. "
            "예: '우정', '용감한 토끼의 모험', '바닷속 친구들'"
        ),
        min_length=1,
    )

    total_duration: int = Field(
        description=(
            "모든 페이지의 duration 합계(초). "
            f"반드시 {MAX_TOTAL_DURATION_SECONDS}초 이하여야 합니다. "
            "슬라이드쇼 전체 재생 길이를 나타냅니다."
        ),
        ge=STORY_PAGE_COUNT * 2,  # 페이지 수 × 최소 duration
        le=MAX_TOTAL_DURATION_SECONDS,
    )

    pages: List[PageOutput] = Field(
        description=(
            f"동화책을 구성하는 {STORY_PAGE_COUNT}개 페이지의 목록. "
            "반드시 id 오름차순으로 정렬되어야 하며, "
            f"페이지 수는 정확히 {STORY_PAGE_COUNT}개여야 합니다."
        ),
        min_length=STORY_PAGE_COUNT,
        max_length=STORY_PAGE_COUNT,
    )
