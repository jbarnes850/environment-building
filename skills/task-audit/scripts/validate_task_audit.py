#!/usr/bin/env python3
"""Validate task-audit JSON records and optionally evidence paths."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path
from typing import Any


CATEGORIES = {"ambiguity", "environment", "test_quality"}
CATEGORY_ALIASES = {
    "ambiguity_underspecification": "ambiguity",
    "environment_conflict": "environment",
    "tests": "test_quality",
}
AUDIT_MODES = {"static", "trajectory"}
TASK_STATUSES = {"passed", "failed", "unscored", "unknown"}
FINAL_GATES = {"PASS", "REVIEW", "FAIL"}
JUDGMENTS = {"audit_complete", "insufficient_evidence", "agent_error"}
CONFIDENCE = {"low", "medium", "high"}
QA_RESULTS = {"pass", "fail", "blocked"}
ARTIFACT_ROLES = {
    "instruction",
    "reference",
    "test",
    "environment",
    "trajectory",
    "prediction",
    "metrics",
    "output",
    "notes",
    "other",
}


class ValidationError(Exception):
    pass


def require_mapping(value: Any, label: str) -> dict[str, Any]:
    if not isinstance(value, dict):
        raise ValidationError(f"{label} must be an object")
    return value


def require_string(value: Any, label: str, *, allow_empty: bool = False) -> str:
    if not isinstance(value, str):
        raise ValidationError(f"{label} must be a string")
    if not allow_empty and not value.strip():
        raise ValidationError(f"{label} must be non-empty")
    return value


def require_string_list(value: Any, label: str) -> list[str]:
    if not isinstance(value, list):
        raise ValidationError(f"{label} must be a list")
    out: list[str] = []
    for index, item in enumerate(value):
        out.append(require_string(item, f"{label}[{index}]"))
    return out


def require_enum(value: Any, label: str, allowed: set[str]) -> str:
    text = require_string(value, label)
    if text not in allowed:
        raise ValidationError(f"{label} must be one of {sorted(allowed)}, got {text!r}")
    return text


def validate_record(record: dict[str, Any]) -> list[str]:
    errors: list[str] = []

    def collect(fn) -> Any:
        try:
            return fn()
        except ValidationError as exc:
            errors.append(str(exc))
            return None

    task_id = collect(lambda: require_string(record.get("task_id"), "task_id"))
    collect(lambda: require_string(record.get("benchmark_name"), "benchmark_name"))
    audit_mode = collect(lambda: require_enum(record.get("audit_mode"), "audit_mode", AUDIT_MODES))
    task_status = collect(lambda: require_enum(record.get("task_status"), "task_status", TASK_STATUSES))
    final_gate = collect(lambda: require_enum(record.get("final_gate"), "final_gate", FINAL_GATES))
    judgment = collect(lambda: require_enum(record.get("overall_judgment"), "overall_judgment", JUDGMENTS))
    collect(lambda: require_enum(record.get("confidence"), "confidence", CONFIDENCE))
    collect(lambda: require_string(record.get("summary"), "summary"))
    selected_eval_ids = collect(lambda: require_string_list(record.get("selected_eval_ids", []), "selected_eval_ids"))
    missing_evidence = collect(lambda: require_string_list(record.get("missing_evidence", []), "missing_evidence"))

    artifacts = record.get("artifacts_read", [])
    if not isinstance(artifacts, list):
        errors.append("artifacts_read must be a list")
    else:
        for index, artifact in enumerate(artifacts):
            item = collect(lambda artifact=artifact, index=index: require_mapping(artifact, f"artifacts_read[{index}]"))
            if item is None:
                continue
            collect(lambda item=item, index=index: require_string(item.get("path"), f"artifacts_read[{index}].path"))
            collect(lambda item=item, index=index: require_enum(item.get("role"), f"artifacts_read[{index}].role", ARTIFACT_ROLES))

    qa_checks = record.get("deterministic_qa", [])
    if not isinstance(qa_checks, list):
        errors.append("deterministic_qa must be a list")
    else:
        for index, check in enumerate(qa_checks):
            item = collect(lambda check=check, index=index: require_mapping(check, f"deterministic_qa[{index}]"))
            if item is None:
                continue
            collect(lambda item=item, index=index: require_string(item.get("check"), f"deterministic_qa[{index}].check"))
            command = item.get("command")
            if command is not None:
                collect(lambda command=command, index=index: require_string(command, f"deterministic_qa[{index}].command"))
            collect(lambda item=item, index=index: require_enum(item.get("result"), f"deterministic_qa[{index}].result", QA_RESULTS))
            collect(lambda item=item, index=index: require_string(item.get("evidence"), f"deterministic_qa[{index}].evidence"))

    judge_passes = record.get("judge_passes", [])
    if not isinstance(judge_passes, list):
        errors.append("judge_passes must be a list")
    else:
        for index, judge in enumerate(judge_passes):
            item = collect(lambda judge=judge, index=index: require_mapping(judge, f"judge_passes[{index}]"))
            if item is None:
                continue
            collect(lambda item=item, index=index: require_string(item.get("judge_id"), f"judge_passes[{index}].judge_id"))
            collect(lambda item=item, index=index: require_enum(item.get("verdict"), f"judge_passes[{index}].verdict", FINAL_GATES))
            collect(lambda item=item, index=index: require_enum(item.get("confidence"), f"judge_passes[{index}].confidence", CONFIDENCE))
            collect(lambda item=item, index=index: require_string(item.get("notes"), f"judge_passes[{index}].notes"))

    findings = record.get("findings", [])
    if not isinstance(findings, list):
        errors.append("findings must be a list")
        findings = []
    max_severity = 0
    for index, finding in enumerate(findings):
        item = collect(lambda finding=finding, index=index: require_mapping(finding, f"findings[{index}]"))
        if item is None:
            continue
        collect(lambda item=item, index=index: require_string(item.get("finding_id"), f"findings[{index}].finding_id"))
        category = collect(lambda item=item, index=index: require_string(item.get("category"), f"findings[{index}].category"))
        if category is not None:
            canonical = CATEGORY_ALIASES.get(category, category)
            if canonical not in CATEGORIES:
                errors.append(f"findings[{index}].category must be one of {sorted(CATEGORIES)}, got {category!r}")
        collect(lambda item=item, index=index: require_string(item.get("subtype"), f"findings[{index}].subtype"))
        severity = item.get("severity")
        if not isinstance(severity, int) or isinstance(severity, bool) or severity not in {0, 1, 2}:
            errors.append(f"findings[{index}].severity must be integer 0, 1, or 2")
        else:
            max_severity = max(max_severity, severity)
        for key in ("claim", "why_it_matters", "calibration", "suggested_fix"):
            collect(lambda item=item, key=key, index=index: require_string(item.get(key), f"findings[{index}].{key}"))
        evidence = item.get("evidence")
        if not isinstance(evidence, list) or not evidence:
            errors.append(f"findings[{index}].evidence must be a non-empty list")
        else:
            for evidence_index, ref in enumerate(evidence):
                ref_item = collect(
                    lambda ref=ref, index=index, evidence_index=evidence_index: require_mapping(
                        ref,
                        f"findings[{index}].evidence[{evidence_index}]",
                    )
                )
                if ref_item is None:
                    continue
                collect(
                    lambda ref_item=ref_item, index=index, evidence_index=evidence_index: require_string(
                        ref_item.get("path"),
                        f"findings[{index}].evidence[{evidence_index}].path",
                    )
                )
                collect(
                    lambda ref_item=ref_item, index=index, evidence_index=evidence_index: require_string(
                        ref_item.get("note"),
                        f"findings[{index}].evidence[{evidence_index}].note",
                    )
                )

    if audit_mode == "trajectory" and task_status != "unscored" and selected_eval_ids == []:
        errors.append("trajectory audits for scored tasks require selected_eval_ids")
    if judgment == "insufficient_evidence" and missing_evidence == []:
        errors.append("insufficient_evidence requires non-empty missing_evidence")
    if final_gate == "PASS" and missing_evidence:
        errors.append("PASS cannot have missing_evidence")
    if final_gate == "PASS" and max_severity > 0:
        errors.append("PASS cannot have severity 1 or 2 findings")
    if final_gate == "PASS" and not judge_passes:
        errors.append("PASS requires at least one judge_pass")
    if final_gate == "FAIL" and max_severity == 0:
        failed_qa = any(isinstance(item, dict) and item.get("result") == "fail" for item in qa_checks)
        if not failed_qa and judgment != "agent_error":
            errors.append("FAIL requires severity 2 findings, failed deterministic QA, or agent_error")

    if task_id:
        seen_ids: set[str] = set()
        for index, finding in enumerate(findings):
            if not isinstance(finding, dict):
                continue
            finding_id = finding.get("finding_id")
            if isinstance(finding_id, str) and finding_id:
                if finding_id in seen_ids:
                    errors.append(f"duplicate finding_id: {finding_id}")
                seen_ids.add(finding_id)

    return errors


def iter_evidence_paths(record: dict[str, Any]) -> list[str]:
    paths: list[str] = []
    for artifact in record.get("artifacts_read", []):
        if isinstance(artifact, dict) and isinstance(artifact.get("path"), str):
            paths.append(artifact["path"])
    for finding in record.get("findings", []):
        if not isinstance(finding, dict):
            continue
        for ref in finding.get("evidence", []):
            if isinstance(ref, dict) and isinstance(ref.get("path"), str):
                paths.append(ref["path"])
    return paths


def validate_paths(record: dict[str, Any], artifact_root: Path | None) -> list[str]:
    errors: list[str] = []
    for raw_path in iter_evidence_paths(record):
        if raw_path.startswith("inline:"):
            continue
        path = Path(raw_path).expanduser()
        if not path.is_absolute() and artifact_root is not None:
            path = artifact_root / path
        if not path.exists():
            errors.append(f"evidence path does not exist: {raw_path}")
        elif not path.is_file() and not path.is_dir():
            errors.append(f"evidence path is neither file nor directory: {raw_path}")
    return errors


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("record", help="Path to task_audit_record.json")
    parser.add_argument("--check-paths", action="store_true", help="Check evidence paths exist")
    parser.add_argument("--artifact-root", help="Base directory for relative evidence paths")
    args = parser.parse_args()

    record_path = Path(args.record).expanduser().resolve()
    try:
        record = json.loads(record_path.read_text())
    except Exception as exc:
        print(f"ERROR: failed to read JSON: {exc}", file=sys.stderr)
        return 2

    if not isinstance(record, dict):
        print("ERROR: top-level JSON must be an object", file=sys.stderr)
        return 2

    errors = validate_record(record)
    if args.check_paths:
        root = Path(args.artifact_root).expanduser().resolve() if args.artifact_root else record_path.parent
        errors.extend(validate_paths(record, root))

    if errors:
        for error in errors:
            print(f"ERROR: {error}", file=sys.stderr)
        return 1

    print(f"OK: {record_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
