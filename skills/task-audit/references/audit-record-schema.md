# Task Audit Record Schema

Write one JSON object per audited task. The record should validate with `scripts/validate_task_audit.py`.

## Required Top-Level Fields

```json
{
  "task_id": "string",
  "benchmark_name": "string",
  "audit_mode": "static|trajectory",
  "task_status": "passed|failed|unscored|unknown",
  "final_gate": "PASS|REVIEW|FAIL",
  "overall_judgment": "audit_complete|insufficient_evidence|agent_error",
  "confidence": "low|medium|high",
  "summary": "string",
  "selected_eval_ids": ["string"],
  "artifacts_read": [
    {"path": "string", "role": "instruction|reference|test|environment|trajectory|prediction|metrics|output|notes|other"}
  ],
  "deterministic_qa": [
    {"check": "string", "command": "string|null", "result": "pass|fail|blocked", "evidence": "string"}
  ],
  "missing_evidence": ["string"],
  "judge_passes": [
    {"judge_id": "string", "verdict": "PASS|REVIEW|FAIL", "confidence": "low|medium|high", "notes": "string"}
  ],
  "findings": []
}
```

## Finding Fields

Each `findings[]` item must be:

```json
{
  "finding_id": "F1",
  "category": "ambiguity|environment|test_quality",
  "subtype": "short subtype label or ABA-style code",
  "severity": 1,
  "claim": "one-sentence defect claim",
  "why_it_matters": "how this can change task outcome or benchmark interpretation",
  "evidence": [
    {"path": "string", "note": "what this evidence proves"}
  ],
  "calibration": "why this is severity 1 or 2 under the ABA rubric",
  "suggested_fix": "smallest concrete task/eval repair"
}
```

Use `inline:<field>` paths for evidence that lives only inside the JSON record, such as `inline:instruction_text`.

## Gate Consistency

- `PASS` requires deterministic QA pass, at least one judge pass, no missing evidence, and zero severity 1 or 2 findings.
- `REVIEW` is for incomplete evidence, low confidence, judge disagreement, or only severity 1 findings.
- `FAIL` is for any severity 2 finding, failed deterministic QA that affects validity, missing required artifacts, or exploitable/misaligned evaluation.
- `insufficient_evidence` requires non-empty `missing_evidence` and cannot have `final_gate` set to `PASS`.
- `agent_error` means the audit machinery failed, not that the benchmarked agent made a task mistake.

## Minimal Markdown Report

Use this report order:

```markdown
# Task Audit: <task_id>

Final gate: FAIL
Confidence: high

## Findings
...

## Deterministic QA
...

## Evidence Read
...

## Missing or Blocked Evidence
...
```
