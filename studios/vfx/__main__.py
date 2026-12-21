"""Run Sculta VFX Studio as a standalone CLI or MCP server."""
from __future__ import annotations
import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta VFX Studio")
    parser.add_argument("mode", nargs="?", choices=("generate", "mcp"),
                        default="generate")
    parser.add_argument("--preset", default="explosion",
                        help="VFX preset to generate")
    parser.add_argument("--output-dir", default="output/vfx",
                        help="Output directory for generated assets")
    parser.add_argument("--frames", type=int, default=16)
    parser.add_argument("--resolution", type=int, default=128)
    parser.add_argument("--columns", type=int, default=4)
    parser.add_argument("--fps", type=float, default=24.0)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--engine", default="generic",
                        choices=("generic", "roblox", "unity", "unreal"))
    parser.add_argument("--tint", default="255,255,255",
                        help="RGB tint as R,G,B integers")
    args, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]

    if args.mode == "mcp":
        from studios.vfx.mcp_server import main as run
        return run()

    from studios.vfx.vfx_studio import generate_flipbook
    tint = tuple(int(p.strip()) for p in args.tint.split(","))
    import json
    result = generate_flipbook(args.preset, args.output_dir, args.frames,
                               args.resolution, args.columns, args.seed,
                               args.fps, args.engine, tint)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
