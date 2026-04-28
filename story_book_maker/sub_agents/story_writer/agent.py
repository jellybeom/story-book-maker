"""
StoryWriterAgent — 동화 집필 에이전트.

BookMakerAgent로부터 테마를 전달받아 5페이지 분량의 어린이 동화를
구조화된 데이터(StoryWriterOutput)로 작성하고,
ADK 세션 state의 ``story_writer_output`` 키에 저장합니다.

출력 스키마:
    StoryWriterOutput
        ├── topic: str
        ├── total_duration: int
        └── pages: List[PageOutput]
                ├── id: int
                ├── text: str
                ├── visual_description: str
                └── duration: int
"""

from google.adk.agents import Agent
from .prompt import STORY_WRITER_DESCRIPTION, STORY_WRITER_INSTRUCTION
from .schemas import StoryWriterOutput
from ...constants import MODEL


story_writer_agent = Agent(
    name="StoryWriterAgent",
    model=MODEL,
    description=STORY_WRITER_DESCRIPTION,
    instruction=STORY_WRITER_INSTRUCTION,
    output_schema=StoryWriterOutput,
    output_key="story_writer_output",
)
