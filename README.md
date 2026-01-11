# CCTV Server

This project provides a lightweight CCTV control center that can monitor and record network streams, plus a simple web UI to manage cameras and recordings.

## Features
- Add, update, and remove camera stream endpoints.
- Start/stop recording per camera (segmenting into 5-minute MP4 files).
- Web UI for managing the fleet and downloading recordings.
- Windows build scripts for generating a standalone executable and installer.

## Prerequisites
- Python 3.11+
- [`ffmpeg`](https://ffmpeg.org/) available on the system PATH (used for recording streams).
- Windows build requirements (if building the installer):
  - [PyInstaller](https://pyinstaller.org/)
  - [NSIS](https://nsis.sourceforge.io/Main_Page)

## Quick start
```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m cctv_server --host 0.0.0.0 --port 8000
```
Open `http://localhost:8000` to access the UI.

### Data layout
By default, the server stores data in `~/.cctv_server`:
- `cameras.json` for camera metadata
- `recordings/<camera_id>/` for MP4 segments

Pass `--data-dir` to override the base directory.

## Building the Windows executable
1. Install dependencies:
   ```powershell
   pip install -r requirements.txt
   pip install pyinstaller
   ```
2. Build the executable:
   ```powershell
   pyinstaller --name CCTVServer --onefile --add-data "cctv_server/templates;templates" --add-data "cctv_server/static;static" cctv_server/__main__.py
   ```
   The executable is created in `dist/CCTVServer.exe`.

## Building the Windows installer
1. Install [NSIS](https://nsis.sourceforge.io/Main_Page).
2. Run the helper script:
   ```powershell
   ./scripts/build_installer.ps1
   ```
   The installer will be output to `installer/CCTVServerInstaller.exe`.

## API Endpoints
- `GET /api/cameras`
- `POST /api/cameras`
- `PATCH /api/cameras/<camera_id>`
- `DELETE /api/cameras/<camera_id>`
- `POST /api/cameras/<camera_id>/start`
- `POST /api/cameras/<camera_id>/stop`
- `GET /api/cameras/<camera_id>/recordings`
- `GET /api/cameras/<camera_id>/recordings/<filename>`
