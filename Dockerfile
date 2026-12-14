# Ada — Utah Math Tutor agent. Standard library only; no pip installs.
FROM python:3.12-slim

WORKDIR /app
COPY ada_agent.py SOUL.md BRAIN.md ./
COPY graphics/ ./graphics/
COPY knowledge/ ./knowledge/

# Student session notes live in /app/data — mount a volume you control
# so records stay in your sandbox and survive container restarts:
#   docker run -v "$PWD/data:/app/data" ...
RUN mkdir -p /app/data
VOLUME ["/app/data"]

ENV ADA_HOST=0.0.0.0 ADA_PORT=8765 ADA_DATA_DIR=/app/data
EXPOSE 8765

# ANTHROPIC_API_KEY is passed at run time as a secret, never baked in:
#   docker run -e ANTHROPIC_API_KEY=... ada-utah-math-tutor
CMD ["python3", "ada_agent.py"]
