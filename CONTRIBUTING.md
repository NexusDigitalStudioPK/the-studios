# Contributing to Sculta Studios

## Development Setup

```bash
# Clone the repository
git clone https://github.com/NexusDigitalStudioPK/the-studios.git
cd the-studios

# Install in development mode
pip install -e .

# Run all tests
python -m unittest discover -s studios -t . -p "test_*.py"

# Run skill validators
python scripts/validate_skills.py
python scripts/validate_skill_behavior.py
```

## Repositories

This repository is a standalone migration of the Roblox-relevant parts of [Sculta](https://github.com/NexusDigitalStudioPK/sculta). The Sculta repository is intentionally left untouched — no PRs are merged or modified here.

## Making Changes

1. **Create a branch**: `git checkout -b feature/your-feature`
2. **Make changes**: Focus on one studio or subsystem at a time
3. **Run tests**: `python -m unittest discover -s studios -t . -p "test_*.py"`
4. **Run validators**: `python scripts/validate_skills.py && python scripts/validate_skill_behavior.py`
5. **Update docs**: Keep `studios/README.md`, `progress.md`, and `CHANGELOG.md` current
6. **Update skills**: If you change tool behavior, update the corresponding `skills/*/SKILL.md`
7. **Submit PR**: Open a pull request with a clear description

## Studio Guidelines

### 3D Studio
- Prefer the standalone geometry backend for prototyping
- Use Sculta CLI for production-quality geometry
- Always validate GLB structural integrity

### VFX Studio
- All presets must be deterministic (same seed = same output)
- Flipbooks must use straight alpha PNG
- Roblox flipbooks require fully populated grids and <= 30 FPS

### SFX Studio
- All output is mono 16-bit PCM WAV
- Short-form presets (20s max) cannot meet the 50 MB final-media floor
- Use `SCULTA_STUDIOS_DEV_MODE=1` for development iterations

### Effects Pipeline
- Never pad files to meet the 50 MB floor
- Automated QA never grants artistic approval
- Human visual review and audio audition are mandatory

### Review Studio
- Inspects immutable outputs only
- Never silently approves or overwrites source media
- Comparison is evidence, not approval

## Testing

- Unit tests live alongside source code in `studios/*/test_*.py`
- Integration tests live in `studios/test_integration.py`
- Skill behavior contracts live in `skill-evals/behavior-cases.json`
- Skill routing evaluations live in `skill-evals/routing-cases.json`

## Documentation

- `studios/README.md` — studio map and canonical commands
- `docs/MIGRATION_FROM_SCULTA.md` — migration provenance and exclusions
- `docs/effects-pipeline-architecture.md` — pipeline design
- `docs/effects-quality-standard.md` — quality gates and standards
- `progress.md` — migration and verification status
- `CHANGELOG.md` — release history

## Budget

This project operates on a **$0 budget**. No paid dependencies, services, APIs, subscriptions, or Robux are required or introduced.
