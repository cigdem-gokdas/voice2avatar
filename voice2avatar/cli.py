"""Command line: `voice2avatar read | clone | chat | web | voices | doctor`."""

from __future__ import annotations

import argparse
import sys

from . import __version__, doctor
from .voices import VoiceStore

PLANNED = {
    "read": "read a text aloud with a ready-made voice",
    "clone": "add your own voice, with consent",
    "chat": "talk about a topic with the chosen voice",
    "web": "open the web page",
}


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="voice2avatar", description="Turkish-first voice AI.")
    p.add_argument("--version", action="version", version=f"voice2avatar {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    for name, text in PLANNED.items():
        sub.add_parser(name, help=f"{text} (not ready yet)")
    sub.add_parser("voices", help="list the voices on this computer")
    sub.add_parser("doctor", help="check that this machine can run the models")
    return p


def main(argv: list[str] | None = None) -> int:
    command = build_parser().parse_args(argv).command
    if command == "doctor":
        return doctor.report(doctor.run_checks())
    if command == "voices":
        print("\n".join(VoiceStore().names()) or "no voices yet")
        return 0
    print(f"voice2avatar {command}: not implemented yet in {__version__}. "
          "Run `voice2avatar doctor` to check your machine meanwhile.", file=sys.stderr)
    return 2
