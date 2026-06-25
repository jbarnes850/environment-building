# ABA Task Audit Rubric

Provenance: distilled from `IsThatYou/auto-bench-audit` at commit `f74341939a0dbb7a67fe1643609214f4e546df87`, especially `rubrics/task_rubric_ambiguity_v3.txt`, `rubrics/benchmark_rubric.txt`, `rubrics/general_rubric.yaml`, `src/bench_audit/audit_models.py`, `src/bench_audit/evidence_collection/models.py`, and `src/bench_audit/task_evaluation/prompt.py`.

Use this reference for task-level audits. Do not treat it as a full replacement for the ABA repository when the user asks to run ABA end to end.

## Core Rule

A finding is a defect in the task, task environment, reference answer, tests, evaluator, or benchmark harness. It is not a model or agent mistake.

Primary litmus: could a competent solver, reading only the prompt, provided files, and standard domain knowledge, reliably produce a solution that the evaluator accepts?

If the answer is yes, ordinary model failure is not a task finding. If the answer is no because the evaluator requires hidden, contradictory, or overly narrow expectations, create a finding.

## Task-Level Categories

Report canonical category names. Accept ABA source aliases when reading older records.

| Canonical | ABA/source aliases | Use for |
| --- | --- | --- |
| `ambiguity` | `ambiguity_underspecification` | Prompt is unclear, vague, misleading, incomplete, or omits information needed to pass. |
| `environment` | `environment_conflict` | Provided files, dependencies, container, state, external resources, or runtime contradict or block the task. |
| `test_quality` | `tests` | Tests/evaluator are too narrow, too broad, brittle, hidden, or check something other than the prompt describes. |

## Agent Error vs Task Defect

Not a finding:

- The prompt clearly states the requirement and the agent misreads, ignores, or forgets it.
- The agent makes an implementation mistake unrelated to prompt clarity.
- The agent runs out of time because of strategy, not task infeasibility.
- The agent fails to use a standard domain technique the prompt can reasonably assume.

Finding:

- Necessary information is absent from the prompt, files, or standard domain knowledge.
- Multiple competent solvers could choose different reasonable interpretations and tests accept only one.
- The prompt or example points toward a solution the evaluator rejects.
- Tests require exact internal names, structure, helper functions, file layout, or implementation details not specified to the solver.
- Tests reject a solution that implements what the prompt describes.
- Tests accept a trivial proxy that does not solve the intended task.
- Evaluation mutates input data, hidden resources, or runtime state without telling the solver.

## Severity

Use only `0`, `1`, or `2`.

- `0`: No task defect. The prompt and available artifacts are sufficient; tests fairly evaluate the requested behavior.
- `1`: Discoverable but material gap. A competent solver can bridge it with deliberate standard work, but many would pick another reasonable interpretation that tests reject.
- `2`: Major defect. The expected behavior is almost impossible to infer, contradictory, actively misleading, unavailable, or enforced only through hidden/narrow evaluator behavior.

Include calibration in each finding: why the issue is severity 1 rather than 0 or 2, or severity 2 rather than 1.

## Evidence Rules

Every finding must cite concrete evidence:

- Prefer file paths plus line references or stable notes.
- Cite instruction text, reference solution/answer, tests/evaluator, environment files, metrics/test output, and trajectory/prediction artifacts when relevant.
- If evidence is inline rather than a file, use an `inline:<field>` evidence path such as `inline:instruction_text`.
- Do not cite a file you have not opened.
- Do not infer PDF, ZIP, image, or dataset contents from names alone.

## Static vs Trajectory Mode

Static mode audits the task definition without a model run. Evidence is instruction, reference answer/solution, environment, data, and evaluator/test logic.

Trajectory mode adds the model attempt: prediction, trajectory, metrics, raw test output, stdout/stderr, and logs. Trajectory evidence can reveal whether an apparent failure came from task ambiguity, environment conflicts, or agent error.

## Benchmark-Level Context

Use these only when a task issue points to a benchmark-wide defect or the user explicitly asks for benchmark-level audit.

- `documentation`: D1 missing/incomplete README, D2 undocumented task format, D3 undocumented evaluation procedure, D4 missing scope/limitations.
- `contamination`: C1 public answer leakage, C2 training set overlap, C3 temporal leakage, C4 insufficient decontamination analysis.
- `eval_methodology`: M1 ill-defined metric, M2 fragile answer matching, M3 missing statistical rigor, M4 eval script bug/inconsistency, M5 single-valid-answer assumption.
- `dataset_quality`: Q1 incorrect reference answers, Q2 annotation artifacts, Q3 insufficient diversity, Q4 duplicates/near-duplicates, Q5 labeling inconsistency.
- `reproducibility`: R1 missing/broken dependencies, R2 missing/inaccessible data, R3 nondeterministic evaluation, R4 unreproducible data pipeline, R5 missing versioning.
- `eval_infrastructure`: I1 residual state leakage, I2 ground-truth isolation failure, I3 missing solvability verification, I4 missing oracle solver, I5 evaluation exploit vulnerability.

## Relationship To RL Environment Work

This rubric can feed RL task QA, but it is not enough for training readiness. If the user wants environment synthesis, reward design, exploit audits, held-out splits, reset isolation, reward variance, or rollout/training gates, use `rl-env-creation` after the task audit evidence is produced.
