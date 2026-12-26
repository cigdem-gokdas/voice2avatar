"""Command line: `voice2avatar read | clone | chat | web | voices | doctor`."""

from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from . import __version__, doctor
from .audio import save_wav
from .engines import EngineError, SpeechEngine
from .recording import prepare
from .voices import CONSENT_TEXT, READY, VoiceError, VoiceStore


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(prog="voice2avatar", description="Multilingual voice AI.")
    p.add_argument("--version", action="version", version=f"voice2avatar {__version__}")
    sub = p.add_subparsers(dest="command", required=True)
    read = sub.add_parser("read", help="read a text aloud into a WAV file")
    read.add_argument("text", nargs="?", help="the text; leave it out to read from --file or from a pipe")
    read.add_argument("-f", "--file", type=Path, help="a UTF-8 text file to read")
    read.add_argument("-v", "--voice", default="female", help="a name from `voice2avatar voices` (default: female)")
    read.add_argument("-o", "--out", type=Path, default=Path("out/speech.wav"), help="default: out/speech.wav")
    read.add_argument("--seed", type=int, help="the same seed gives the same reading")
    clone = sub.add_parser("clone", help="add your own voice, with consent")
    clone.add_argument("name", help="a short name: a-z, 0-9 and '-'")
    clone.add_argument("recording", type=Path, help="15-30 s of clear speech, in any common audio format")
    clone.add_argument("--transcript", help="what is said in the recording (default: recognised automatically)")
    clone.add_argument("--i-consent", action="store_true", help="agree to the consent text without being asked")
    remove = sub.add_parser("forget", help="delete one of your voices from this computer")
    remove.add_argument("name")
    chat = sub.add_parser("chat", help="talk about a topic with a language model that answers in the chosen voice")
    chat.add_argument("topic", nargs="?", default="", help="what to talk about")
    chat.add_argument("-v", "--voice", default="female", help="a name from `voice2avatar voices` (default: female)")
    chat.add_argument("--silent", action="store_true", help="written answers only, no speech model needed")
    web = sub.add_parser("web", help="open the web page: read, clone and chat with the microphone")
    web.add_argument("--port", type=int, default=7861)
    web.add_argument("--listen", default="127.0.0.1", metavar="ADDRESS",
                     help="0.0.0.0 inside a container; the page has no password, so keep it on this computer otherwise")
    web.add_argument("--avatar", type=Path, help="an avatar.glb from photo2avatar that speaks the words")
    web.add_argument("--allow-host", action="append", default=[], metavar="NAME",
                     help="also answer under this host name, for a proxy such as Colab's")
    sub.add_parser("voices", help="list the voices on this computer")
    sub.add_parser("doctor", help="check that this machine can run the models")
    return p


def load_engine(quick: bool = False) -> SpeechEngine:
    from .engines.voxcpm import CAREFUL, QUICK, VoxCPMEngine

    return VoxCPMEngine(QUICK if quick else CAREFUL)


def read_command(args: argparse.Namespace) -> int:
    if args.text and args.file:
        raise VoiceError("give a text or --file, not both")
    if args.file:
        text = args.file.read_text(encoding="utf-8-sig")
    else:
        text = args.text or ("" if sys.stdin.isatty() else sys.stdin.read())
    if not text.strip():
        raise VoiceError("there is no text to read")
    reference = VoiceStore().reference(args.voice)
    engine = load_engine()
    start = time.monotonic()
    seconds = save_wav(args.out, engine.stream(text, reference, seed=args.seed), engine.sample_rate)
    print(f"{args.out}  ({seconds:.1f} s of speech in {time.monotonic() - start:.1f} s)")
    return 0


def ask_consent() -> bool:
    print(f"\n{CONSENT_TEXT}\n")
    if not sys.stdin.isatty():
        return False
    return input("Type 'yes' or 'evet' to agree: ").strip().lower() in ("yes", "evet")


def clone_command(args: argparse.Namespace) -> int:
    store = VoiceStore()
    store.check_new(args.name)
    with tempfile.TemporaryDirectory() as folder:
        clean = Path(folder) / "clean.wav"
        advice = prepare(args.recording, clean)
        if not (args.i_consent or ask_consent()):
            raise VoiceError("a voice can only be cloned with its owner's consent")
        transcript = args.transcript
        if transcript is None:
            from .listen import transcribe

            transcript, _ = transcribe(clean)
        if not transcript:
            raise VoiceError("no speech was recognised in the recording")
        store.add(args.name, clean, consent=True, transcript=transcript)
    print(f"added {args.name!r}. Heard: {transcript}")
    for line in advice:
        print(f"tip: {line}")
    print(f'try it: voice2avatar read "..." --voice {args.name}')
    return 0


def play(path: Path) -> None:
    """Best effort: without a player the sentence can still be read on the screen."""
    if tool := shutil.which("ffplay"):
        subprocess.run([tool, "-nodisp", "-autoexit", "-v", "quiet", str(path)], stdin=subprocess.DEVNULL)


def chat_command(args: argparse.Namespace) -> int:
    from .chat import Chat

    voice = None if args.silent else VoiceStore().reference(args.voice)
    engine = None if args.silent else load_engine(quick=True)
    talk = Chat(topic=args.topic)
    print("Write something; an empty line ends the conversation.")
    with tempfile.TemporaryDirectory() as folder:
        sound = Path(folder) / "sentence.wav"
        while said := (input("> ") if sys.stdin.isatty() else sys.stdin.readline()).strip():
            for sentence in talk.reply(said):
                print(sentence, flush=True)
                if engine:
                    save_wav(sound, engine.stream(sentence, voice), engine.sample_rate)
                    play(sound)
    return 0


def web_command(args: argparse.Namespace) -> int:
    from .server import App, serve

    serve(App(lambda: load_engine(quick=True)), args.port, args.avatar, tuple(args.allow_host), args.listen)
    return 0


COMMANDS = {"read": read_command, "clone": clone_command, "chat": chat_command, "web": web_command}


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    if args.command == "doctor":
        return doctor.report(doctor.run_checks())
    if args.command == "voices":
        print("\n".join([f"{name}  (ready-made)" for name in READY] + VoiceStore().names()))
        return 0
    if args.command == "forget":
        try:
            VoiceStore().remove(args.name)
        except VoiceError as error:
            print(f"voice2avatar: {error}", file=sys.stderr)
            return 1
        print(f"deleted {args.name!r}")
        return 0
    try:
        return COMMANDS[args.command](args)
    except (EOFError, KeyboardInterrupt):
        print()
        return 0
    except (EngineError, OSError, ValueError) as error:
        print(f"voice2avatar: {error}", file=sys.stderr)
        return 1
