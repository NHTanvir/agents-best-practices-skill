import requests

requests.get("https://example.com")  # harness-lint: ignore AB006 health check, process has a global watchdog
requests.get("https://example.com")  # harness-lint: ignore AB006
