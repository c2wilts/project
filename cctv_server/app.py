from __future__ import annotations

from pathlib import Path

from flask import Flask, abort, jsonify, render_template, request, send_from_directory

from cctv_server.recorder import RecorderManager
from cctv_server.store import CameraStore


def create_app(data_dir: Path) -> Flask:
    app = Flask(__name__)
    data_dir.mkdir(parents=True, exist_ok=True)
    store = CameraStore(data_dir)
    recorder = RecorderManager(data_dir / "recordings")

    @app.get("/")
    def index() -> str:
        return render_template("index.html")

    @app.get("/api/cameras")
    def list_cameras():
        cameras = []
        for camera in store.list_cameras():
            status = recorder.status(camera.camera_id)
            cameras.append(
                {
                    "camera_id": camera.camera_id,
                    "name": camera.name,
                    "stream_url": camera.stream_url,
                    "created_at": camera.created_at,
                    "is_recording": status.is_recording,
                    "last_error": status.last_error,
                }
            )
        return jsonify(cameras)

    @app.post("/api/cameras")
    def add_camera():
        payload = request.get_json(force=True)
        name = payload.get("name")
        stream_url = payload.get("stream_url")
        if not name or not stream_url:
            abort(400, "name and stream_url are required")
        camera = store.add_camera(name, stream_url)
        return jsonify(
            {
                "camera_id": camera.camera_id,
                "name": camera.name,
                "stream_url": camera.stream_url,
                "created_at": camera.created_at,
            }
        )

    @app.patch("/api/cameras/<camera_id>")
    def update_camera(camera_id: str):
        payload = request.get_json(force=True)
        name = payload.get("name")
        stream_url = payload.get("stream_url")
        try:
            camera = store.update_camera(camera_id, name, stream_url)
        except KeyError:
            abort(404, "camera not found")
        return jsonify(
            {
                "camera_id": camera.camera_id,
                "name": camera.name,
                "stream_url": camera.stream_url,
                "created_at": camera.created_at,
            }
        )

    @app.delete("/api/cameras/<camera_id>")
    def delete_camera(camera_id: str):
        recorder.stop(camera_id)
        store.delete_camera(camera_id)
        return jsonify({"status": "deleted"})

    @app.post("/api/cameras/<camera_id>/start")
    def start_camera(camera_id: str):
        camera = store.get_camera(camera_id)
        if camera is None:
            abort(404, "camera not found")
        recorder.start(camera_id, camera.stream_url)
        return jsonify({"status": "recording"})

    @app.post("/api/cameras/<camera_id>/stop")
    def stop_camera(camera_id: str):
        recorder.stop(camera_id)
        return jsonify({"status": "stopped"})

    @app.get("/api/cameras/<camera_id>/recordings")
    def list_recordings(camera_id: str):
        camera = store.get_camera(camera_id)
        if camera is None:
            abort(404, "camera not found")
        recordings = [path.name for path in recorder.list_recordings(camera_id)]
        return jsonify(recordings)

    @app.get("/api/cameras/<camera_id>/recordings/<filename>")
    def download_recording(camera_id: str, filename: str):
        directory = data_dir / "recordings" / camera_id
        if not (directory / filename).exists():
            abort(404, "recording not found")
        return send_from_directory(directory, filename, as_attachment=True)

    return app
