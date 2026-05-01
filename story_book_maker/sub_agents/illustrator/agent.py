"""
IllustratorAgent — 동화책 병렬 일러스트레이션 에이전트.

PageIllustratorAgent를 페이지 수만큼 팩토리 함수로 생성하고
ParallelAgent로 묶어 모든 페이지 이미지를 동시에 생성합니다.

구조:
    IllustratorParallelAgent (ParallelAgent)
    ├── PageIllustratorAgent_1
    ├── PageIllustratorAgent_2
    ├── ...
    └── PageIllustratorAgent_N  (N = STORY_PAGE_COUNT)

Note:
    ParallelAgent는 Workflow Agent로 LLM을 사용하지 않습니다.
    콜백의 반환값은 무시되며, 로깅과 state 기록 용도로만 동작합니다.
"""

from google.adk.agents import Agent, ParallelAgent

from ...callbacks import make_after_callback, make_before_callback
from ...constants import MODEL, STORY_PAGE_COUNT
from .prompt import PAGE_ILLUSTRATOR_DESCRIPTION, PAGE_ILLUSTRATOR_INSTRUCTION
from .tools import generate_single_image

# ---------------------------------------------------------------------------
# 팩토리 함수
# ---------------------------------------------------------------------------


def make_page_illustrator(page_id: int) -> Agent:
    """담당 페이지가 고정된 PageIllustratorAgent를 생성합니다.

    Args:
        page_id: 담당 페이지 번호 (1-based).

    Returns:
        Agent: page_id가 instruction에 주입된 PageIllustratorAgent.
    """
    return Agent(
        name=f"PageIllustratorAgent_{page_id}",
        model=MODEL,
        description=PAGE_ILLUSTRATOR_DESCRIPTION.format(page_id=page_id),
        instruction=PAGE_ILLUSTRATOR_INSTRUCTION.format(page_id=page_id),
        tools=[generate_single_image],
        before_agent_callback=make_before_callback(
            f"🎨 이미지 {page_id}/{STORY_PAGE_COUNT} 생성 중..."
        ),
        after_agent_callback=make_after_callback(
            f"✅ 이미지 {page_id}/{STORY_PAGE_COUNT} 생성 완료!"
        ),
    )


# ---------------------------------------------------------------------------
# ParallelAgent
# ---------------------------------------------------------------------------

illustrator_parallel_agent = ParallelAgent(
    name="IllustratorParallelAgent",
    description="5개의 페이지 이미지를 동시에 생성하는 병렬 일러스트레이터입니다.",
    sub_agents=[make_page_illustrator(i) for i in range(1, STORY_PAGE_COUNT + 1)],
    before_agent_callback=make_before_callback(
        "🎨 일러스트 생성 시작...(Parallel Agent)"
    ),
    after_agent_callback=make_after_callback(
        "✅ 모든 일러스트 생성 완료!(Parallel Agent)"
    ),
)
