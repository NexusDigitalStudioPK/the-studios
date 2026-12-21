# SFX Studio

Synthesize real, deterministic game sound effects as mono PCM WAV files. Python's standard library only.

## Quickstart

```bash
python3 -m studios.sfx.sfx_studio generate \
  --preset impact --sample-rate 44100 --seed 7 \
  --output-dir output/sfx/impact
```

Outputs: `impact.wav` (actual 16-bit PCM audio) and `impact.json` (duration, sample rate, seed and synthesis metadata).

Presets: `laser`, `explosion`, `impact`, `whoosh`, `magic`, `powerup`, `pickup`, `footstep`, `electric`.

Use `--duration`, `--volume`, `--sample-rate`, `--seed` and `--pitch` (0.25–4.0) to create variations. Pitch changes the oscillator frequency trajectory; volume controls the pre-normalization level. Audition before shipping. Layer components for richer events (for example low explosion boom + debris ticks + air tail).


For combined geometry + VFX layers + SFX layers, use the [Creative Studio runner](../README.md) with a single event brief.
