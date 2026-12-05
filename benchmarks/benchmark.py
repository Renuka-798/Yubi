import json, platform, statistics, time
from pathlib import Path
from datetime import date
from decimal import Decimal as D
from bondiq.models import Bond
from bondiq.engine import price, risk_measures

def main(iterations=1000):
    b = Bond(D("1000"), D("0.05"), date(2024,1,1), date(2034,1,1),
             date(2026,12,5), 2, "ACT/ACT-ISDA", "USD")
    samples = []
    start = time.perf_counter()
    for _ in range(iterations):
        t0 = time.perf_counter()
        price(b, D("0.0475"))
        risk_measures(b, D("0.0475"))
        samples.append((time.perf_counter() - t0) * 1000)
    total = time.perf_counter() - start
    ordered = sorted(samples)
    def percentile(p):
        return ordered[min(len(ordered)-1, int((len(ordered)-1)*p))]
    result = {
        "environment": {"python": platform.python_version(), "platform": platform.platform()},
        "iterations": iterations,
        "total_seconds": round(total, 6),
        "throughput_valuations_per_second": round(iterations / total, 2),
        "latency_ms": {
            "mean": round(statistics.mean(samples), 6),
            "p50": round(percentile(0.50), 6),
            "p95": round(percentile(0.95), 6),
            "p99": round(percentile(0.99), 6)
        },
        "note": "Local microbenchmark; includes price and risk calculation, excludes API/network/database."
    }
    out = Path("benchmarks/latest_results.json")
    out.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps(result, indent=2))

if __name__ == "__main__":
    main()
