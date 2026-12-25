import pytest

from voice2avatar import doctor
from voice2avatar.doctor import FAIL, OK, WARN


@pytest.mark.parametrize("smi, status", [
    ("NVIDIA GeForce RTX 4090, 24564, 900\n", OK),
    ("NVIDIA GeForce RTX 4060, 8188, 782\n", WARN),
    ("Tesla T4, 15360, 0\n", OK),
    ("garbage", WARN),
    (None, WARN),
])
def test_gpu(smi, status):
    assert doctor.check_gpu(smi).status == status


def test_gpu_picks_the_largest():
    assert "4090" in doctor.check_gpu("RTX 4060, 8188, 0\nRTX 4090, 24564, 0").detail


@pytest.mark.parametrize("free, status", [(5, FAIL), (15, WARN), (52, OK)])
def test_disk(free, status):
    assert doctor.check_disk(free).status == status


def test_python():
    assert doctor.check_python((3, 9, 1)).status == FAIL
    assert doctor.check_python((3, 12, 0)).status == OK


def test_only_failures_fail_the_report(capsys):
    assert doctor.report([doctor.Check("a", WARN, "x", "fix it")]) == 0
    assert doctor.report([doctor.Check("a", FAIL, "x")]) == 1
    assert "fix it" in capsys.readouterr().out
