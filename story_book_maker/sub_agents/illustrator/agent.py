"""
IllustratorAgent — 동화책 일러스트레이션 에이전트.

ADK 세션 state의 ``story_writer_output``을 읽어 각 페이지의
``visual_description``을 이미지로 변환하고, 결과를 Artifact 및
``illustrator_output`` state 키에 저장합니다.

의존 도구:
    generate_images — 텍스트 프롬프트를 받아 이미지를 생성하고
                      ArtifactService에 저장한 뒤 artifact_id를 반환합니다.
                      (별도 tools/ 모듈에서 구현 후 주입 필요)

Note:
    output_key는 최종 메타데이터(텍스트 + artifact_id 매핑)를 state에 저장합니다.
    실제 이미지 바이너리는 ArtifactService를 통해 Artifact로 별도 관리됩니다.
    두 저장소는 역할이 다르므로 혼동하지 마세요.
"""

from google.adk.agents import Agent
from .prompt import ILLUSTRATOR_DESCRIPTION, ILLUSTRATOR_INSTRUCTION
from .schemas import IllustratorOutput
from .tools import generate_images
from ...constants import MODEL

illustrator_agent = Agent(
    name="IllustratorAgent",
    model=MODEL,
    description=ILLUSTRATOR_DESCRIPTION,
    instruction=ILLUSTRATOR_INSTRUCTION,
    output_schema=IllustratorOutput,
    output_key="illustrator_output",
    tools=[generate_images],
)
