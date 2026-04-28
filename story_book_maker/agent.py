"""
BookMakerAgent — 동화책 제작 파이프라인의 루트(오케스트레이터) 에이전트.

사용자와 대화하여 테마를 수집한 뒤, StoryWriterAgent → IllustratorAgent 순으로
하위 에이전트를 호출하고 최종 결과를 사용자에게 전달합니다.
"""

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from .prompt import STORY_BOOK_MAKER_DESCRIPTION, STORY_BOOK_MAKER_INSTRUCTION
from .constants import MODEL
from .sub_agents.story_writer.agent import story_writer_agent
from .sub_agents.illustrator.agent import illustrator_agent

story_book_maker_agent = Agent(
    name="StoryBookMakerAgent",
    model=MODEL,
    description=STORY_BOOK_MAKER_DESCRIPTION,
    instruction=STORY_BOOK_MAKER_INSTRUCTION,
    tools=[
        AgentTool(story_writer_agent),
        AgentTool(illustrator_agent),
    ],
)

root_agent = story_book_maker_agent
