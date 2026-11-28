# quickpizza-load-tests

Load tests for [QuickPizza](https://github.com/grafana/quickpizza), written with [Locust](https://locust.io).
The tests simulate two kinds of users. When a run ends, the results are checked against pass/fail limits, so the tests can gate a CI pipeline.

## Requirements

- Python 3.13+
- [uv](https://docs.astral.sh/uv/)
- Docker with Compose, to run QuickPizza locally

## Quick start

```bash
# install dependencies
uv sync

# start QuickPizza and its Postgres database on http://localhost:3333
docker compose -f target/compose.yaml up -d

# run the smoke test
mkdir -p reports
uv run locust --config configs/smoke.conf
```

Reports are written to `reports/`: an HTML report plus Locust's CSV files.

Stop the target when you're done:

```bash
docker compose -f target/compose.yaml down
```

## Test profiles

The defaults are in `locust.conf`: `locustfile.py`, host `http://localhost:3333`, and headless mode. Each profile in `configs/` adds its own settings on top of those defaults:

| Profile | Users | Spawn rate | Duration | Limits (failure ratio / p95) | Report |
|---|---|---|---|---|---|
| `configs/smoke.conf`  | 5   | 1/s  | 30s | 1% / 500 ms (defaults) | `reports/smoke.*`  |
| `configs/load.conf`   | 50  | 5/s  | 3m  | 1% / 500 ms (defaults) | `reports/load.*`   |
| `configs/stress.conf` | 300 | 10/s | 5m  | 5% / 3000 ms           | `reports/stress.*` |

```bash
uv run locust --config configs/load.conf
```

Any setting can be overridden on the command line, e.g. `--host https://quickpizza.grafana.com` or `--run-time 1m`.

To open the web UI instead of running headless:

```bash
uv run locust --headless=false
```

## Load shapes

`shapes/` contains custom `LoadTestShape` classes. When a shape is loaded, it controls the user count and spawn rate, and `--users`, `--spawn-rate` and `--run-time` are ignored.

- **`StepShape`** (`shapes/step.py`): adds 40 users every 30 seconds, up to 280 users at 3.5 minutes.
- **`SpikeShape`** (`shapes/spike.py`): runs 10 users for 30s, bursts to 100 users for 30s, then drops back to 10 for 30s.

Load a shape by passing it as an extra locustfile:

```bash
uv run locust -f locustfile.py,shapes/spike.py
```

## Simulated users

| User | Weight | Behaviour |
|---|---|---|
| `Visitor` (`users/visitor.py`) | 3 | Anonymous. Reads quotes, names and adjectives. |
| `PizzaFan` (`users/pizza_fan.py`) | 1 | Registers with a random Faker account and logs in, then asks for pizza recommendations, rates the last pizza it got, and lists its ratings. |

`PizzaFan` checks the responses, not just the status codes. A recommendation fails if it has no pizza in it, or if the user asked for a vegetarian pizza and got one with meat. The dietary restrictions sent with each request are picked at random from `data/restrictions.json`.

## Pass/fail limits

`lib/gate.py` adds two command-line options and checks them when Locust quits:

| Option | Default | Meaning |
|---|---|---|
| `--max-failure-ratio` | `0.01` | Highest allowed share of failed requests |
| `--max-p95-ms` | `500` | Highest allowed 95th percentile response time, in ms |

If any limit is broken, the reasons are logged as `LIMIT BROKEN: ...` and Locust exits with code `1`. Otherwise it exits with `0`. A run that made no requests also fails.

```bash
uv run locust --config configs/load.conf --max-p95-ms 300
```

## Project layout

```
api/endpoints.py     QuickPizza API paths
users/               Locust user classes (base login flow, Visitor, PizzaFan)
lib/checks.py        response status helper
lib/data.py          test data loading
lib/gate.py          pass/fail limits hooked into Locust
lib/thresholds.py    limit evaluation logic
lib/stages.py        stage lookup used by the load shapes
shapes/              custom load shapes
configs/             test profiles
data/                test data (dietary restrictions)
target/compose.yaml  local QuickPizza + Postgres
```

## CI

`.github/workflows/load-test.yml` runs on pull requests and on manual dispatch:

1. **checks**: `ruff check` and `ruff format --check`.
2. **smoke**: starts QuickPizza with Docker Compose, waits for `/ready`, and runs the smoke profile. If a limit is broken, the job fails. The `reports/` directory is uploaded as the `locust-report` artifact, whether the job passed or failed.

## Development

```bash
uv run ruff check .
uv run ruff format .
```
