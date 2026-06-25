# Harness Quality Gates

Use these gates for stateful, interactive, tool-backed, simulated-user, UI, coding, CRM/support, MCP, or production-proxy RL environments. The source lesson is simple: in RL, the environment is the data generator. A broken harness creates poisoned trajectories, not harmless noise.

## Failure Taxonomy
- Stale state: tools return old state after a mutation or under load, so rational agent behavior is punished.
- Reward hack: the reward checks a proxy such as visible tests, schema validity, or reported success instead of task intent.
- False resolution: status changes are rewarded while the underlying customer, code, data, or operational problem remains unsolved.
- Silent timeout default: the harness substitutes default success/failure values instead of surfacing an error.
- Reset contamination: state from episode N changes episode N+1.
- Reward flattening: rounding, clipping, or coarse pass/fail labels erase meaningful quality differences.
- Production-distribution mismatch: mock data is cleaner, smaller, more complete, or less adversarial than deployment data.
- Action-space drift: training exposes unavailable deployment actions, or hides actions the deployed agent must use.
- Load fragility: APIs, databases, UI state, queues, or mock services fail under expected throughput.
- Race or nondeterminism: repeated replay from the same seed produces materially different state, reward, or terminal outcome without an explicit stochastic contract.

## Required Harness Checks
- Freshness: after every state-mutating action, read paths used by the agent and verifier must observe the current state or explicitly report consistency lag.
- Timeout behavior: timeouts must fail closed and be logged as environment errors; do not silently return default values.
- Reset isolation: run repeated reset/replay tests and prove no prior episode state affects the next episode.
- Load target: test the harness at the deployment-relevant or training-relevant QPS/concurrency target before scaling rollouts.
- Production parity: compare schemas, missing fields, dirty inputs, edge cases, permissions, latency, and action availability against the intended deployment surface.
- Reward resolution: test whether a mediocre and strong solution receive distinguishable rewards when the domain requires ranking.
- Fail-fast: broken tools, broken verifier paths, stale reads, and impossible state transitions must throw or mark the episode as environment/verifier error before gradient use.

## Trajectory Review
- Inspect raw trajectories before training and after every major harness or reward change.
- Build a failure taxonomy from traces: `model_error`, `environment_error`, `verifier_error`, `leakage`, `exploit`, `unsafe_action`, `ambiguous_task`, and `distribution_mismatch`.
- Keep environment/verifier error rate separate from task success. A failed harness step should not become a negative model-learning signal.
- Stop and fix the harness if environment or verifier error rate exceeds 5% on inspected smoke trajectories.
- Record representative clean, model-failure, harness-failure, verifier-failure, exploit, and ambiguous trajectories.

## Domain Examples
- Sales or CRM: test cache freshness after lead updates, pipeline mutations, assignment changes, and load spikes.
- Coding: hidden and metamorphic tests must catch hardcoded visible-test solutions; code review or invariant checks are needed when pass/fail tests are underspecified.
- Customer support: reward problem resolution and policy-compliant evidence, not only ticket status changes.
- Data tools: verify final artifacts from source data and state, not self-reported metrics.
- UI or SaaS dashboards: verify action availability and side effects against the intended product interface.

## Stop Conditions
- The harness has random tracebacks, race conditions, broken code, or service downtime under minimal expected load.
- Bad episodes are not flagged and excluded before training.
- The agent can receive positive reward for stale data, false resolution, visible-test gaming, status-only completion, or deployment-impossible actions.
- Production-like messy inputs, missing fields, edge cases, and latency are absent from training and smoke tests.
- Failure analysis cannot distinguish model mistakes from harness or verifier defects.
