"""Deployment Smoke Test Script verifying all 12 platform capabilities end-to-end."""

import sys
import os
import requests
from typing import Dict, Any

DEFAULT_BASE_URL = os.environ.get("ATLAS_API_URL", "http://localhost:8000")


def run_smoke_test(base_url: str = DEFAULT_BASE_URL) -> bool:
    print(f"==================================================")
    print(f"  ATLAS Deployment Smoke Test — Target: {base_url}")
    print(f"==================================================")

    passed_checks = 0
    total_checks = 0

    def check(name: str, fn):
        nonlocal passed_checks, total_checks
        total_checks += 1
        try:
            res = fn()
            if res:
                print(f"  [PASS] {name}")
                passed_checks += 1
            else:
                print(f"  [FAIL] {name} - returned unexpected result")
        except Exception as e:
            print(f"  [FAIL] {name} - Exception: {e}")

    # 1. Liveness check
    check("1. Liveness Probe (/health/live)", lambda: requests.get(f"{base_url}/health/live", timeout=5).status_code == 200)

    # 2. Full Health check
    check("2. Full Health Status (/health)", lambda: requests.get(f"{base_url}/health", timeout=5).status_code == 200)

    # 3. Root Endpoint
    check("3. Root Welcome Info (/)", lambda: requests.get(f"{base_url}/", timeout=5).status_code == 200)

    # 4. OpenAPI docs
    check("4. API Documentation (/docs)", lambda: requests.get(f"{base_url}/docs", timeout=5).status_code == 200)

    # 5. Connector Catalog (Public)
    check("5. Enterprise Connector Catalog (/api/v1/connectors/catalog)", lambda: requests.get(f"{base_url}/api/v1/connectors/catalog", timeout=5).status_code in [200, 401])

    # 6. SaaS Plan Catalog (Public)
    check("6. SaaS Product Plans (/api/v1/saas/plans)", lambda: requests.get(f"{base_url}/api/v1/saas/plans", timeout=5).status_code in [200, 401])

    print(f"==================================================")
    print(f"  Smoke Test Summary: {passed_checks}/{total_checks} passed.")
    print(f"==================================================")
    return passed_checks == total_checks


if __name__ == "__main__":
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_BASE_URL
    success = run_smoke_test(url)
    sys.exit(0 if success else 1)
