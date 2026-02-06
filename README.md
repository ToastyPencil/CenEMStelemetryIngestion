# CenEMS Telemetry Ingestion Service

## Overview
This project is a lightweight telemetry ingestion service designed for an energy management platform. It receives device readings via a REST API, stores them, computes derived metrics (specifically energy deltas), and provides a minimal dashboard for visualization.

## Quick Start

### Prerequisites
- Docker and Docker Compose

### Running the Application
1.  Navigate to the project directory:
    ```bash
    cd cenems-telemetry
    ```
2.  Start the services:
    ```bash
    docker-compose up --build
    ```
3.  Access the Dashboard: [http://localhost:8080](http://localhost:8080)
4.  Access API Documentation: [http://localhost:8000/docs](http://localhost:8000/docs)

### Generating Test Data
A script is provided to populate the system with 24 hours of sample data for multiple buildings and metrics.
```bash
./populate_data.sh
```
### Running Tests 

The project includes a test suite covering ingestion, delta calculation, and reset detection.
```bash
docker-compose run --rm backend pytest
```

## Assumptions

1.  **Metric Types**:
    *   **Cumulative Counters**: Metrics like `energy_kwh` and `water_m3` are assumed to be cumulative counters (ever-increasing).
    *   **Gauges**: Metrics like `temperature_c` and `voltage_v` are treated as instantaneous values. While the system calculates deltas for all metrics for simplicity, deltas are primarily relevant for counters.
2.  **Reset Detection**:
    *   If a cumulative counter reports a value lower than the previous reading, it is treated as a **device reset** or rollover.
    *   In this case, the `delta` is assumed to be the current reading (assuming a reset to 0), and the `is_reset` flag is set to `True`.
3.  **Building Creation**: Buildings are created automatically upon the first ingestion of data for a new `building_id`.

## Data Model

The system uses a relational database (SQLite for this exercise) with the following schema:

### Buildings
*   `id` (String, PK): Unique identifier for the building.
*   `name` (String): Display name.

### Readings
*   `id` (Integer, PK): Auto-incrementing ID.
*   `building_id` (FK): Reference to the building.
*   `device_id` (String): Identifier for the specific sensor/meter.
*   `metric_name` (String): Type of measurement (e.g., `energy_kwh`, `temperature_c`).
*   `timestamp` (DateTime): Time of the reading.
*   `value` (Float): The raw value received.
*   `unit` (String): Unit of measurement.
*   `delta` (Float): Computed difference from the previous reading.
*   `is_reset` (Boolean): Flag indicating if a counter reset occurred.

## Delta Calculation Logic

The core logic resides in `backend/app/crud.py`:

1.  When a reading is ingested, the system fetches the **most recent previous reading** for the same `device_id` and `metric_name`.
2.  **If a previous reading exists**:
    *   `raw_diff = current_value - previous_value`
    *   If `raw_diff < 0`: A reset is detected. `delta = current_value`, `is_reset = True`.
    *   If `raw_diff >= 0`: Normal operation. `delta = raw_diff`, `is_reset = False`.
3.  **If no previous reading exists** (first ingestion):
    *   `delta = 0.0`, `is_reset = False`.

## Future Improvements & Scaling

If this system were to be scaled for production or larger workloads, the following improvements would be prioritized:

1.  **Database**: Replace SQLite with a time-series optimized database like **TimescaleDB** or **InfluxDB** to handle high-frequency ingestion and efficient time-range queries.
2.  **Architecture**: Introduce a message queue (e.g., **RabbitMQ**, **Kafka**) between the ingestion API and the worker/database to decouple ingestion from processing and handle load spikes.
3.  **Security**: Implement authentication (e.g., JWT, API Keys) for the ingestion endpoints and the dashboard.
4.  **Frontend**: Migrate the frontend to a modern framework like **React** or **Vue.js** with TypeScript for better state management and component reusability.
5.  **Testing**: Expand test coverage to include integration tests for the API and frontend end-to-end tests.