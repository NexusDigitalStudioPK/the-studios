"""Run the browser UI by default or the unified agent MCP with --mcp."""

from __future__ import annotations

import argparse


def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta Effects Pipeline")
    parser.add_argument("mode", nargs="?", choices=("studio", "mcp"), default="studio")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8765)
    args = parser.parse_args()
    if args.mode == "mcp":
        from studios.effects_pipeline.mcp_server import main as run

        return run()
    from studios.effects_pipeline.server import serve

    serve(args.host, args.port)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
