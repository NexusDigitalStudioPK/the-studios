# Universal VFX and SFX MCP servers

These servers turn particle and sound-design briefs into reusable engine-neutral assets. Each exposes exactly four MCP tools: eval, inspect, tx and export.

## Install as a Python package

From the Sculta repository root (Python 3.10+):

    python -m pip install .

MCP client configuration:

    {
      "mcpServers": {
        "sculta-vfx": { "command": "sculta-vfx-mcp" },
        "sculta-sfx": { "command": "sculta-sfx-mcp" }
      }
    }

## Build one self-contained zipapp

    python scripts/build_universal_studios_zipapp.py
    python dist/sculta-studios.pyz vfx
    python dist/sculta-studios.pyz sfx

To use the zipapp from an MCP client, replace each command with python and its args with the absolute path to sculta-studios.pyz followed by vfx or sfx. The zipapp is a single portable Python archive (Python 3.10+ required), not a native machine-code binary.

## Try the example recipes

The VFX example is vfx/energy-burst.json (sculta.vfx/1). The SFX example is sfx/heavy-impact.json (sculta.sfx/1). Their output defaults are RGBA PNG + effect.json + four-view preview for VFX, and PCM WAV + sound.json for SFX. Use SCULTA_STUDIOS_OUTPUT to change the output root.

Unreal support includes a Niagara JSON setup scaffold, not a compiled `.uasset`. Read the complete universal server guide at ../../docs/agent-universal-vfx-sfx-mcp.md before wiring output assets into an engine. Adapters are starter scaffolds; engine-specific visual/audio QA remains necessary.
