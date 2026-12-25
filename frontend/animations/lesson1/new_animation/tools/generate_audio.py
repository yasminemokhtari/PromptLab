#!/usr/bin/env python3
"""Generate PromptLab's scene narration WAV files with a local Piper voice.

Usage:
  python3 tools/generate_audio.py --model /absolute/path/to/english-us-female.onnx

Piper and a compatible voice model must already be installed/downloaded.
The model's matching .onnx.json configuration file should sit beside it.
"""

from __future__ import annotations

import argparse
import json
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_FILE = ROOT / "narration" / "scripts.json"
AUDIO_DIR = ROOT / "audio"


def main() -> int:
    parser = argparse.ArgumentParser(description="Generate PromptLab narration with Piper TTS.")
    parser.add_argument("--model", required=True, help="Path to a Piper .onnx voice model")
    parser.add_argument("--config", help="Optional path to the matching .onnx.json config")
    parser.add_argument("--python", default=sys.executable, help="Python executable containing Piper")
    args = parser.parse_args()

    model = Path(args.model).expanduser().resolve()
    config = Path(args.config).expanduser().resolve() if args.config else Path(str(model) + ".json")
    if not model.is_file():
        parser.error(f"Voice model not found: {model}")
    if not config.is_file():
        parser.error(
            f"Piper config not found: {config}\n"
            "Download the matching .onnx.json file and keep it beside the model, "
            "or pass --config explicitly."
        )

    try:
        scripts = json.loads(SCRIPTS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        print(f"Could not read narration scripts: {exc}", file=sys.stderr)
        return 1

    # Keep the browser captions and Piper input scripts in sync.
    browser_data = "/* Generated from narration/scripts.json. */\nwindow.PROMPTLAB_NARRATION = " + json.dumps(scripts, ensure_ascii=False, indent=2) + ";\n"
    (ROOT / "js" / "narration-data.js").write_text(browser_data, encoding="utf-8")

    entries = [(f"scene-{i:02d}", text) for i, text in enumerate(scripts["scenes"], start=1)]
    entries.append(("scene-07-workshop", scripts["workshop"]))
    AUDIO_DIR.mkdir(parents=True, exist_ok=True)

    for name, narration in entries:
        output = AUDIO_DIR / f"{name}.wav"
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", suffix=".txt", delete=False) as temp:
            temp.write(narration)
            input_path = Path(temp.name)
        command = [args.python, "-m", "piper", "-m", str(model), "-c", str(config), "-i", str(input_path), "-f", str(output)]
        print(f"Generating {output.name} ...")
        try:
            subprocess.run(command, check=True, cwd=ROOT)
        except subprocess.CalledProcessError as exc:
            print(f"Piper failed while generating {output.name} (exit {exc.returncode}).", file=sys.stderr)
            return exc.returncode or 1
        finally:
            input_path.unlink(missing_ok=True)
        if not output.is_file() or output.stat().st_size == 0:
            print(f"Piper did not create a valid file: {output}", file=sys.stderr)
            return 1

    print(f"\nDone. Generated {len(entries)} WAV files in: {AUDIO_DIR}")
    print("Open PromptLab through your local web server and press Play to test Ava.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
