"""Database Performance and Query Latency Benchmark Runner.
Measures real query execution times and computes P50, P95, P99 percentiles across core operations.
"""

import sys
import os
import time
from typing import List, Dict, Any

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.session import SessionLocal, engine, Base
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.memory import Memory
from app.models.document import Document
from app.models.task import Task
from app.models.auth_audit import AuthAuditEvent
from app.observability.metrics import calculate_percentile, aggregate_latency_statistics


def benchmark_operation(name: str, fn, iterations: int = 50) -> Dict[str, Any]:
    latencies: List[float] = []
    for _ in range(iterations):
        t0 = time.perf_counter()
        fn()
        t1 = time.perf_counter()
        latencies.append(round((t1 - t0) * 1000, 3))

    stats = aggregate_latency_statistics(latencies)
    print(f"  [{name: <30}] P50: {stats['p50_ms']: >6.2f}ms | P95: {stats['p95_ms']: >6.2f}ms | P99: {stats['p99_ms']: >6.2f}ms | Avg: {stats['avg_ms']: >6.2f}ms")
    return {"operation": name, "stats": stats}


def run_database_benchmarks(iterations: int = 30):
    print(f"=== Running Database Performance Benchmark ({iterations} iterations/op) ===")
    Base.metadata.create_all(bind=engine)
    results = []
    db = SessionLocal()

    try:
        # 1. Employee Listing
        res1 = benchmark_operation(
            "Employee Listing",
            lambda: db.query(Employee).limit(50).all(),
            iterations=iterations,
        )
        results.append(res1)

        # 2. Conversation Listing
        res2 = benchmark_operation(
            "Conversation Retrieval",
            lambda: db.query(Conversation).order_by(Conversation.created_at.desc()).limit(20).all(),
            iterations=iterations,
        )
        results.append(res2)

        # 3. Memory Search
        res3 = benchmark_operation(
            "Memory Search by Scope",
            lambda: db.query(Memory).filter(Memory.memory_type == "USER_PREFERENCE").limit(50).all(),
            iterations=iterations,
        )
        results.append(res3)

        # 4. Document Search
        res4 = benchmark_operation(
            "Document Metadata Search",
            lambda: db.query(Document).filter(Document.status == "ready").limit(50).all(),
            iterations=iterations,
        )
        results.append(res4)

        # 5. Task Listing
        res5 = benchmark_operation(
            "Task Listing by Status",
            lambda: db.query(Task).filter(Task.status == "COMPLETED").limit(50).all(),
            iterations=iterations,
        )
        results.append(res5)

        # 6. Audit Log Retrieval
        res6 = benchmark_operation(
            "Audit Log Retrieval",
            lambda: db.query(AuthAuditEvent).order_by(AuthAuditEvent.created_at.desc()).limit(100).all(),
            iterations=iterations,
        )
        results.append(res6)

    finally:
        db.close()

    print("\n[OK] Database performance benchmark completed successfully.")
    return results


if __name__ == "__main__":
    run_database_benchmarks()
