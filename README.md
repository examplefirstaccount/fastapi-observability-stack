# FastAPI Golden Signals Monitoring

A demonstration of **SRE Observability** principles using FastAPI, Prometheus, and Grafana. This project deploys a self-contained monitoring stack that visualizes the **4 Golden Signals** (Latency, Traffic, Errors, Saturation).

## 🚀 Quick Start

1. **Clone the repository**
2. **Start the stack:**
   ```bash
   docker compose up --build -d
   ```
3. **Wait ~30 seconds** for the containers to initialize and the load generator to create traffic.

## 🔗 Access Points

| Service | URL | Credentials | Description |
| :--- | :--- | :--- | :--- |
| **Grafana** | [http://localhost:3000](http://localhost:3000) | `admin` / `admin` | The Observability Dashboard |
| **API Docs** | [http://localhost:8000/docs](http://localhost:8000/docs) | N/A | Swagger UI with detailed schemas |
| **App** | [http://localhost:8000](http://localhost:8000) | N/A | The Target Application |

## 📊 The Dashboard

The Grafana dashboard is **auto-provisioned** (Infrastructure as Code). You do not need to import anything manually.

**It monitors the 4 Golden Signals:**
1.  **Traffic:** Requests per second (broken down by endpoint).
2.  **Errors:** Rate of HTTP 5xx responses.
3.  **Latency:** P99 and P50 request duration.
4.  **Saturation:** Container CPU and Memory usage.

## ⚙️ Architecture

The project consists of 4 Docker containers:

1.  **`app`**: A FastAPI application instrumented with `prometheus-fastapi-instrumentator`.
    *   Exposes `/metrics` for scraping.
    *   Has endpoints to simulate **Latency** (`/slow`) and **Errors** (`/error`).
2.  **`load_generator`**: A Python script that generates "organic" traffic patterns.
    *   ~70% Success (`/`)
    *   ~20% Slow (`/slow` - 0.1s to 1.0s delay)
    *   ~10% Errors (`/error` - HTTP 500)
3.  **`prometheus`**: Scrapes the app every 5 seconds.
4.  **`grafana`**: Visualizes the data.
