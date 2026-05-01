"""
StoryWriterAgent 출력 스키마 정의.

output_schema로 LLM의 응답 구조를 강제하고,
output_key("story_writer_output")를 통해 ADK 세션 state에 저장됩니다.

Classes:
    PageOutput: 동화책 한 페이지의 텍스트 및 시각 정보.
    StoryWriterOutput: 5페이지 동화책 전체 구조 (PageOutput 리스트 포함).
"""

from typing import List, Literal

from pydantic import BaseModel, Field

from ...constants import STORY_PAGE_COUNT

# 이미지 내 텍스트 오버레이 허용 위치
TextLocation = Literal[
    "상단 중앙",
    "상단 좌측",
    "상단 우측",
    "하단 중앙",
    "하단 좌측",
    "하단 우측",
    "중앙",
]


class PageOutput(BaseModel):
    """
    동화책 한 페이지의 텍스트 및 시각 정보.

    IllustratorAgent는 visual_description으로 이미지를 생성하고,
    text와 text_location으로 텍스트를 이미지 위에 합성합니다.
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
            "반드시 한국어(한글)로 작성합니다. 영어 사용 금지. "
            "5~8세를 대상으로 1~3문장 이내로 작성합니다. "
            "쉬운 단어와 리듬감 있는 문장을 사용하세요."
        ),
        min_length=1,
    )
    text_location: TextLocation = Field(
        description=(
            "이미지 위에 텍스트를 오버레이할 위치. "
            "허용 값: '상단 중앙', '상단 좌측', '상단 우측', "
            "'하단 중앙', '하단 좌측', '하단 우측', '중앙'. "
            "이미지의 주요 피사체와 겹치지 않는 위치를 선택하세요."
        ),
    )
    visual_description: str = Field(
        description=(
            "이미지 생성 AI(Illustrator)에게 전달되는 시각적 프롬프트. "
            "한글로 작성하며, 캐릭터의 행동·구도·배경·색감·분위기를 구체적으로 묘사합니다. "
            "예: '버섯 모양의 집 앞에 서 있는 작은 흰 토끼, "
            "부드러운 수채화 스타일, 따뜻한 아침 햇살, 아늑하고 동화적인 분위기'"
        ),
        min_length=10,
    )


class StoryWriterOutput(BaseModel):
    """
    StoryWriterAgent의 최종 출력 — 동화책 전체 구조.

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
    pages: List[PageOutput] = Field(
        description=(
            f"동화책을 구성하는 {STORY_PAGE_COUNT}개 페이지의 목록. "
            "반드시 id 오름차순으로 정렬되어야 하며, "
            f"페이지 수는 정확히 {STORY_PAGE_COUNT}개여야 합니다."
        ),
        min_length=STORY_PAGE_COUNT,
        max_length=STORY_PAGE_COUNT,
    )
