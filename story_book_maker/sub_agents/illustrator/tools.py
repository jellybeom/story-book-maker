import base64
from openai import OpenAI
from google.adk.tools.tool_context import ToolContext
from google.genai import types
from typing import TypedDict

client = OpenAI()


class GeneratedImageInfo(TypedDict):
    scene_id: int  # 페이지 번호
    prompt: str  # 사용된 visual_description
    filename: str  # 저장된 Artifact 파일명


class GenerateImagesResult(TypedDict):
    total_images: int  # 처리된 총 이미지 수
    generated_images: list[GeneratedImageInfo]  # 페이지별 결과 목록
    status: str  # 항상 "complete"


async def generate_images(tool_context: ToolContext) -> GenerateImagesResult:
    """story_writer_output의 각 페이지 시각 설명을 이미지로 생성하고 Artifact로 저장합니다.

    ADK 세션 state에서 ``story_writer_output``을 읽어 페이지별로
    OpenAI 이미지 생성 API를 호출합니다. 이미 생성된 페이지는 건너뛰어
    불필요한 API 호출을 방지합니다.

    Args:
        tool_context: ADK가 주입하는 실행 컨텍스트.
                      state 읽기 및 Artifact 저장에 사용됩니다.

    Returns:
        GenerateImagesResult: 생성 결과 딕셔너리.
            total_images: 처리된 총 이미지 수.
            generated_images: 페이지별 결과 목록 (scene_id, prompt, filename).
            status: 항상 "complete".
    """
    story_writer_output = tool_context.state.get("story_writer_output")
    existing_artifacts = await tool_context.list_artifacts()
    generated_images: list[GeneratedImageInfo] = []

    for page in story_writer_output["pages"]:
        id = page.get("id")
        visual_description = page.get("visual_description")
        filename = f"page_{id}_image.jpeg"

        if filename in existing_artifacts:
            generated_images.append(
                GeneratedImageInfo(
                    scene_id=id,
                    prompt=visual_description,
                    filename=filename,
                )
            )
            continue

        image = client.images.generate(
            model="gpt-image-1-mini",
            prompt=visual_description,
            n=1,
            quality="low",
            moderation="low",
            output_format="jpeg",
            background="opaque",
            size="1024x1024",
        )
        image_bytes = base64.b64decode(image.data[0].b64_json)

        artifact = types.Part(
            inline_data=types.Blob(mime_type="image/jpeg", data=image_bytes)
        )
        await tool_context.save_artifact(filename=filename, artifact=artifact)

        generated_images.append(
            GeneratedImageInfo(
                scene_id=id,
                prompt=visual_description,
                filename=filename,
            )
        )

    return GenerateImagesResult(
        total_images=len(generated_images),
        generated_images=generated_images,
        status="complete",
    )
