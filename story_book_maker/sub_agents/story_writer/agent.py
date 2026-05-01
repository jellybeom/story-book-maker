"""
StoryWriterAgent — 동화 집필 에이전트.

StoryBookSequentialAgent의 1단계로 실행됩니다.
테마를 전달받아 5페이지 분량의 어린이 동화를
구조화된 데이터(StoryWriterOutput)로 작성하고,
ADK 세션 state의 ``story_writer_output`` 키에 저장합니다.
"""

from google.adk.agents import Agent

from ...callbacks import make_after_callback, make_before_callback
from ...constants import MODEL
from .prompt import STORY_WRITER_DESCRIPTION, STORY_WRITER_INSTRUCTION
from .schemas import StoryWriterOutput

story_writer_agent = Agent(
    name="StoryWriterAgent",
    model=MODEL,
    description=STORY_WRITER_DESCRIPTION,
    instruction=STORY_WRITER_INSTRUCTION,
    output_schema=StoryWriterOutput,
    output_key="story_writer_output",
    before_agent_callback=make_before_callback("✏️ 스토리 작성 중..."),
    after_agent_callback=make_after_callback("✅ 스토리 작성 완료!"),
)
