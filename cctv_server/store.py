from __future__ import annotations

import json
import uuid
from dataclasses import asdict, dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Iterable


@dataclass
class Camera:
    camera_id: str
    name: str
    stream_url: str
    created_at: str


class CameraStore:
    def __init__(self, data_dir: Path) -> None:
        self._data_dir = data_dir
        self._data_dir.mkdir(parents=True, exist_ok=True)
        self._path = self._data_dir / "cameras.json"
        if not self._path.exists():
            self._path.write_text("[]", encoding="utf-8")

    def list_cameras(self) -> list[Camera]:
        return [Camera(**item) for item in self._load()]

    def get_camera(self, camera_id: str) -> Camera | None:
        for camera in self.list_cameras():
            if camera.camera_id == camera_id:
                return camera
        return None

    def add_camera(self, name: str, stream_url: str) -> Camera:
        camera = Camera(
            camera_id=str(uuid.uuid4()),
            name=name,
            stream_url=stream_url,
            created_at=datetime.now(timezone.utc).isoformat(),
        )
        items = self._load()
        items.append(asdict(camera))
        self._save(items)
        return camera

    def update_camera(self, camera_id: str, name: str | None, stream_url: str | None) -> Camera:
        items = self._load()
        updated: Camera | None = None
        for item in items:
            if item["camera_id"] == camera_id:
                if name is not None:
                    item["name"] = name
                if stream_url is not None:
                    item["stream_url"] = stream_url
                updated = Camera(**item)
                break
        if updated is None:
            raise KeyError(f"Camera {camera_id} not found")
        self._save(items)
        return updated

    def delete_camera(self, camera_id: str) -> None:
        items = [item for item in self._load() if item["camera_id"] != camera_id]
        self._save(items)

    def _load(self) -> list[dict[str, str]]:
        return json.loads(self._path.read_text(encoding="utf-8"))

    def _save(self, items: Iterable[dict[str, str]]) -> None:
        self._path.write_text(json.dumps(list(items), indent=2), encoding="utf-8")
