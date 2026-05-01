"""
StoryBookMakerAgent — 동화책 제작 파이프라인의 루트 오케스트레이터 에이전트.

사용자와 대화하여 테마를 수집한 뒤, StoryBookSequentialAgent(AgentTool)로
전체 파이프라인(스토리 작성 → 이미지 병렬 생성)을 위임하고
최종 결과를 사용자에게 전달합니다.
"""

from google.adk.agents import Agent
from google.adk.tools.agent_tool import AgentTool
from .callbacks import make_after_callback, make_before_callback
from .constants import MODEL
from .prompt import STORY_BOOK_MAKER_DESCRIPTION, STORY_BOOK_MAKER_INSTRUCTION
from .sub_agents.sequential_agent import story_book_sequential_agent

story_book_maker_agent = Agent(
    name="StoryBookMakerAgent",
    model=MODEL,
    description=STORY_BOOK_MAKER_DESCRIPTION,
    instruction=STORY_BOOK_MAKER_INSTRUCTION,
    tools=[AgentTool(agent=story_book_sequential_agent)],
    before_agent_callback=make_before_callback("📖 동화책 제작을 시작합니다..."),
    after_agent_callback=make_after_callback("✅ 동화책 제작이 완료되었습니다!"),
)

root_agent = story_book_maker_agent
