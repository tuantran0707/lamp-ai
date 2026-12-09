"""Control the desktop's default speaker through PipeWire."""
import asyncio
import re
import shutil

from .speech import desktop_audio_env


class SpeakerVolume:
    def __init__(self):
        self.tool = shutil.which("wpctl")
        self.volume = None
        self._lock = asyncio.Lock()

    async def _run(self, command, *values):
        if not self.tool:
            return None
        proc = await asyncio.create_subprocess_exec(
            self.tool, command, "@DEFAULT_AUDIO_SINK@", *values, env=desktop_audio_env(),
            stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.DEVNULL)
        return await self._wait(proc)

    @staticmethod
    async def _wait(proc):
        try:
            output, _ = await asyncio.wait_for(proc.communicate(), timeout=1.5)
            return output.decode() if proc.returncode == 0 else None
        except (TimeoutError, asyncio.CancelledError):
            if proc.returncode is None:
                proc.kill()
                await proc.wait()
            if asyncio.current_task().cancelling():
                raise
            return None

    async def _read(self):
        try:
            output = await self._run("get-volume")
        except OSError:
            output = None
        match = re.search(r"Volume:\s*(\d+(?:\.\d+)?)", output or "")
        self.volume = round(float(match[1]) * 100) if match else None
        if output and "[MUTED]" in output:
            self.volume = 0
        return self.volume

    async def refresh(self):
        async with self._lock:
            return await self._read()

    async def adjust(self, delta):
        async with self._lock:
            current = await self._read()
            if current is None:
                return False
            target = max(0, min(100, current + delta))
            try:
                for command, value in (("set-volume", f"{target}%"), ("set-mute", "0")):
                    if await self._run(command, value) is None:
                        return False
            except OSError:
                return False
            return await self._read() == target
