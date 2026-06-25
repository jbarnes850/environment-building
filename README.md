# Environment Building

Skill library for building RL environments and evaluation tasks that are worth training on.

The core premise is blunt: in RL, the environment is the data generator. A broken task harness does not merely add noise; it corrupts trajectories, rewards the wrong behavior, and can push optimization toward reward hacking. This repository packages two agent skills that make environment work more disciplined before any expensive training run starts.

## Skills

### `rl-env-creation`

Use [`skills/rl-env-creation/SKILL.md`](skills/rl-env-creation/SKILL.md) when designing or auditing a full RL environment, task generator, tool sandbox, verifier-backed corpus, or training-readiness gate.

It enforces this order:

1. Rubric before schema.
2. Schema before environment.
3. Environment before training.
4. Training only after task-quality, harness-quality, reward-hacking, and reward-variance gates pass.

Primary artifacts:

- `environment_contract`: world model, state transitions, tool/API surface, reset semantics, construction mode, and reward boundary.
- `task_quality_report`: task distribution, difficulty calibration, solvability evidence, split boundaries, and provenance.
- `harness_quality_report`: freshness, reset isolation, timeout behavior, load behavior, action-space parity, and environment/verifier error rate.
- `reward_hacking_report`: exploit taxonomy coverage, hardening decisions, exploit rate, and residual risks.
- `training_readiness`: validation commands, smoke rollout results, reward variance, and go/no-go.

### `task-audit`

Use [`skills/task-audit/SKILL.md`](skills/task-audit/SKILL.md) when the unit of work is a concrete benchmark task, eval item, coding/data task, verifier-backed package, or task-family sample.

It audits the task artifact, not the model attempt. The central question is whether a competent solver, given only the prompt, files, and standard domain knowledge, could reliably produce a solution that the evaluator accepts.

Primary artifacts:

- `task_audit_record.json`: machine-checkable audit record following [`skills/task-audit/references/audit-record-schema.md`](skills/task-audit/references/audit-record-schema.md).
- `task_audit_report.md`: human report with final gate, deterministic QA, findings, and exact evidence paths.

Final gates:

- `PASS`: deterministic QA passes, all required evidence was inspected, and no severity 1 or 2 task defects were found.
- `REVIEW`: evidence is incomplete, confidence is low, or only severity 1 defects exist.
- `FAIL`: any severity 2 defect exists, evaluator/reference execution fails, required artifacts are missing, or the task can pass through a proxy/exploit rather than solving the intended problem.

## Repository Layout

```text
skills/
  rl-env-creation/
    SKILL.md
    references/
    scripts/
  task-audit/
    SKILL.md
    agents/
    references/
    scripts/
```

The `references/` files are part of the skills. Do not copy only `SKILL.md` if you want the full behavior; the workflows depend on the reference gates, templates, and validators.

## Use

Copy the desired skill directory into an agent skill path, or point your agent runtime at the `SKILL.md` file and preserve sibling `references/` and `scripts/` directories.

For task-level audit records:

```bash
python3 skills/task-audit/scripts/validate_task_audit.py <audit-record.json> --check-paths --artifact-root <task-root>
```

For RL task metadata manifests:

```bash
python3 skills/rl-env-creation/scripts/task_quality_audit.py <tasks.jsonl>
```

## Related Work Cited By The Skills

The skills draw on environment synthesis, realistic agent evaluation, task audit, and reward-hacking work. This list covers the related works explicitly mentioned in the skill files and references.

### Automated Environment Scaling

- [Agent-World: Scaling Real-World Environment Synthesis for Evolving General Agent Intelligence](https://arxiv.org/abs/2604.18292).
- [EnvScaler: Scaling Tool-Interactive Environments for LLM Agent via Programmatic Synthesis](https://arxiv.org/abs/2601.05808), with official implementation at [RUC-NLPIR/EnvScaler](https://github.com/RUC-NLPIR/EnvScaler).
- [Agent World Model: Infinity Synthetic Environments for Agentic Reinforcement Learning](https://arxiv.org/abs/2602.10090), with code at [Snowflake-Labs/agent-world-model](https://github.com/Snowflake-Labs/agent-world-model) and dataset at [Snowflake/AgentWorldModel-1K](https://huggingface.co/datasets/Snowflake/AgentWorldModel-1K).
- [AutoForge: Automated Environment Synthesis for Agentic Reinforcement Learning](https://arxiv.org/abs/2512.22857).
- [ScaleEnv: Scaling Environment Synthesis from Scratch for Generalist Interactive Tool-Use Agent Training](https://arxiv.org/abs/2602.06820).
- [GUI-GENESIS: Automated Synthesis of Efficient Environments with Verifiable Rewards for GUI Agent Post-Training](https://arxiv.org/abs/2602.14093).
- [Gym-Anything: Turn any Software into an Agent Environment](https://arxiv.org/abs/2604.06126), which introduces CUA-World; see also the [Gym-Anything project page](https://cmu-l3.github.io/gym-anything/).
- [TRACE: Capability-Targeted Agentic Training](https://arxiv.org/html/2604.05336v1).

### Expert And High-Fidelity Agent Environments

- [EnterpriseBench Corecraft: Training Generalizable Agents on High-Fidelity RL Environments](https://arxiv.org/abs/2602.16179).
- [The Hierarchy of Agentic Capabilities: Evaluating Frontier Models on Realistic RL Environments](https://arxiv.org/abs/2601.09032).
- [Riemann-Bench: A Benchmark for Moonshot Mathematics](https://arxiv.org/abs/2604.06802).
- [BenchFlow](https://www.benchflow.ai/) and its SkillsBench, ClawsBench, and runtime projects.
- [BankerToolBench: Evaluating AI Agents in End-to-End Investment Banking Workflows](https://arxiv.org/abs/2604.11304), with code at [Handshake-AI-Research/bankertoolbench](https://github.com/Handshake-AI-Research/bankertoolbench).

### Reward Hacking, Leakage, And Harness Quality

- [Reward Hacking Benchmark: Measuring Exploits in LLM Agents with Tool Use](https://arxiv.org/abs/2605.02964).
- [Natural Emergent Misalignment from Reward Hacking in Production RL](https://arxiv.org/abs/2511.18397).
- [Reward Hacking in the Era of Large Models: Mechanisms, Emergent Misalignment, Challenges](https://arxiv.org/abs/2604.13602).
- [Robust Optimization for Mitigating Reward Hacking with Correlated Proxies](https://arxiv.org/abs/2604.12086); see also the [OpenReview record](https://openreview.net/forum?id=0wW6Ml0qku).
- Auriel Wright, [How to Stop Shipping Low-Quality RL Environments (with Examples)](https://www.latent.space/p/bad-envs), Latent.Space.

### Task And Benchmark Audit

- [Automated Benchmark Auditing for AI Agents and Large Language Models](https://arxiv.org/html/2605.26079v2).
- [IsThatYou/auto-bench-audit](https://github.com/IsThatYou/auto-bench-audit), specifically the ABA task rubric lineage noted in [`skills/task-audit/references/aba-task-rubric.md`](skills/task-audit/references/aba-task-rubric.md).

## Non-Goals

- This is not a benchmark suite.
- This is not an RL framework.
- This is not a substitute for executing task verifiers, smoke rollouts, or live backend checks.

The library is a control surface for deciding whether a task, environment, harness, or reward path is good enough to trust.
