"""Run either study in its own output directory."""

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("study", choices=["sacks", "alumni"])
    parser.add_argument(
        "--full", action="store_true", help="Include sensitivity and simulation checks"
    )
    args = parser.parse_args()
    src = ROOT / args.study
    dest = ROOT / "out" / args.study
    if args.study == "alumni" and shutil.which("g++") is None:
        parser.error("Install g++ with C++17 support to run the alumni simulator.")
    if args.study == "sacks" and args.full:
        workers = os.getenv("WORKERS", "4")
        if not workers.isdecimal() or int(workers) < 1:
            parser.error("Set WORKERS to a positive integer.")
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        stage = Path(tmp)
        inputs = ROOT / "data" / args.study
        for f in inputs.iterdir():
            if f.is_file():
                shutil.copyfile(f, stage / f.name)
        run_stages(args.study, args.full, src, stage)
        publish(stage, dest, inputs)


def publish(stage, dest, inputs):
    """Promote successful results and remove stale products owned by the runner."""
    manifest = dest / ".products.json"
    old = set(json.loads(manifest.read_text())) if manifest.exists() else set()
    products = {
        f.name
        for f in stage.iterdir()
        if f.is_file() and not (inputs / f.name).exists()
    }
    dest.mkdir(exist_ok=True)
    for name in products:
        (stage / name).replace(dest / name)
    for name in old - products:
        if Path(name).name == name and name not in {".", "..", ""}:
            (dest / name).unlink(missing_ok=True)
    manifest.write_text(json.dumps(sorted(products)))


def run_stages(study, full, src, dest):
    env = dict(os.environ, OPENBLAS_NUM_THREADS="1", PYTHONDONTWRITEBYTECODE="1")

    def execute(*cmd):
        subprocess.run(cmd, cwd=dest, env=env, check=True)

    if study == "alumni":
        execute(
            "g++",
            "-std=c++17",
            "-O3",
            "-shared",
            "-fPIC",
            src / "engine.cpp",
            "-o",
            "plays.so",
        )
        scripts = ["validate", "backtest", "tactics", "seasons", "flip", "report"]
        if full:
            scripts.append("sensitivity")
    else:
        scripts = ["fit", "diagnose", "within"]
        if full:
            scripts.extend(["robustness", "sim", "final_check"])
    for script in scripts:
        print(f"Running {script}", flush=True)
        execute(sys.executable, src / (script + ".py"))


if __name__ == "__main__":
    main()
