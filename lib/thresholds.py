from dataclasses import dataclass


@dataclass(frozen=True)
class Limits:
    max_failure_ratio: float
    max_p95_ms: float


def evaluate(limits: Limits, total_requests: int, total_failures: int, p95_ms: float):
    """Compare a result with the limits. Return a list of problems; empty means pass"""
    problems = []
    if total_requests == 0:
        return ["no requests were made"]

    failure_ratio = total_failures / total_requests
    if failure_ratio > limits.max_failure_ratio:
        problems.append(
            f"failure ratio {failure_ratio:.2%} is above the limit {limits.max_failure_ratio:.2%}"
        )

    if p95_ms > limits.max_p95_ms:
        problems.append(
            f"95th percentile {p95_ms:.0f} ms is above the limit {limits.max_p95_ms:.0f} ms"
        )

    return problems
