from prometheus_client import Counter, Histogram

generation_requests_total = Counter(
    "generation_requests_total",
    "Total generation requests",
    ["type"],
)

generation_success_total = Counter(
    "generation_success_total",
    "Successful generations",
    ["type"],
)

generation_failed_total = Counter(
    "generation_failed_total",
    "Failed generations",
    ["type"],
)

generation_cost_total = Counter(
    "generation_cost_total",
    "Total cost of generations in tokens",
)

api_requests_total = Counter(
    "api_requests_total",
    "Total API requests",
    ["path", "method"],
)

request_latency_seconds = Histogram(
    "request_latency_seconds",
    "Request latency",
    ["path", "method"],
)

