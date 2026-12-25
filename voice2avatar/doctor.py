"""`voice2avatar doctor`: check that this machine can run the models, and say what to fix."""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
from dataclasses import dataclass
from pathlib import Path

OK, WARN, FAIL = "ok", "warn", "fail"
MIN_PYTHON = (3, 10)
DISK_FAIL_GB, DISK_WARN_GB = 12, 20
# VoxCPM2's model card asks for about 8 GB in bf16. A card sold as 8 GB has no room to spare.
VRAM_FULL_MIB, VRAM_TIGHT_MIB = 10_000, 7_500


@dataclass(frozen=True)
class Check:
    name: str
    status: str
    detail: str
    hint: str = ""


def run(cmd: list[str], timeout: float = 20) -> str | None:
    """stdout of a command, or None if it is missing, fails or hangs."""
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired):
        return None
    return p.stdout if p.returncode == 0 else None


def check_python(version: tuple[int, ...] = sys.version_info[:3]) -> Check:
    detail = ".".join(map(str, version))
    if version[:2] < MIN_PYTHON:
        return Check("Python", FAIL, detail, "Python 3.10 or newer is needed")
    return Check("Python", OK, detail)


def check_gpu(smi: str | None) -> Check:
    """`smi`: lines of `name, memory.total, memory.used` in MiB, as nvidia-smi prints them."""
    gpus = []
    for line in (smi or "").splitlines():
        try:
            name, total, used = (part.strip() for part in line.split(","))
            gpus.append((name, int(total), int(used)))
        except ValueError:
            continue
    if not gpus:
        return Check("GPU", WARN, "no NVIDIA GPU found", "use Colab, or expect slow speech on the CPU")
    name, total, used = max(gpus, key=lambda g: g[1])
    detail = f"{name}, {total / 1024:.0f} GB ({used / 1024:.1f} GB in use)"
    if total >= VRAM_FULL_MIB:
        return Check("GPU", OK, detail)
    if total >= VRAM_TIGHT_MIB:
        return Check("GPU", WARN, detail, "tight for VoxCPM2: close other programs that use the GPU")
    return Check("GPU", WARN, detail, "too small for full-precision VoxCPM2")


def check_disk(free_gb: float) -> Check:
    detail = f"{free_gb:.0f} GB free"
    if free_gb < DISK_FAIL_GB:
        return Check("Disk", FAIL, detail, f"the models need about {DISK_FAIL_GB} GB")
    if free_gb < DISK_WARN_GB:
        return Check("Disk", WARN, detail, "enough for the models, with little to spare")
    return Check("Disk", OK, detail)


def check_tool(name: str, why: str, path: str | None) -> Check:
    return Check(name, OK, path) if path else Check(name, WARN, "not found", why)


def free_disk_gb() -> float:
    """Free space at home. Under WSL the virtual disk reports more than C: can really hold."""
    free = [shutil.disk_usage(Path.home()).free]
    if "WSL_DISTRO_NAME" in os.environ and Path("/mnt/c").is_dir():
        free.append(shutil.disk_usage("/mnt/c").free)
    return min(free) / 1024**3


def run_checks() -> list[Check]:
    smi = run(["nvidia-smi", "--query-gpu=name,memory.total,memory.used", "--format=csv,noheader,nounits"])
    return [
        check_python(),
        check_gpu(smi),
        check_disk(free_disk_gb()),
        check_tool("ffmpeg", "needed to read mp3 and m4a recordings", shutil.which("ffmpeg")),
        check_tool("Ollama", "needed for local chat; an API works too", shutil.which("ollama")),
    ]


def report(checks: list[Check]) -> int:
    for c in checks:
        print(f"{c.status:<5}{c.name:<8}{c.detail}")
        if c.hint:
            print(f"{'':13}-> {c.hint}")
    return 1 if any(c.status == FAIL for c in checks) else 0
