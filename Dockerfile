FROM python:3.13-slim

WORKDIR /app

# Install build dependencies
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Copy project files
COPY pyproject.toml README.md LICENSE ./
COPY studios ./studios
COPY scripts ./scripts
COPY skill-evals ./skill-evals
COPY skills ./skills
COPY docs ./docs
COPY research ./research

# Install the package
RUN pip install --no-cache-dir -e .

# Verify installation
RUN python -c "import studios; print('sculta-studios imported successfully')"

# Default command: run all tests
CMD ["python", "-m", "unittest", "discover", "-s", "studios", "-t", ".", "-p", "test_*.py"]
