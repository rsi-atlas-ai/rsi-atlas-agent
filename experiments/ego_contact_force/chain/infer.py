"""Send one anonymous montage at a time to Astra. No labels or code in the prompt."""

import argparse
import json
import subprocess
import tempfile
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

MODEL = "chatgpt-gpt-6.3-astra"


def infer(image, prompt, output):
    dest = output / image.stem
    dest.mkdir()
    start = time.monotonic()
    with tempfile.TemporaryDirectory() as tmp, (dest / "session.log").open("w") as log:
        clip = Path(tmp) / "clip.jpg"
        clip.write_bytes(image.read_bytes())
        subprocess.run(
            [
                "codex",
                "exec",
                "--ephemeral",
                "--skip-git-repo-check",
                "-C",
                tmp,
                "-s",
                "read-only",
                "-m",
                MODEL,
                "-c",
                'model_reasoning_effort="low"',
                "-o",
                str(dest / "answer.json"),
                "-i",
                str(clip),
                "-",
            ],
            input=prompt,
            text=True,
            stdout=log,
            stderr=subprocess.STDOUT,
            timeout=150,
            check=True,
        )
    lines = (dest / "session.log").read_text().splitlines()
    if (
        f"model: {MODEL}" not in lines
        or "reasoning effort: low" not in lines
        or any(line == "exec" or line.startswith("tool ") for line in lines)
    ):
        raise ValueError(f"Review model settings or tool calls in {dest}")
    reply = json.loads((dest / "answer.json").read_text())
    if (
        set(reply) != {"answer"}
        or type(reply["answer"]) is not int
        or reply["answer"] not in (0, 1)
    ):
        raise ValueError(f"Malformed reply in {dest}")
    return {
        "sample_id": image.stem,
        "prediction": reply["answer"],
        "seconds": round(time.monotonic() - start, 3),
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("task", choices="ABC")
    parser.add_argument("images", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    images = sorted(args.images.glob("*.jpg"))
    if not images:
        parser.error("No JPEG inputs")
    prompt = Path(__file__).with_name(args.task + ".txt").read_text()
    output = args.output.resolve()
    output.mkdir(parents=True)
    (output / "prompt.txt").write_text(prompt)
    with ThreadPoolExecutor(3) as pool:
        records = list(pool.map(lambda path: infer(path, prompt, output), images))
    (output / "answers.json").write_text(json.dumps(records, indent=2))
