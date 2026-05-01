"""
StoryBookSequentialAgent — 동화책 제작 순차 파이프라인 에이전트.

StoryWriterAgent → IllustratorParallelAgent 순서를 보장하는 SequentialAgent입니다.
앞 단계가 완료되어야 다음 단계가 실행되므로,
이야기가 완성된 후에만 이미지 생성이 시작됩니다.

Note:
    SequentialAgent는 Workflow Agent로 LLM을 사용하지 않습니다.
    콜백의 반환값은 무시되며, 로깅과 state 기록 용도로만 동작합니다.
"""

from google.adk.agents import SequentialAgent

from ..callbacks import make_after_callback, make_before_callback
from .illustrator.agent import illustrator_parallel_agent
from .story_writer.agent import story_writer_agent

story_book_sequential_agent = SequentialAgent(
    name="StoryBookSequentialAgent",
    description="스토리 작성 → 이미지 병렬 생성 순서를 보장하는 파이프라인입니다.",
    sub_agents=[story_writer_agent, illustrator_parallel_agent],
    before_agent_callback=make_before_callback(
        "⚙️ 파이프라인을 시작합니다...(Sequential Agent)"
    ),
    after_agent_callback=make_after_callback(
        "⚙️ 파이프라인이 완료되었습니다.(Sequential Agent)"
    ),
)
