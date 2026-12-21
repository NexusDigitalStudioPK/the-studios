"""Run Sculta SFX Studio as a standalone CLI or MCP server."""
from __future__ import annotations
import argparse
import sys


def main() -> int:
    parser = argparse.ArgumentParser(description="Sculta SFX Studio")
    parser.add_argument("mode", nargs="?", choices=("generate", "mcp"),
                        default="generate")
    parser.add_argument("--preset", default="impact",
                        help="SFX preset to synthesize")
    parser.add_argument("--output-dir", default="output/sfx",
                        help="Output directory for generated assets")
    parser.add_argument("--duration", type=float, default=None,
                        help="Duration in seconds (uses preset default if omitted)")
    parser.add_argument("--sample-rate", type=int, default=44100)
    parser.add_argument("--seed", type=int, default=7)
    parser.add_argument("--volume", type=float, default=0.85)
    parser.add_argument("--pitch", type=float, default=1.0)
    parser.add_argument("--engine", default="generic",
                        choices=("generic", "roblox", "unity", "unreal"))
    args, remaining = parser.parse_known_args()
    sys.argv = [sys.argv[0], *remaining]

    if args.mode == "mcp":
        from studios.sfx.mcp_server import main as run
        return run()

    from studios.sfx.sfx_studio import generate_sound
    import json
    result = generate_sound(args.preset, args.output_dir, args.duration,
                            args.sample_rate, args.seed, args.volume,
                            args.pitch, args.engine)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
