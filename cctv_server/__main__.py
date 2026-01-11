from __future__ import annotations

import argparse
from pathlib import Path

from cctv_server.app import create_app


def main() -> None:
    parser = argparse.ArgumentParser(description="CCTV Server")
    parser.add_argument("--host", default="0.0.0.0")
    parser.add_argument("--port", type=int, default=8000)
    parser.add_argument(
        "--data-dir",
        default=str(Path.home() / ".cctv_server"),
        help="Directory to store camera config and recordings",
    )
    args = parser.parse_args()

    app = create_app(Path(args.data_dir))
    app.run(host=args.host, port=args.port)


if __name__ == "__main__":
    main()
