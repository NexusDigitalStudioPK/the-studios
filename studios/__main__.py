"""Dispatch Sculta studio MCPs and the combined human/agent Effects pipeline."""
from __future__ import annotations
import argparse
import sys

def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta portable VFX, SFX and Effects pipeline.")
    parser.add_argument("studio", choices=("vfx", "sfx", "effects", "studio", "browser"),
                        help="VFX MCP, SFX MCP, combined Effects MCP or human browser studio")
    args, remaining = parser.parse_known_args()
    if args.studio == "vfx":
        from studios.vfx.mcp_server import main as run
    elif args.studio == "sfx":
        from studios.sfx.mcp_server import main as run
    elif args.studio == "effects":
        from studios.effects_pipeline.mcp_server import main as run
    else:
        from studios.effects_pipeline.server import main as run
    sys.argv = [sys.argv[0], *remaining]
    return run()

if __name__ == "__main__":
    raise SystemExit(main())
