# One image for every Python part of the fleet: scheduler, reasoning agent,
# robot agents, digital twin and GUI. Build context = the repository root.
FROM python:3.12-slim

ENV PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1 PYTHONPATH=/app
WORKDIR /app

COPY requirements.txt requirements-dev.txt ./
# Behind a TLS-inspecting corporate proxy, pass its CA bundle as a build secret:
#   docker build --secret id=extra_ca,src=/path/ca.crt ...   (optional)
RUN --mount=type=secret,id=extra_ca,required=false \
    if [ -s /run/secrets/extra_ca ]; then export PIP_CERT=/run/secrets/extra_ca; fi; \
    pip install --no-cache-dir -r requirements.txt "websockets>=13"

COPY . .
RUN useradd --create-home --uid 10001 fleet \
 && mkdir -p /app/state && chown -R fleet:fleet /app/state
USER fleet

# overridden per service in docker-compose.yml
CMD ["python3", "launch.py", "--help"]
