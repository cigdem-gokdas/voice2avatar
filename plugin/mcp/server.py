# /// script
# requires-python = ">=3.10"
# dependencies = ["mcp>=2.3,<3"]
# ///
"""voice2avatar MCP server: check_setup, list_voices, read_aloud and clone_voice, run in a full voice2avatar install.

The install is VOICE2AVATAR_PROJECT (a clone where `uv sync --extra local --extra listen` has run), or `voice2avatar`
on PATH.
"""

from __future__ import annotations

import os
import shutil
import signal
import subprocess
from pathlib import Path

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError  # the only kind whose words reach Claude

mcp = MCPServer("voice2avatar", instructions=(
    "Reads text aloud into a WAV file, with a ready voice or one the user cloned. A voice may only be cloned when its "
    "owner agrees; ask the user, never assume it."))


def command() -> list[str]:
    if project := os.environ.get("VOICE2AVATAR_PROJECT"):
        return ["uv", "run", "--project", str(Path(project).expanduser()), "--extra", "local", "--extra", "listen",
                "voice2avatar"]
    if exe := shutil.which("voice2avatar"):
        return [exe]
    raise ToolError("voice2avatar is not installed: clone https://github.com/cigdem-gokdas/voice2avatar, run "
                    "`uv sync --extra local --extra listen` in it and set VOICE2AVATAR_PROJECT to that folder")


def run(args: list[str], timeout: int, text: str | None = None) -> str:
    env = {k: v for k, v in os.environ.items() if k != "VIRTUAL_ENV"}      # this server's own environment stays here
    p = subprocess.Popen([*command(), *args], stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         text=True, encoding="utf-8", env=env, start_new_session=True)
    try:
        out, err = p.communicate(text or "", timeout=timeout)
    except BaseException:
        if os.name == "posix":
            os.killpg(p.pid, signal.SIGTERM)       # uv's child too: it holds the graphics card
        else:
            p.kill()
        raise
    if p.returncode:
        raise ToolError("\n".join((err or out).strip().splitlines()[-8:]))
    return out.strip()


@mcp.tool()
def check_setup() -> str:
    """Is voice2avatar installed, and are the GPU, the disk and ffmpeg good enough?"""
    try:
        return run(["doctor"], 600)
    except ToolError as error:                  # a failed check is an answer too
        return str(error)


@mcp.tool()
def list_voices() -> str:
    """The voices on this computer: the ready ones and those the user cloned."""
    return run(["voices"], 600)


@mcp.tool()
def read_aloud(text: str, out_path: str, voice: str = "female", seed: int | None = None) -> str:
    """Read a text aloud into a WAV file. About as long as the speech itself on an 8 GB NVIDIA GPU; the first time also
    a 5 GB download.

    text: what to say, in any language the model speaks (Turkish and English among them).
    out_path: the WAV file to write.
    voice: a name from list_voices.
    seed: the same number gives the same reading.
    """
    out = Path(out_path).expanduser().resolve().with_suffix(".wav")
    args = ["read", "--voice", voice, "--out", str(out)]
    if seed is not None:
        args += ["--seed", str(seed)]
    return run(args, 3600, text)


@mcp.tool()
def clone_voice(name: str, recording: str, owner_agreed: bool, transcript: str | None = None) -> str:
    """Add a voice from 15-30 s of clear speech. Everything stays on this computer.

    name: a short name: a-z, 0-9 and '-'.
    recording: path of the audio file.
    owner_agreed: true only when the user has said in this conversation that it is their own voice, or that its owner
        allowed it. A recording of a public figure or of somebody who was not asked is not for cloning.
    transcript: what is said in the recording (recognised automatically when left out).
    """
    if not owner_agreed:
        raise ToolError("ask the user first: is this your own voice, or has its owner allowed it?")
    source = Path(recording).expanduser().resolve()
    if not source.is_file():
        raise ToolError(f"no such recording: {source}")
    args = ["clone", name, str(source), "--i-consent"]
    if transcript:
        args += ["--transcript", transcript]
    return run(args, 3600)


if __name__ == "__main__":
    mcp.run()
