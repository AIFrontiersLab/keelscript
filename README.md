# Training Stability Observatory

Training Stability Observatory architecture

[![CI](https://img.shields.io/badge/ci-pytest-blue)](.github/workflows/ci.yml)
![Python](https://img.shields.io/badge/python-3.11%2B-blue)
![Dependencies](https://img.shields.io/badge/runtime%20deps-zero-brightgreen)
![Architecture](https://img.shields.io/badge/architecture-hexagonal-purple)

This repository implements **Training Stability Observatory** as **Componentized Pipeline (Lambda Architecture Hybrid)**. The concept path centres on **Metric Ingestor**, **Stream Processor**, **Anomaly Detector**, and **Alert Router & Action Engine**. In this design, scoring and ordering stay behind swappable ports, candidates can be annotated without coupling to infrastructure, and inbound requests are validated and bounded at the edge. The runtime uses only the Python standard library, so every behaviour in this README can be run and tested on a laptop in seconds.

## Contents

- [Why this exists](#why-this-exists)
- [Architecture at a glance](#architecture-at-a-glance)
- [Pipeline stages](#pipeline-stages)
- [Components](#components)
- [Quick start](#quick-start)
- [HTTP API](#http-api)
- [Configuration](#configuration)
- [Governance model](#governance-model)
- [Resilience model](#resilience-model)
- [Observability](#observability)
- [Design trade-offs](#design-trade-offs)
- [Failure modes](#failure-modes)
- [Project layout](#project-layout)
- [Testing strategy](#testing-strategy)
- [Extending the pipeline](#extending-the-pipeline)
- [Deployment](#deployment)
- [Design integrity](#design-integrity)
- [Limitations](#limitations)

## Why this exists

Large Language Model (LLM) training runs are expensive and fragile. Engineers often detect instability (loss spikes, gradient explosions, divergence) only after significant compute waste. Current monitoring is reactive and siloed.

Success is judged against:

- Detection Latency: < 30 seconds from anomaly occurrence to alert.
- False Positive Rate: < 5% for 'critical' alerts.
- Compute Overhead: < 1% of total training throughput.

Effective training stability monitoring requires a decoupled, real-time architecture. By separating ingestion (sidecars) from processing (streaming) and detection (ML), we achieve low overhead and high reliability. The key insight is that gradient statistics, not just loss values, are the leading indicators of divergence.

Most write-ups of Componentized Pipeline (Lambda Architecture Hybrid) stop at a box diagram. This repository goes further: every box is a module, every arrow is a port, and every failure mode named in the design has a test that injects it.

## Architecture at a glance

**Training Stability Observatory** follows **Componentized Pipeline (Lambda Architecture Hybrid)**.

Concept components and how they collaborate:

- **Metric Ingestor** (`ingest`): A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step.

- **Stream Processor** (`enrich`): Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes.

- **Anomaly Detector** (`score`): Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states.

- **Alert Router & Action Engine** (`score`): Routes alerts to Slack/Email. For 'Critical' divergence signals, it can trigger a pre-defined action (e.g., 'Save Checkpoint' or 'Reduce LR') via the training orchestrator API.

The service is hexagonal: inbound adapters (HTTP, CLI) drive an application bus; domain rules and stage strategies sit inside; outbound adapters implement ports for persistence, corpus access, caching, events, and audit. Only `container.py` wires concrete classes.

```mermaid
flowchart TB
    subgraph Inbound[Inbound adapters]
        http[WSGI HTTP API]
        cli[CLI]
    end
    subgraph Application
        bus[Message bus] --> handlers[Use-case handlers]
        handlers --> orch[Orchestrator]
        handlers --> uow[Unit of work]
    end
    subgraph Core[Domain + stages]
        stages[Stage strategies] --> domain[Domain model and rules]
        components[Concept components] --> stages
    end
    subgraph CrossCutting[Cross-cutting]
        res[Resilience]
        gov[Governance]
        obs[Observability]
        wf[Workflows]
    end
    subgraph Outbound[Outbound adapters]
        repo[Run repositories]
        corpus[Corpus]
        cache[TTL cache]
        events[Event bus]
        audit[Audit sinks]
    end
    http --> bus
    cli --> bus
    orch --> stages
    orch --> res
    orch --> obs
    orch --> wf
    stages --> gov
    stages -. ports .-> Outbound
    uow -. ports .-> repo
```

### Request flow

```mermaid
flowchart LR
    client([Client]) --> api[HTTP / CLI adapter]
    api --> bus[[Message bus]]
    bus --> orch{{Orchestrator}}
    orch --> s0["Metric Ingestor<br/><i>ingest</i>"]
    s0 --> s1["Corpus Retrieval<br/><i>retrieve</i>"]
    s1 --> s2["Stream Processor<br/><i>enrich</i>"]
    s2 --> s3["Ranking Cache<br/><i>cache</i>"]
    s3 --> s4["Anomaly Detector<br/><i>score</i>"]
    s4 --> s5["Alert Router & Action Engine<br/><i>score</i>"]
    s5 --> s6["Graceful Fallback<br/><i>fallback</i>"]
    s6 --> s7["Access Policy<br/><i>policy</i>"]
    s7 --> s8["Token Budget Governor<br/><i>budget</i>"]
    s8 --> s9["Answer Assembly<br/><i>answer</i>"]
    s9 --> out([Outcome: answer or abstain])
    orch -.-> obs[(Metrics / traces / audit)]
    orch -.-> store[(Run repository)]
```

### Data flow

1. Training Node
2. Metric Ingestor
3. Kafka
4. Stream Processor
5. Anomaly Detector
6. Alert Router

## Pipeline stages

For **Training Stability Observatory**, the default stage order is `metric_ingestor`, `corpus_retrieval`, `stream_processor`, `ranking_cache`, `anomaly_detector`, `alert_router_action_engine`, `graceful_fallback`, `access_policy`, `token_budget_governor`, and `answer_assembly`. Stages are ordered by role so ingest comes first, policy and budget gates sit before release, and answer assembly is last. Override the topology with `pipeline.stages` in any profile or `TRAINING_STABILITY_OBSERVATORY_PIPELINE__STAGES`.

| # | Stage | Role | Critical | Source |
|---|---|---|---|---|
| 1 | `metric_ingestor` (Metric Ingestor) | `ingest` | yes | [component](docs/components/metric_ingestor.md) |
| 2 | `corpus_retrieval` (Corpus Retrieval) | `retrieve` | no | built-in |
| 3 | `stream_processor` (Stream Processor) | `enrich` | no | [component](docs/components/stream_processor.md) |
| 4 | `ranking_cache` (Ranking Cache) | `cache` | no | [component](docs/components/ranking_cache.md) |
| 5 | `anomaly_detector` (Anomaly Detector) | `score` | no | [component](docs/components/anomaly_detector.md) |
| 6 | `alert_router_action_engine` (Alert Router & Action Engine) | `score` | no | [component](docs/components/alert_router_action_engine.md) |
| 7 | `graceful_fallback` (Graceful Fallback) | `fallback` | no | built-in |
| 8 | `access_policy` (Access Policy) | `policy` | yes | built-in |
| 9 | `token_budget_governor` (Token Budget Governor) | `budget` | no | [component](docs/components/token_budget_governor.md) |
| 10 | `answer_assembly` (Answer Assembly) | `answer` | yes | built-in |

## Components

| Component | Role | Responsibility |
|---|---|---|
| [Metric Ingestor](docs/components/metric_ingestor.md) | `ingest` | A lightweight Python agent running on each training node. It hooks into the training loop via callbacks to capture loss, gradient norms, and learning rates at every step. |
| [Stream Processor](docs/components/stream_processor.md) | `enrich` | Consumes metric streams. Maintains rolling windows (e.g., last 100 steps) for each training run. Calculates derived metrics: gradient variance, loss slope, and cosine similarity of gradients across nodes. |
| [Anomaly Detector](docs/components/anomaly_detector.md) | `score` | Applies statistical models (e.g., Isolation Forest for multivariate outliers, EWMA for trend shifts) to the enriched metrics. Flags 'Warning' or 'Critical' states. |
| [Alert Router & Action Engine](docs/components/alert_router_action_engine.md) | `score` | Routes alerts to Slack/Email. For 'Critical' divergence signals, it can trigger a pre-defined action (e.g., 'Save Checkpoint' or 'Reduce LR') via the training orchestrator API. |
| [Ranking Cache](docs/components/ranking_cache.md) | `cache` | Short-circuits repeated identical requests with a TTL-bounded ranking cache keyed by principal. |
| [Token Budget Governor](docs/components/token_budget_governor.md) | `budget` | Enforces per-request and global token ceilings before evidence reaches the answer stage. |

Concept modules for **Training Stability Observatory** live under `src/training_stability_observatory/components/` (`metric_ingestor/`, `stream_processor/`, `anomaly_detector/`, and `alert_router_action_engine/`). Each folder owns its config, port, service, validators, models, metrics, errors, and registry adapter.

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
make test
python -m training_stability_observatory describe
python -m training_stability_observatory run examples/requests/governed_query.json
python -m training_stability_observatory serve --port 8080
```

Library use for **Training Stability Observatory**:

```python
from training_stability_observatory import build_container
from training_stability_observatory.application.commands import RunPipeline

container = build_container()
outcome = container.bus.handle(RunPipeline(request={
    "query": 'How does Training Stability Observatory address: Diagnose loss spikes, gradient problems and divergence?',
    "principal": {"subject": "alice", "roles": ["reader"], "groups": ["eng"]},
    "candidates": [{"doc_id": "a", "text": 'Diagnose loss spikes, gradient problems and divergence.', "score": 0.8}],
}))
print(outcome["status"], outcome.get("answer"))
```

## HTTP API

| Method | Path | Purpose |
|---|---|---|
| GET | `/healthz` | Liveness for **Training Stability Observatory** |
| GET | `/readyz` | Readiness (stages loaded, breakers closed, hooks healthy) |
| GET | `/metrics` | Prometheus exposition for this service |
| GET | `/v1/pipeline` | Stage topology for `training_stability_observatory` |
| POST | `/v1/runs` | Execute a run of this pipeline |
| GET | `/v1/runs` | Recent run summaries |
| GET | `/v1/runs/{run_id}` | Full run record including checkpoints |

A run returns HTTP `200` when completed or abstained. Errors share one envelope: `{"error": {"code", "message", "details"}, "request_id"}`. Full reference: [docs/api/http.md](docs/api/http.md) and [docs/api/openapi.yaml](docs/api/openapi.yaml).

## Configuration

Configuration for **Training Stability Observatory** follows precedence: code defaults < TOML profile (`--config` or `TRAINING_STABILITY_OBSERVATORY_CONFIG`) < environment (`TRAINING_STABILITY_OBSERVATORY_<SECTION>__<KEY>`). Unknown keys are rejected at startup.

Knobs that matter most for this design: `TRAINING_STABILITY_OBSERVATORY_PIPELINE__TOP_K`, `TRAINING_STABILITY_OBSERVATORY_CACHE__ENABLED`, `TRAINING_STABILITY_OBSERVATORY_BUDGET__DEFAULT_TOKENS`, and `TRAINING_STABILITY_OBSERVATORY_GOVERNANCE__REDACT_PII`.

```bash
TRAINING_STABILITY_OBSERVATORY_PIPELINE__TOP_K=5 TRAINING_STABILITY_OBSERVATORY_CACHE__ENABLED=false python -m training_stability_observatory config
```

Profiles: [`config/default.toml`](config/default.toml), `development.toml`, `production.toml`, `test.toml`. Reference: [docs/api/configuration.md](docs/api/configuration.md).

## Governance model

Governance for **Training Stability Observatory** is enforced by the stages in this pipeline (`budget` and `policy`).

- **Operation authorization:** callers need `run:create` before they can drive **Training Stability Observatory**.
- **Fail-closed access policy:** tenant, clearance, and ACL checks deny by default; if the policy stage fails, no candidate survives.
- **PII redaction:** e-mail, phone, SSN, and card numbers are redacted before text reaches answer assembly in **Training Stability Observatory**.
- **Budgets:** per-request token budgets are bounded by a hard ceiling before evidence is released.
- **Evidence-backed release:** answer assembly abstains when surviving evidence is insufficient for **Training Stability Observatory**.

Details: [docs/architecture/governance.md](docs/architecture/governance.md), [docs/architecture/security.md](docs/architecture/security.md).

## Resilience model

**Training Stability Observatory** treats `metric_ingestor`, `access_policy`, and `answer_assembly` as critical (failure stops or fails closed). Non-critical stages such as `corpus_retrieval`, `stream_processor`, `ranking_cache`, `anomaly_detector`, and `alert_router_action_engine` degrade and continue when possible.

| Mechanism | Scope | Behaviour for this service |
|---|---|---|
| Circuit breaker | per stage | closed → open after N failures → half-open after reset |
| Retry | per stage call | exponential backoff, retryable errors only |
| Deadline | per stage | overruns are flagged in events and metrics |
| Bulkhead | per process | rejects work beyond the in-flight limit |
| Rate limiter | per tenant | token bucket on mutating HTTP calls |
| Fallback | pipeline | restores prior-score order when a non-critical stage degrades |

```mermaid
stateDiagram-v2
    [*] --> closed
    closed --> open: failures >= threshold
    open --> half_open: reset timeout elapsed
    half_open --> closed: probe succeeds
    half_open --> open: probe fails
```

Details: [docs/architecture/resilience.md](docs/architecture/resilience.md).

## Observability

Observability is first-class for **Training Stability Observatory**:

- Structured JSON logs with run and request ids.
- In-process tracing with nested spans (`run` → `stage:<name>`).
- Prometheus metrics: `pipeline_runs_total`, `stage_executions_total`, `stage_duration_ms`, plus `component_metric_ingestor_runs_total`, `component_stream_processor_runs_total`, `component_anomaly_detector_runs_total`, and `component_alert_router_action_engine_runs_total`.
- Per-stage checkpoints stored with every run record.
- Domain events on an internal bus (`run.started`, `run.completed`, `run.abstained`, `run.failed`, `stage.degraded`, and `candidate.denied`).

## Design trade-offs

See [docs/trade-offs.md](docs/trade-offs.md).

The structural decisions are recorded as ADRs in [docs/adr/](docs/adr/).

## Failure modes


Per-stage behaviour in this repository:
| Stage | Role | On failure |
|---|---|---|
| `metric_ingestor` (Metric Ingestor) | `ingest` | Run fails; the request never reaches retrieval. |
| `corpus_retrieval` (Corpus Retrieval) | `retrieve` | Run degrades; supplied candidates (if any) continue. |
| `stream_processor` (Stream Processor) | `enrich` | Run degrades; candidates continue without annotations. |
| `ranking_cache` (Ranking Cache) | `cache` | Run degrades; the request is treated as a cache miss. |
| `anomaly_detector` (Anomaly Detector) | `score` | Run degrades; fallback restores upstream prior order. |
| `alert_router_action_engine` (Alert Router & Action Engine) | `score` | Run degrades; fallback restores upstream prior order. |
| `graceful_fallback` (Graceful Fallback) | `fallback` | Run degrades; ordering from the last healthy stage is kept. |
| `access_policy` (Access Policy) | `policy` | Run fails closed: no candidates survive, the run abstains with `policy_unavailable`. |
| `token_budget_governor` (Token Budget Governor) | `budget` | Run degrades; the answer stage still applies `top_k`. |
| `answer_assembly` (Answer Assembly) | `answer` | Run fails with `stage_failure:<name>`. |

These behaviours are listed in [docs/failure-modes.md](docs/failure-modes.md) and exercised in `tests/integration/test_degradation.py`.

## Project layout

```text
src/training_stability_observatory/
├── kernel/          # Result, errors, ids, clock, specification helpers
├── config/          # typed settings, TOML + env loader
├── domain/          # entities, policies, and invariants for Training Stability Observatory
├── ports/           # protocols the core needs
├── stages/          # role strategies used by this pipeline
├── components/      # concept components for Training Stability Observatory
│   ├── metric_ingestor/     # Metric Ingestor (ingest)
│   ├── stream_processor/     # Stream Processor (enrich)
│   ├── anomaly_detector/     # Anomaly Detector (score)
│   ├── alert_router_action_engine/     # Alert Router & Action Engine (score)
├── application/     # orchestrator, handlers, bus, unit of work
├── resilience/      # breaker, retry, deadline, bulkhead, rate limiter
├── governance/      # policy engine, budgets, RBAC, redaction
├── observability/   # logging, tracing, metrics, audit, health
├── workflows/       # run state machine and checkpoints
├── plugins/         # stage registry and lifecycle hooks
├── adapters/        # HTTP, CLI, and outbound adapters
├── container.py     # composition root
└── stage_catalog.py # default topology for training-stability-observatory
tests/               # unit, integration, contract, property, e2e
docs/                # architecture, ADRs, components, runbooks, API
deploy/              # Kubernetes manifests and Helm chart
examples/            # sample requests and corpus for Training Stability Observatory
benchmarks/          # throughput and latency harness
```

## Testing strategy

| Layer | Location | What it proves for **Training Stability Observatory** |
|---|---|---|
| Unit | `tests/unit/` | each module in isolation with fake clocks and in-memory adapters |
| Component | `tests/unit/components/` | `test_component_metric_ingestor.py`, `test_component_stream_processor.py`, `test_component_anomaly_detector.py`, and `test_component_alert_router_action_engine.py` honour their contracts |
| Contract | `tests/contract/` | adapters satisfy ports; every registered stage honours the stage contract |
| Integration | `tests/integration/` | orchestrator, HTTP, CLI, budget exhaustion, degradation, and breaker behaviour |
| Property | `tests/property/` | seeded randomized requests never violate ordering or access invariants |
| Scenario | `tests/e2e/` | data-driven scenarios in `tests/fixtures/scenarios.json` |

```bash
make test
make test-fast
make bench
```

## Extending the pipeline

Register a new stage for **Training Stability Observatory** without touching the orchestrator:

```python
from training_stability_observatory.plugins.registry import StageRegistry
from training_stability_observatory.stage_catalog import register_all
from training_stability_observatory.stages.base import Stage

class TrainingSignal(Stage):
    role = 'score'
    def process(self, ctx):
        # project-specific enrichment for Training Stability Observatory
        for c in ctx.candidates:
            c.score += 0.01
        ctx.candidates.sort(key=lambda c: -c.score)

registry = StageRegistry()
register_all(registry)
registry.register('training_signal', 'score', lambda s: TrainingSignal('training_signal', s), source="plugin")
```

Then add `'training_signal'` to `pipeline.stages`. See
[docs/guides/extending-stages.md](docs/guides/extending-stages.md) and
[examples/custom_stage_plugin.py](examples/custom_stage_plugin.py).

## Deployment

- Container image: [`Dockerfile`](Dockerfile) (non-root, health-checked) for `training_stability_observatory`.
- Local stack: [`docker-compose.yml`](docker-compose.yml).
- Kubernetes: [`deploy/k8s/`](deploy/k8s/) (Deployment, Service, HPA, PDB, NetworkPolicy, ConfigMap).
- Helm: [`deploy/helm/training-stability-observatory/`](deploy/helm/training-stability-observatory/).

```mermaid
flowchart LR
    lb[Ingress / load balancer] --> svc[Service]
    svc --> p1[training-stability-observatory pod 1]
    svc --> p2[training-stability-observatory pod 2]
    svc --> p3[training-stability-observatory pod N]
    hpa[HorizontalPodAutoscaler] -. scales .-> p1
    cm[(ConfigMap: TOML profile)] -.-> p1
    prom[(Prometheus)] -. scrapes /metrics .-> svc
    pvc[(Volume: jsonl runs + audit)] -.-> p1
```

## Design integrity

Design decisions for **Training Stability Observatory** are recorded as ADRs under [docs/adr/](docs/adr/). The executable test suite in this repository is the authoritative check of runtime behaviour.

## Limitations

- The reference scorer is lexical (BM25-style). Production deployments should register a learned relevance model behind the same `RelevanceScorer` port.
- Persistence is in-memory or JSON Lines. Use a transactional store behind `RunRepository` for multi-replica deployments of **Training Stability Observatory**.
- The event bus and tracer are in-process. Bridge them to your platform's messaging and tracing systems via the provided ports.
- Budget accounting in the reference build is token-oriented; map monetary or tool-call ceilings onto the same budget port for production limits.

## License

MIT. See [LICENSE](LICENSE).
