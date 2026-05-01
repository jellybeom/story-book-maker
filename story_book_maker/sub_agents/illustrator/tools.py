"""
IllustratorAgent가 사용하는 도구 모음.

ParallelAgent 구조에 맞춰 페이지 1개만 처리하는 generate_single_image를 제공합니다.
이미지 생성 후 PIL로 텍스트를 오버레이하여 최종 이미지를 Artifact로 저장합니다.
"""

import base64
import io
import textwrap
from typing import TypedDict
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from openai import OpenAI
from PIL import Image, ImageDraw, ImageFont

client = OpenAI()

# ---------------------------------------------------------------------------
# 텍스트 오버레이 설정
# ---------------------------------------------------------------------------

IMAGE_SIZE = 1024  # 이미지 가로/세로 크기 (px)
FONT_SIZE = 36  # 기본 폰트 크기
PADDING = 40  # 텍스트 영역 여백 (px)
LINE_SPACING = 8  # 줄 간격 (px)
TEXT_COLOR = (255, 255, 255)  # 흰색
SHADOW_COLOR = (0, 0, 0, 180)  # 반투명 검정 (그림자)
SHADOW_OFFSET = 2  # 그림자 오프셋 (px)

# text_location → (앵커 x 비율, 앵커 y 비율, PIL anchor)
# PIL anchor: "mm"=중앙, "mt"=상단중앙, "mb"=하단중앙, "lt"=좌상단, "rt"=우상단 등
LOCATION_MAP = {
    "상단 중앙": (0.5, 0.08, "mt"),
    "상단 좌측": (0.05, 0.08, "lt"),
    "상단 우측": (0.95, 0.08, "rt"),
    "하단 중앙": (0.5, 0.92, "mb"),
    "하단 좌측": (0.05, 0.92, "lb"),
    "하단 우측": (0.95, 0.92, "rb"),
    "중앙": (0.5, 0.5, "mm"),
}


def _get_font(size: int) -> ImageFont.FreeTypeFont | ImageFont.ImageFont:
    """한글 지원 폰트를 로드합니다. 없으면 기본 폰트를 사용합니다."""
    font_candidates = [
        # Windows
        "C:/Windows/Fonts/malgun.ttf",  # 맑은 고딕
        "C:/Windows/Fonts/NanumGothic.ttf",
        # macOS
        "/Library/Fonts/AppleGothic.ttf",
        "/System/Library/Fonts/AppleSDGothicNeo.ttc",
        # Linux
        "/usr/share/fonts/truetype/nanum/NanumGothic.ttf",
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",
        "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf",
    ]
    for path in font_candidates:
        try:
            return ImageFont.truetype(path, size)
        except (IOError, OSError):
            continue
    return ImageFont.load_default()


