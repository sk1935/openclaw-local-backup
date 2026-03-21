#!/usr/bin/env python3
from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path


API_URL = "https://api.minimax.io/v1/t2a_v2"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Generate speech with MiniMax international TTS.")
    parser.add_argument("--text", help="Text to synthesize.")
    parser.add_argument("--text-file", help="Read text from file.")
    parser.add_argument(
        "--output",
        default=str(Path.home() / "Downloads" / "minimax-tts-output.mp3"),
        help="Output mp3 path. Default: ~/Downloads/minimax-tts-output.mp3",
    )
    parser.add_argument("--model", default="speech-2.6-turbo", help="MiniMax TTS model.")
    parser.add_argument("--voice", default="XiaoxinLike_20260321", help="MiniMax voice_id.")
    parser.add_argument("--language-boost", default="Chinese", help="MiniMax language_boost field.")
    parser.add_argument("--format", default="mp3", choices=["mp3", "wav", "flac", "pcm"], help="Audio format.")
    parser.add_argument("--sample-rate", type=int, default=32000, help="Audio sample rate.")
    parser.add_argument("--bitrate", type=int, default=128000, help="Audio bitrate.")
    parser.add_argument("--speed", type=float, default=1.0, help="Voice speed.")
    parser.add_argument("--vol", type=float, default=1.0, help="Voice volume.")
    parser.add_argument("--pitch", type=int, default=0, help="Voice pitch.")
    parser.add_argument("--print-url", action="store_true", help="Print the returned audio URL.")
    return parser


def resolve_text(args: argparse.Namespace) -> str:
    if args.text and args.text_file:
        raise SystemExit("Use either --text or --text-file, not both.")
    if args.text_file:
        return Path(args.text_file).expanduser().read_text(encoding="utf-8")
    if args.text:
        return args.text
    raise SystemExit("Provide --text or --text-file.")


def post_tts(api_key: str, payload: dict) -> dict:
    body = json.dumps(payload).encode("utf-8")
    req = urllib.request.Request(
        API_URL,
        data=body,
        headers={
            "Authorization": f"Bearer {api_key}",
            "Content-Type": "application/json",
        },
        method="POST",
    )
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as exc:
        detail = exc.read().decode("utf-8", errors="replace")
        raise SystemExit(f"MiniMax TTS HTTP {exc.code}: {detail}") from exc
    except urllib.error.URLError as exc:
        raise SystemExit(f"MiniMax TTS request failed: {exc}") from exc


def download_file(url: str, output_path: Path) -> None:
    output_path.parent.mkdir(parents=True, exist_ok=True)
    try:
        with urllib.request.urlopen(url, timeout=60) as resp:
            output_path.write_bytes(resp.read())
    except urllib.error.URLError as exc:
        raise SystemExit(f"Failed to download audio: {exc}") from exc


def main() -> int:
    parser = build_parser()
    args = parser.parse_args()
    api_key = os.environ.get("MINIMAX_API_KEY", "").strip()
    if not api_key:
        parser.error("MINIMAX_API_KEY is not set.")

    text = resolve_text(args).strip()
    if not text:
        parser.error("Input text is empty.")

    payload = {
        "model": args.model,
        "text": text,
        "stream": False,
        "language_boost": args.language_boost,
        "output_format": "url",
        "voice_setting": {
            "voice_id": args.voice,
            "speed": args.speed,
            "vol": args.vol,
            "pitch": args.pitch,
        },
        "audio_setting": {
            "sample_rate": args.sample_rate,
            "bitrate": args.bitrate,
            "format": args.format,
            "channel": 1,
        },
    }

    data = post_tts(api_key, payload)
    base_resp = data.get("base_resp") or {}
    if base_resp.get("status_code") != 0:
        raise SystemExit(f"MiniMax TTS error: {json.dumps(base_resp, ensure_ascii=False)}")

    audio_url = (data.get("data") or {}).get("audio")
    if not audio_url:
        raise SystemExit("MiniMax TTS did not return an audio URL.")

    output_path = Path(args.output).expanduser()
    download_file(audio_url, output_path)

    summary = {
        "output": str(output_path),
        "model": args.model,
        "voice": args.voice,
        "audio_format": (data.get("extra_info") or {}).get("audio_format"),
        "audio_length": (data.get("extra_info") or {}).get("audio_length"),
        "usage_characters": (data.get("extra_info") or {}).get("usage_characters"),
        "trace_id": data.get("trace_id"),
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    if args.print_url:
        print(audio_url)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
