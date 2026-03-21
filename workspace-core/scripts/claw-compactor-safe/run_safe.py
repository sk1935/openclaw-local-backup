#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path


SCRIPT_DIR = Path(__file__).resolve().parent
REPO_ROOT = SCRIPT_DIR / "vendor" / "claw-compactor-src"
DEFAULT_WORKSPACE = Path("/Users/ka/.openclaw/workspace")


def ensure_vendor_layout() -> None:
    if not REPO_ROOT.exists():
        raise FileNotFoundError(f"Vendor repo missing: {REPO_ROOT}")
    alias = REPO_ROOT / "claw_compactor"
    target = REPO_ROOT / "scripts" / "lib"
    if alias.exists():
        return
    alias.symlink_to(target, target_is_directory=True)


def stage_workspace(source: Path) -> Path:
    stage = Path(tempfile.mkdtemp(prefix="claw-compactor-safe-"))
    (stage / "memory").mkdir(parents=True, exist_ok=True)

    for path in sorted(source.glob("*.md")):
        if path.name.startswith(".") or path.name.startswith("._"):
            continue
        shutil.copy2(path, stage / path.name)

    memory_dir = source / "memory"
    if memory_dir.is_dir():
        for path in sorted(memory_dir.glob("*.md")):
            if path.name.startswith(".") or path.name.startswith("._"):
                continue
            shutil.copy2(path, stage / "memory" / path.name)

    return stage


def run_benchmark(workspace: Path, json_output: bool, report_path: Path | None) -> int:
    ensure_vendor_layout()
    stage = stage_workspace(workspace)
    env = os.environ.copy()
    env["PYTHONPATH"] = str(REPO_ROOT)
    cmd = [
        sys.executable,
        str(REPO_ROOT / "scripts" / "mem_compress.py"),
        str(stage),
        "benchmark",
        "--json",
    ]

    try:
        result = subprocess.run(cmd, capture_output=True, text=True, env=env, check=True)
    except subprocess.CalledProcessError as exc:
        sys.stderr.write(exc.stderr or exc.stdout or str(exc))
        return exc.returncode or 1
    finally:
        shutil.rmtree(stage, ignore_errors=True)

    payload = json.loads(result.stdout)
    payload["source_workspace"] = str(workspace)
    payload["mode"] = "safe-benchmark"
    payload["notes"] = [
        "Only root *.md and memory/*.md were staged.",
        "No live OpenClaw session or memory files were modified.",
    ]

    if report_path is not None:
        report_path.parent.mkdir(parents=True, exist_ok=True)
        report_path.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    if json_output:
        print(json.dumps(payload, indent=2, ensure_ascii=False))
        return 0

    print("Claw Compactor Safe Benchmark")
    print(f"Workspace: {workspace}")
    print(f"Total: {payload['total_before']} -> {payload['total_after']} tokens")
    print(f"Saved: {payload['total_saved']} tokens ({payload['total_pct']}%)")
    print("")
    for step in payload["steps"]:
        print(
            f"{step['name']}: {step['before']} -> {step['after']} "
            f"(saved {step['saved']}, {step['pct']}%)"
        )
    if report_path is not None:
        print("")
        print(f"Report: {report_path}")
    return 0


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Safe, read-only claw-compactor benchmark for OpenClaw workspace files."
    )
    parser.add_argument(
        "command",
        choices=["benchmark"],
        help="Currently only the read-only benchmark flow is enabled.",
    )
    parser.add_argument(
        "--workspace",
        default=str(DEFAULT_WORKSPACE),
        help=f"Workspace root to stage. Default: {DEFAULT_WORKSPACE}",
    )
    parser.add_argument(
        "--json",
        action="store_true",
        help="Print full JSON payload.",
    )
    parser.add_argument(
        "--write-report",
        default=str(DEFAULT_WORKSPACE / "reports" / "claw-compactor-safe-benchmark.json"),
        help="Optional JSON report path. Pass an empty string to disable.",
    )
    return parser


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    workspace = Path(args.workspace).expanduser().resolve()
    if not workspace.is_dir():
        parser.error(f"workspace not found: {workspace}")
    report_path = Path(args.write_report).expanduser().resolve() if args.write_report else None
    if args.command == "benchmark":
        return run_benchmark(workspace, args.json, report_path)
    parser.error(f"unsupported command: {args.command}")
    return 2


if __name__ == "__main__":
    raise SystemExit(main())
