---
name: task-audit
description: Audit individual benchmark tasks, eval tasks, coding tasks, data tasks, or verifier-backed task packages for prompt ambiguity, environment conflicts, and evaluation/test defects using the Auto Bench Audit task rubric plus deterministic QA. Use when the user asks for task audit, benchmark task QA, rubric-based task verification, LLM judge plus deterministic checker review, "is this task fair/verifiable", "audit these eval tasks", "check task quality before training/eval", or wants real-time pass/fail evidence on task artifacts. Do not use for quote-level trajectory annotation, paper-to-codebook iteration, or full RL environment design unless the request is specifically about task-level audit evidence.
---

# Task Audit

## Overview

Audit a task artifact itself, not the model that attempted it. The audit asks whether a competent solver, given only the task prompt, provided files, and standard domain knowledge, could reliably produce a solution that the evaluator accepts.

The skill is based on the task-level rubric and schema pattern in `IsThatYou/auto-bench-audit` (ABA). Use it as a compact real-time loop: deterministic QA checks the artifact bundle and output schema; the judge pass applies the rubric and emits evidence-backed `PASS`, `REVIEW`, or `FAIL`.

## Boundaries

- Use `trace-qualitative-analyst` when the user wants quote-level annotation of an agent trajectory.
- Use `discovery-qualitative-analyst` when the user wants to iterate a behavior/codebook from papers.
- Use `rl-env-creation` when the user is designing a full RL environment, reward system, task generator, harness, or training readiness gate.
- Use this skill when the unit of work is a concrete task, task family sample, benchmark item, verifier item, or eval artifact bundle.

## Inputs

Require enough evidence to audit the task:

- `instruction_text` or an instruction file.
- `reference_answer` or `solution_ref` when the benchmark has a gold answer or reference solution.
- `tests_ref`, evaluator code, scoring logic, rubric, judge prompt, or another verifiable acceptance path.
- `environment_ref` or task bundle files when the task depends on starter code, data, container files, tools, images, PDFs, or other external artifacts.
- Optional trajectory-mode evidence: prediction, trajectory, metrics, stdout/stderr, and test output.

If the task depends on a missing artifact, do not infer its contents. Return `insufficient_evidence` and list the missing evidence.

## Workflow

### 1. Build the Artifact Inventory

Classify the audit mode:

- `static`: task definition, reference answer/solution, environment files, and evaluator/test logic are available, but no model trajectory is being audited.
- `trajectory`: static evidence plus agent prediction, trajectory, metrics, and raw test output are available.

Create a compact inventory before judging:

- Task id, benchmark/source name, domain, audit mode.
- Absolute or workspace-resolvable paths for every artifact.
- Which files were opened and read.
- Which deterministic checks can run locally.
- Missing or unreadable evidence.

### 2. Load the Rubric

Read `references/aba-task-rubric.md` before assigning findings. The central rule is: a finding is a task or benchmark defect, not an agent mistake.

Use the three task-level axes:

- `ambiguity`: prompt/specification ambiguity or missing information.
- `environment`: provided files, dependencies, state, or runtime conflict with the task.
- `test_quality`: tests/evaluators are too narrow, too broad, hidden, brittle, or misaligned.

Accept ABA aliases in source material (`ambiguity_underspecification`, `environment_conflict`, `tests`) but report the canonical names above.

### 3. Run Deterministic QA

Before the judge pass, do all cheap deterministic checks:

- Verify every cited path exists and is readable. For generated audit JSON, run:
  ```bash
  python3 scripts/validate_task_audit.py <audit-record.json> --check-paths --artifact-root <task-root>
  ```
- Open and inspect instruction, reference, tests/evaluator, environment files, and external artifacts listed in audit notes.
- If feasible, run the task's deterministic verifier or tests on the reference solution/gold output. Record the command and result.
- Check that the task has a real acceptance path. A schema-valid answer, success marker, or status flag is not enough unless it proves the intended task was solved.

If deterministic QA fails, the audit cannot be `PASS`. Use `FAIL` for concrete defects and `REVIEW` for missing evidence.

### 4. Apply the Judge Rubric

For each suspected issue, ask:

- Could a competent solver pass from the prompt, provided files, and standard domain knowledge without seeing hidden tests?
- Are the tests/evaluator checking what the prompt actually asks?
- Does the environment contradict or block the task?
- Is the issue discoverable with standard tools, or does it require guessing/reverse-engineering hidden expectations?

Do not create a finding for ordinary agent error:

- The prompt clearly states the requirement and the agent ignored it.
- The agent wrote incorrect code unrelated to prompt clarity.
- The agent used an inefficient strategy.
- The agent missed a standard domain technique the prompt can reasonably assume.

Every finding needs `claim`, `category`, `subtype`, `severity`, `why_it_matters`, `evidence`, `calibration`, and `suggested_fix`.

### 5. Decide Pass/Review/Fail

Use this final gate:

- `PASS`: deterministic QA passes, all required evidence was inspected, and no severity 1 or 2 task defects were found.
- `REVIEW`: evidence is incomplete, confidence is low, or only severity 1 defects exist.
- `FAIL`: any severity 2 defect exists, evaluator/reference execution fails, required artifacts are missing, or the task can pass through a proxy/exploit rather than solving the intended problem.

When multiple judge passes are available, require agreement for `PASS`. If judges disagree, report `REVIEW` and show the disagreement.

## Output Contract

Produce two artifacts for non-trivial audits:

- `task_audit_record.json`: machine-checkable record following `references/audit-record-schema.md`.
- `task_audit_report.md`: short human report with final gate, deterministic QA, findings, and exact evidence paths.

Use this order in chat:

1. Final gate: `PASS`, `REVIEW`, or `FAIL`.
2. Highest-severity findings first.
3. Deterministic QA commands and results.
4. Missing evidence or blocked checks.

## Resources

- `references/aba-task-rubric.md`: distilled ABA task rubric, provenance, category aliases, severity calibration, and benchmark-level context.
- `references/audit-record-schema.md`: required JSON record shape and report fields.
- `scripts/validate_task_audit.py`: deterministic validator for audit records and evidence paths.
