"""
IllustratorAgent 출력 스키마 정의.

output_schema로 LLM의 응답 구조를 강제하고,
output_key("illustrator_output")를 통해 ADK 세션 state에 저장됩니다.

Classes:
    IllustratorPageOutput: 생성된 이미지의 페이지 번호와 Artifact 파일명.
    IllustratorOutput: 5페이지 전체 일러스트 결과 (IllustratorPageOutput 리스트 포함).
"""

from typing import List
from pydantic import BaseModel, Field
from ...constants import STORY_PAGE_COUNT


class IllustratorPageOutput(BaseModel):
    """생성된 이미지 한 페이지의 메타데이터."""

    id: int = Field(
        description=f"페이지 번호 (1-based). 1 이상 {STORY_PAGE_COUNT} 이하의 정수.",
        ge=1,
        le=STORY_PAGE_COUNT,
    )
    image_artifact_id: str = Field(
        description=("Artifact로 저장된 이미지의 파일명. " "예: 'page_1_image.jpeg'"),
    )


class IllustratorOutput(BaseModel):
    """
    IllustratorAgent의 최종 출력 — 전체 페이지 일러스트 결과.

    ADK 세션 state의 ``illustrator_output`` 키에 저장됩니다.
    """

    pages: List[IllustratorPageOutput] = Field(
        description=(
            f"일러스트가 완성된 {STORY_PAGE_COUNT}개 페이지의 목록. "
            "반드시 id 오름차순으로 정렬되어야 합니다."
        ),
        min_length=STORY_PAGE_COUNT,
        max_length=STORY_PAGE_COUNT,
    )
