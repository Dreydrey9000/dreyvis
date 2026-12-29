"""A Kokoro worker that never becomes ready must be closed, not forgotten.

Each one holds about 1GB. On 2026-12-28, 14 of them were running at once
because a load that passed LOAD_TIMEOUT left its process behind.
"""
import asyncio
import os

import pytest

import tts

NEVER_READY = "exec sleep 60"
WRONG_MARKER = "printf '\\000\\000\\000\\001'\nexec sleep 60"


def _alive(pid: int) -> bool:
    try:
        os.kill(pid, 0)
        return True
    except ProcessLookupError:
        return False


@pytest.fixture
def fake_worker(monkeypatch, tmp_path):
    """Stand in for the Kokoro python with a small script that records its pid."""
    pid_file = tmp_path / "pid"

    def make(body: str):
        script = tmp_path / "fake-python"
        script.write_text(f"#!/bin/sh\necho $$ > '{pid_file}.tmp'\nmv '{pid_file}.tmp' '{pid_file}'\n{body}\n")
        script.chmod(0o755)
        monkeypatch.setattr(tts, "KOKORO_PYTHON", str(script))
        monkeypatch.setattr(tts, "_kokoro_proc", None)
        monkeypatch.setattr(tts, "_kokoro_lock", asyncio.Lock())
        monkeypatch.setenv("JARVIS_TTS", "kokoro")
        return pid_file

    yield make
    if pid_file.exists() and _alive(int(pid_file.read_text())):
        os.kill(int(pid_file.read_text()), 9)


async def _wait_for_pid(pid_file) -> int:
    for _ in range(500):
        if pid_file.exists():
            return int(pid_file.read_text())
        await asyncio.sleep(0.02)
    raise AssertionError("the fake worker never started")


async def _assert_dies(pid: int):
    for _ in range(100):
        if not _alive(pid):
            return
        await asyncio.sleep(0.02)
    raise AssertionError("the worker is still running after its load failed")


@pytest.mark.asyncio
async def test_worker_is_closed_when_loading_times_out(fake_worker, monkeypatch):
    pid_file = fake_worker(NEVER_READY)
    monkeypatch.setattr(tts, "LOAD_TIMEOUT", 3.0)
    assert await tts._kokoro_chunk("Hello.") is None
    await _assert_dies(await _wait_for_pid(pid_file))


@pytest.mark.asyncio
async def test_worker_is_closed_when_it_sends_the_wrong_marker(fake_worker):
    pid_file = fake_worker(WRONG_MARKER)
    await tts.warm_kokoro()
    await _assert_dies(await _wait_for_pid(pid_file))


@pytest.mark.asyncio
async def test_worker_is_closed_when_loading_is_cancelled(fake_worker):
    pid_file = fake_worker(NEVER_READY)
    task = asyncio.create_task(tts._kokoro_chunk("Hello."))
    pid = await _wait_for_pid(pid_file)
    task.cancel()
    with pytest.raises(asyncio.CancelledError):
        await task
    await _assert_dies(pid)
