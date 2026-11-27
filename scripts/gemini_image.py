# /// script
# requires-python = ">=3.10"
# dependencies = ["google-genai>=3.6"]
# ///
import argparse
import mimetypes
import os
import pathlib
import sys
import time

from google import genai
from google.genai import errors
from google.genai import types

API_KEY_VARIABLE = "GEMINI_API_KEY"
RETRYABLE_STATUS_CODES = {429, 500, 503}
MAX_ATTEMPTS = 6
FIRST_RETRY_DELAY_SECONDS = 5
IMAGE_SIZES = ["1K", "2K", "4K"]
FALLBACK_EXTENSION = ".png"


def parse_args():
    parser = argparse.ArgumentParser(description="Generate or edit an image with a Gemini image model.")
    parser.add_argument("--model", required=True)
    parser.add_argument("--aspect", required=True)
    parser.add_argument("--size", required=True, choices=IMAGE_SIZES)
    parser.add_argument("--out", required=True, type=pathlib.Path)
    prompt = parser.add_mutually_exclusive_group(required=True)
    prompt.add_argument("--prompt")
    prompt.add_argument("--prompt-file", type=pathlib.Path)
    parser.add_argument("--ref", action="append", type=pathlib.Path, default=[])
    return parser.parse_args()


def read_api_key():
    key = os.environ.get(API_KEY_VARIABLE)
    if not key:
        sys.exit(f"Environment variable {API_KEY_VARIABLE} is not set.")
    return key


def require_file(path, role):
    if not path.is_file():
        sys.exit(f"{role} {path} does not exist.")


def read_prompt(args):
    if args.prompt is not None:
        prompt = args.prompt
    else:
        require_file(args.prompt_file, "Prompt file")
        prompt = args.prompt_file.read_text(encoding="utf-8")
    if not prompt.strip():
        sys.exit("Prompt is empty.")
    return prompt


def reference_part(path):
    require_file(path, "Reference image")
    mime_type, _ = mimetypes.guess_type(path.name)
    if mime_type is None or not mime_type.startswith("image/"):
        sys.exit(f"Reference {path} is not a recognised image file.")
    return types.Part.from_bytes(data=path.read_bytes(), mime_type=mime_type)


def output_path(base, index, mime_type):
    extension = mimetypes.guess_extension(mime_type) or FALLBACK_EXTENSION
    if index == 0:
        return base.with_suffix(extension)
    return base.with_name(f"{base.stem}_{index}{extension}")


def generate_with_retry(client, model, contents, config):
    delay = FIRST_RETRY_DELAY_SECONDS
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            return client.models.generate_content(model=model, contents=contents, config=config)
        except errors.APIError as error:
            if error.code not in RETRYABLE_STATUS_CODES or attempt == MAX_ATTEMPTS:
                sys.exit(f"Gemini API error {error.code}: {error.message}")
            print(f"Gemini API error {error.code}, retrying in {delay} s ({attempt}/{MAX_ATTEMPTS})")
            time.sleep(delay)
            delay *= 2


def response_parts(response):
    for candidate in response.candidates or []:
        if candidate.content is not None:
            yield from candidate.content.parts or []


def save_images(response, out):
    out.parent.mkdir(parents=True, exist_ok=True)
    saved = 0
    for part in response_parts(response):
        if part.inline_data is not None and part.inline_data.data:
            path = output_path(out, saved, part.inline_data.mime_type)
            path.write_bytes(part.inline_data.data)
            print(f"saved {path}")
            saved += 1
        elif part.text:
            print(f"text: {part.text}")
    return saved


def main():
    args = parse_args()
    contents = [reference_part(path) for path in args.ref] + [read_prompt(args)]
    client = genai.Client(api_key=read_api_key())
    config = types.GenerateContentConfig(
        response_modalities=["IMAGE", "TEXT"],
        image_config=types.ImageConfig(aspect_ratio=args.aspect, image_size=args.size),
    )
    response = generate_with_retry(client, args.model, contents, config)
    if save_images(response, args.out) == 0:
        reason = response.candidates[0].finish_reason if response.candidates else response.prompt_feedback
        sys.exit(f"No image returned ({reason}).")


if __name__ == "__main__":
    main()
