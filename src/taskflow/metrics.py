"""Метрики Prometheus — джерело SLI для docs/slo.yaml.

- `taskflow_http_requests_total{method,route,status}` — лічильник запитів;
- `taskflow_http_request_duration_seconds{route}` — гістограма латентності (кошики під p95 < 300 мс);
- `taskflow_webhook_deliveries_total{result}` — результати доставки вебхуків (success/failure/skipped).
"""
import time

from prometheus_client import CONTENT_TYPE_LATEST, Counter, Histogram, generate_latest
from starlette.requests import Request
from starlette.responses import Response

REQUESTS = Counter("taskflow_http_requests_total", "HTTP requests", ["method", "route", "status"])
LATENCY = Histogram("taskflow_http_request_duration_seconds", "HTTP request latency", ["route"],
                    buckets=(0.05, 0.1, 0.2, 0.3, 0.5, 1, 2, 5, 10, 30))
WEBHOOK = Counter("taskflow_webhook_deliveries_total", "Webhook delivery attempts", ["result"])


async def metrics_middleware(request: Request, call_next):
    """Вимірює кожен запит (крім /metrics) за шаблоном маршруту, а не сирим шляхом."""
    start = time.perf_counter()
    status = 500
    try:
        response = await call_next(request)
        status = response.status_code
        return response
    finally:
        route = request.scope.get("route")
        path = getattr(route, "path", "unmatched")
        if path != "/metrics":
            REQUESTS.labels(request.method, path, str(status)).inc()
            LATENCY.labels(path).observe(time.perf_counter() - start)


def metrics_endpoint() -> Response:
    """Віддає метрики у текстовому форматі Prometheus."""
    return Response(generate_latest(), media_type=CONTENT_TYPE_LATEST)