def _overlay_text(
    image_bytes: bytes,
    text: str,
    text_location: str,
) -> bytes:
    """
    이미지 위에 텍스트를 오버레이하고 JPEG 바이트를 반환합니다.

    긴 텍스트는 자동 줄바꿈하며, 텍스트가 이미지 밖으로 잘리지 않도록
    PADDING 내에서 렌더링합니다. 가독성을 위해 텍스트 뒤에 반투명 그림자를 추가합니다.

    Args:
        image_bytes: 원본 이미지 JPEG 바이트.
        text: 오버레이할 동화 텍스트.
        text_location: 위치 키 (LOCATION_MAP의 키 중 하나).

    Returns:
        bytes: 텍스트가 합성된 JPEG 바이트.
    """
    img = Image.open(io.BytesIO(image_bytes)).convert("RGBA")
    w, h = img.size

    font = _get_font(FONT_SIZE)

    # 텍스트 줄바꿈: 최대 너비 기준으로 wrapping
    max_chars_per_line = max(10, (w - PADDING * 2) // (FONT_SIZE // 2))
    wrapped_lines = textwrap.wrap(text, width=max_chars_per_line)

    # 위치 계산
    x_ratio, y_ratio, anchor = LOCATION_MAP.get(text_location, (0.5, 0.92, "mb"))
    x = int(w * x_ratio)
    y = int(h * y_ratio)

    # 텍스트 레이어 (RGBA)
    txt_layer = Image.new("RGBA", img.size, (0, 0, 0, 0))
    draw = ImageDraw.Draw(txt_layer)

    line_height = FONT_SIZE + LINE_SPACING
    total_text_height = line_height * len(wrapped_lines)

    # 앵커에 따라 y 시작점 조정
    if "t" in anchor:
        y_start = y
    elif "b" in anchor:
        y_start = y - total_text_height
    else:
        y_start = y - total_text_height // 2

    for i, line in enumerate(wrapped_lines):
        line_y = y_start + i * line_height

        # 텍스트가 이미지 경계를 벗어나지 않도록 클램핑
        line_y = max(PADDING, min(line_y, h - PADDING - FONT_SIZE))

        # 그림자 (가독성 향상)
        draw.text(
            (x + SHADOW_OFFSET, line_y + SHADOW_OFFSET),
            line,
            font=font,
            fill=SHADOW_COLOR,
            anchor=anchor[0] + "t",  # 수평 앵커만 사용
        )
        # 본문
        draw.text(
            (x, line_y),
            line,
            font=font,
            fill=TEXT_COLOR,
            anchor=anchor[0] + "t",
        )

    # 합성
    combined = Image.alpha_composite(img, txt_layer).convert("RGB")
    buf = io.BytesIO()
    combined.save(buf, format="JPEG", quality=90)
    return buf.getvalue()


# ---------------------------------------------------------------------------
# TypedDict
# ---------------------------------------------------------------------------


class GeneratedImageInfo(TypedDict):
    scene_id: int  # 페이지 번호
    prompt: str  # 사용된 visual_description
    filename: str  # 저장된 Artifact 파일명


# ---------------------------------------------------------------------------
# 메인 툴 함수
# ---------------------------------------------------------------------------


async def generate_single_image(
    page_id: int,
    tool_context: ToolContext,
) -> GeneratedImageInfo:
    """
    단일 페이지의 시각 설명을 이미지로 생성하고 텍스트를 합성하여 Artifact로 저장합니다.

    ADK 세션 state의 ``story_writer_output``에서 page_id에 해당하는 페이지를 찾아
    OpenAI 이미지 생성 API를 호출한 뒤, PIL로 동화 텍스트를 오버레이합니다.
    이미 생성된 페이지는 API 호출 없이 기존 Artifact 정보를 반환합니다.

    Args:
        page_id: 생성할 페이지 번호 (1-based).
                 PageIllustratorAgent의 instruction에서 주입됩니다.
        tool_context: ADK가 주입하는 실행 컨텍스트.
                      state 읽기 및 Artifact 저장에 사용됩니다.

    Returns:
        GeneratedImageInfo: 생성 결과 딕셔너리.
            scene_id: 처리한 페이지 번호.
            prompt: 이미지 생성에 사용된 visual_description.
            filename: Artifact로 저장된 파일명 (예: "page_1_image.jpeg").
    """
    story_writer_output = tool_context.state.get("story_writer_output")
    filename = f"page_{page_id}_image.jpeg"

    # 해당 page_id의 페이지 데이터 추출
    page = next(
        (p for p in story_writer_output["pages"] if p.get("id") == page_id),
        None,
    )
    visual_description = page.get("visual_description")
    text = page.get("text", "")
    text_location = page.get("text_location", "하단 중앙")

    # 이미 생성된 Artifact가 있으면 재사용
    existing_artifacts = await tool_context.list_artifacts()
    if filename in existing_artifacts:
        return GeneratedImageInfo(
            scene_id=page_id,
            prompt=visual_description,
            filename=filename,
        )

    # 이미지 생성
    image = client.images.generate(
        model="gpt-image-1",
        prompt=visual_description,
        n=1,
        quality="low",
        moderation="low",
        output_format="jpeg",
        background="opaque",
        size="1024x1024",
    )
    image_bytes = base64.b64decode(image.data[0].b64_json)

    # 텍스트 오버레이
    image_bytes = _overlay_text(image_bytes, text, text_location)

    # Artifact 저장
    artifact = types.Part(
        inline_data=types.Blob(mime_type="image/jpeg", data=image_bytes)
    )
    await tool_context.save_artifact(filename=filename, artifact=artifact)

    return GeneratedImageInfo(
        scene_id=page_id,
        prompt=visual_description,
        filename=filename,
    )
