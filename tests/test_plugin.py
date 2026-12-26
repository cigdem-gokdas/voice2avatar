"""The Claude plugin: its files name each other rightly, and its commands exist."""

import json
import re
from pathlib import Path

from voice2avatar.cli import build_parser

ROOT = Path(__file__).resolve().parents[1]


def test_files_fit_together():
    market = json.loads((ROOT / ".claude-plugin" / "marketplace.json").read_text())
    plugin = ROOT / market["plugins"][0]["source"]
    assert json.loads((plugin / ".claude-plugin" / "plugin.json").read_text())["name"] == market["plugins"][0]["name"]
    server = json.loads((plugin / ".mcp.json").read_text())["mcpServers"]["voice2avatar"]
    assert (plugin / server["args"][-1].replace("${CLAUDE_PLUGIN_ROOT}/", "")).is_file()


def test_the_server_uses_real_commands():
    text = (ROOT / "plugin" / "mcp" / "server.py").read_text()
    parse = build_parser().parse_args
    parse(["read", "--voice", "female", "--out", "a.wav", "--seed", "1"])
    parse(["clone", "me", "a.wav", "--i-consent", "--transcript", "hello"])
    assert set(re.findall(r'run\(\["(\w+)"', text)) == {"doctor", "voices"}
    assert "if not owner_agreed" in text
