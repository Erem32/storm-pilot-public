# The simulation with everything it needs, for training on Kubernetes. Build it in the project folder:
#   docker build -f cluster/Dockerfile -t storm-pilot .
FROM python:3.13-slim

WORKDIR /app
COPY simulation/pyproject.toml ./
COPY simulation/storm_pilot ./storm_pilot
RUN pip install --no-cache-dir ".[cluster]"

# Not as root: if somebody breaks in, they can do less.
USER 1000
ENV STORM_PILOT_RUNS=/tmp/runs PYTHONUNBUFFERED=1

ENTRYPOINT ["python", "-m"]
CMD ["storm_pilot.experiments", "work", "--forever"]
