# CenEMS Telemetry Ingestion Service

A lightweight, containerized telemetry ingestion platform designed for energy management data. This system ingests raw device readings, computes energy consumption deltas, detects meter resets, and provides a visualization dashboard.

## Quick Start

### Prerequisites
- Docker and Docker Compose installed.

### Deployment
Run the entire stack (Backend, Frontend, and Tests) with a single command:

```bash
docker-compose up --build
