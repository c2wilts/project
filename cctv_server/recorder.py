from __future__ import annotations

import subprocess
import threading
from dataclasses import dataclass
from pathlib import Path


@dataclass
class RecordingStatus:
    camera_id: str
    is_recording: bool
    output_dir: Path | None
    last_error: str | None


class RecorderManager:
    def __init__(self, recordings_dir: Path) -> None:
        self._recordings_dir = recordings_dir
        self._recordings_dir.mkdir(parents=True, exist_ok=True)
        self._processes: dict[str, subprocess.Popen[str]] = {}
        self._errors: dict[str, str] = {}
        self._lock = threading.Lock()

    def status(self, camera_id: str) -> RecordingStatus:
        with self._lock:
            process = self._processes.get(camera_id)
            is_running = process is not None and process.poll() is None
            if not is_running and process is not None:
                self._processes.pop(camera_id, None)
            return RecordingStatus(
                camera_id=camera_id,
                is_recording=is_running,
                output_dir=self._recordings_dir / camera_id,
                last_error=self._errors.get(camera_id),
            )

    def start(self, camera_id: str, stream_url: str) -> None:
        with self._lock:
            existing = self._processes.get(camera_id)
            if existing and existing.poll() is None:
                return
            output_dir = self._recordings_dir / camera_id
            output_dir.mkdir(parents=True, exist_ok=True)
            output_pattern = str(output_dir / "%Y%m%d_%H%M%S.mp4")
            cmd = [
                "ffmpeg",
                "-hide_banner",
                "-loglevel",
                "error",
                "-i",
                stream_url,
                "-c",
                "copy",
                "-f",
                "segment",
                "-segment_time",
                "300",
                "-reset_timestamps",
                "1",
                "-strftime",
                "1",
                output_pattern,
            ]
            process = subprocess.Popen(
                cmd,
                stdout=subprocess.DEVNULL,
                stderr=subprocess.PIPE,
                text=True,
            )
            self._processes[camera_id] = process
            self._errors.pop(camera_id, None)
            watcher = threading.Thread(
                target=self._watch_process,
                args=(camera_id, process),
                daemon=True,
            )
            watcher.start()

    def stop(self, camera_id: str) -> None:
        with self._lock:
            process = self._processes.get(camera_id)
            if process is None:
                return
            process.terminate()
            self._processes.pop(camera_id, None)

    def list_recordings(self, camera_id: str) -> list[Path]:
        directory = self._recordings_dir / camera_id
        if not directory.exists():
            return []
        return sorted(directory.glob("*.mp4"), reverse=True)

    def _watch_process(self, camera_id: str, process: subprocess.Popen[str]) -> None:
        stderr = process.stderr.read() if process.stderr else ""
        code = process.wait()
        if code != 0:
            with self._lock:
                if stderr.strip():
                    self._errors[camera_id] = stderr.strip()
