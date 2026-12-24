"""Dispatch Sculta studio MCPs, CLIs and the combined human/agent Effects pipeline."""

from __future__ import annotations

import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Sculta portable VFX, SFX, 3D and Effects pipeline studios."
    )
    parser.add_argument(
        "studio",
        choices=(
            "vfx",
            "sfx",
            "3d",
            "creative",
            "effects",
            "effects-mcp",
            "vfx-mcp",
            "sfx-mcp",
            "studio",
            "browser",
            "templates",
            "catalog",
        ),
        help="Studio or tool to run",
    )
    args, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]

    if args.studio == "vfx":
        from studios.vfx.mcp_server import main as run
    elif args.studio == "sfx":
        from studios.sfx.mcp_server import main as run
    elif args.studio == "3d":
        from studios.three_d.three_d_studio import main as run
    elif args.studio == "creative":
        from studios.creative_studio import main as run
    elif args.studio == "templates":
        from studios.template_catalog import main as run
    elif args.studio == "effects":
        from studios.effects_pipeline.mcp_server import main as run
    elif args.studio == "effects-mcp":
        from studios.effects_pipeline.mcp_server import main as run
    elif args.studio == "vfx-mcp":
        from studios.vfx.mcp_server import main as run
    elif args.studio == "sfx-mcp":
        from studios.sfx.mcp_server import main as run
    else:
        from studios.effects_pipeline.server import main as run
    return run()


if __name__ == "__main__":
    raise SystemExit(main())
