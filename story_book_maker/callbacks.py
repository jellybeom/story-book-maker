"""
story_book_maker 공통 콜백 모음.

모든 에이전트의 before/after_agent_callback을 이 파일에서 중앙 관리합니다.
팩토리 함수 방식으로 각 에이전트에 맞는 메시지를 주입합니다.

콜백 시그니처 참고:
    - LlmAgent: before_agent_callback이 LlmResponse를 반환하면 LLM 호출을 스킵할 수 있습니다.
    - SequentialAgent / ParallelAgent (Workflow Agent): LLM이 없으므로 반환값은 무시됩니다.
      로깅과 state 기록 용도로만 사용합니다. 반환 타입을 None으로 명시합니다.
"""

import logging
from typing import Callable
from google.adk.agents.callback_context import CallbackContext

logger = logging.getLogger(__name__)

# ---------------------------------------------------------------------------
# 타입 별칭
# ---------------------------------------------------------------------------

BeforeCallback = Callable[[CallbackContext], None]
AfterCallback = Callable[[CallbackContext], None]

# ---------------------------------------------------------------------------
# 팩토리 함수
# ---------------------------------------------------------------------------


def make_before_callback(message: str) -> BeforeCallback:
    """
    에이전트 시작 시 메시지를 state에 기록하고 로그를 출력하는 콜백을 생성합니다.

    Args:
        message: state["progress"]에 저장할 진행 상황 메시지.

    Returns:
        BeforeCallback: before_agent_callback에 주입할 콜백 함수.
    """

    def callback(callback_context: CallbackContext) -> None:
        callback_context.state["progress"] = message
        logger.info("[START] %s | %s", callback_context.agent_name, message)

    return callback


def make_after_callback(message: str) -> AfterCallback:
    """
    에이전트 종료 시 메시지를 state에 기록하고 로그를 출력하는 콜백을 생성합니다.

    Args:
        message: state["progress"]에 저장할 완료 상황 메시지.

    Returns:
        AfterCallback: after_agent_callback에 주입할 콜백 함수.
    """

    def callback(callback_context: CallbackContext) -> None:
        callback_context.state["progress"] = message
        logger.info("[END]   %s | %s", callback_context.agent_name, message)

    return callback
