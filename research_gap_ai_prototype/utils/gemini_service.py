
import os
import time

from google import genai
from google.genai import types
from google.genai.errors import ServerError, ClientError


def get_client():
    api_key = os.getenv("GEMINI_API_KEY")

    if not api_key:
        raise ValueError("Gemini API key is missing in .env")

    return genai.Client(api_key=api_key)


def run_prompt(prompt, model_name=None, max_retries=5):

    model_name = model_name or os.getenv(
        "GEMINI_MODEL",
        "gemini-3.5-flash-lite"
    )

    client = get_client()

    try:
        for attempt in range(max_retries):

            try:
                print(
                    f"Gemini request: {model_name} "
                    f"(Attempt {attempt + 1}/{max_retries})"
                )

                response = client.models.generate_content(
                    model=model_name,
                    contents=prompt,
                    config=types.GenerateContentConfig(
                        temperature=0.2,
                        max_output_tokens=2500,
                    ),
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response."
                    )

                return response.text

            except (ServerError, ClientError) as error:

                status_code = getattr(error, "code", None)

                # Retry temporary server errors and rate limits.
                if status_code not in (429, 500, 502, 503, 504):
                    raise RuntimeError(
                        f"Gemini API error ({status_code}): {error}"
                    ) from error

                if attempt == max_retries - 1:
                    raise RuntimeError(
                        f"Gemini is still unavailable after "
                        f"{max_retries} attempts. Last error: {error}"
                    ) from error

                wait_time = 2 ** (attempt + 1)

                print(
                    f"Gemini temporarily unavailable. "
                    f"Retrying in {wait_time} seconds..."
                )

                time.sleep(wait_time)

    finally:
        client.close()


def run_four_stage_pipeline(topic, papers, progress_callback=None):

    from utils.prompts import build_prompts

    prompts = build_prompts(topic, papers)
    results = {}

    stage_names = [
        "Individual Paper Analysis",
        "Common Theme Identification",
        "Research Gap Identification",
        "Independent Evidence Audit",
    ]

    for index, prompt in enumerate(prompts):

        if index >= len(stage_names):
            raise ValueError("Unexpected number of pipeline stages.")

        if index > 0:
            prompt = prompt.replace(
                "{stage1}", results["stage1"]
            )

            prompt = prompt.replace(
                "{stage2}", results.get("stage2", "")
            )

            prompt = prompt.replace(
                "{stage3}", results.get("stage3", "")
            )

        if progress_callback:
            progress_callback(index, stage_names[index])

        print(
            f"\nStarting Stage {index + 1}: "
            f"{stage_names[index]}"
        )

        results[f"stage{index + 1}"] = run_prompt(prompt)

        print(f"Completed Stage {index + 1}")

        # Small delay between consecutive stages
        if index < len(prompts) - 1:
            time.sleep(3)

    return results
