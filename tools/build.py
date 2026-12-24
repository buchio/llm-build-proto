#!/usr/bin/env python3
"""Minimal deterministic Layer 2 (Lockfile/Hash) & Layer 4 (Verification) driver.

Standard-library only. Zero external dependencies.
Commands:
  plan   [--target go|python|all]              Show HIT / MISS / DIRTY status per unit
  verify [--target go|python|all]              Run Layer 4 native checks + shared conformance tests
  lock   --target <t> --mode <clean|patch> --executor <id> [--units u1,u2]
                                               Verify via Layer 4 first; update build.lock.json only on pass
"""

from __future__ import annotations

import argparse
import hashlib
import json
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
TARGETS_DIR = ROOT / "targets"


def sha256_bytes(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def sha256_file(path: Path) -> str | None:
    if not path.is_file():
        return None
    return sha256_bytes(path.read_bytes())


def canonical_hash(obj: Any) -> str:
    encoded = json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    return sha256_bytes(encoded)


def discover_targets(selected: str) -> list[str]:
    if selected != "all":
        plan_path = TARGETS_DIR / selected / "plan.json"
        if not plan_path.is_file():
            sys.exit(f"ERROR: target plan not found: {plan_path}")
        return [selected]
    targets = sorted(p.parent.name for p in TARGETS_DIR.glob("*/plan.json"))
    if not targets:
        sys.exit("ERROR: no targets found under targets/*/plan.json")
    return targets


def load_plan(target: str) -> dict[str, Any]:
    return json.loads((TARGETS_DIR / target / "plan.json").read_text(encoding="utf-8"))


def lock_path(target: str) -> Path:
    return TARGETS_DIR / target / "build.lock.json"


def load_lock(target: str) -> dict[str, Any]:
    lp = lock_path(target)
    if not lp.is_file():
        return {"target": target, "units": {}}
    return json.loads(lp.read_text(encoding="utf-8"))


def compute_unit_hashes(plan: dict[str, Any], unit: dict[str, Any]) -> dict[str, Any]:
    units_by_id = {u["id"]: u for u in plan["units"]}

    spec_hashes = {p: sha256_file(ROOT / p) for p in sorted(unit["specs"])}
    dep_spec_paths: set[str] = set()
    for dep_id in unit.get("depends_on", []):
        dep_unit = units_by_id[dep_id]
        dep_spec_paths.update(dep_unit["specs"])
    dep_spec_hashes = {p: sha256_file(ROOT / p) for p in sorted(dep_spec_paths)}

    profile_path = plan["profile"]
    profile_hash = sha256_file(ROOT / profile_path)

    components = {
        "specs": canonical_hash(spec_hashes),
        "dep_specs": canonical_hash(dep_spec_hashes),
        "profile": profile_hash,
        "plan": canonical_hash(
            {
                "target": plan["target"],
                "target_version": plan["target_version"],
                "toolchain": plan["toolchain"],
                "unit": unit,
            }
        ),
    }
    input_hash = canonical_hash(components)

    output_files = {p: sha256_file(ROOT / p) for p in sorted(unit["outputs"])}
    missing_outputs = [p for p, h in output_files.items() if h is None]
    output_hash = None if missing_outputs else canonical_hash(output_files)

    return {
        "input_hash": input_hash,
        "input_components": components,
        "output_hash": output_hash,
        "missing_outputs": missing_outputs,
    }


def evaluate_unit(plan: dict[str, Any], lock: dict[str, Any], unit: dict[str, Any]) -> dict[str, Any]:
    h = compute_unit_hashes(plan, unit)
    entry = lock.get("units", {}).get(unit["id"])

    if entry is None:
        status, reasons = "MISS", ["unbuilt"]
    elif h["missing_outputs"]:
        status, reasons = "MISS", [f"missing output ({len(h['missing_outputs'])})"]
    elif h["input_hash"] != entry.get("input_hash"):
        reasons = []
        old_c = entry.get("input_components", {})
        for key in ("specs", "dep_specs", "profile", "plan"):
            if h["input_components"].get(key) != old_c.get(key):
                reasons.append(f"{key} changed")
        status = "MISS"
        if not reasons:
            reasons = ["input changed"]
    elif h["output_hash"] != entry.get("output_hash"):
        status, reasons = "DIRTY", ["manual edit detected (output hash mismatch)"]
    elif not entry.get("verified"):
        status, reasons = "MISS", ["unverified"]
    else:
        status, reasons = "HIT", ["cached"]

    return {
        "id": unit["id"],
        "status": status,
        "reasons": reasons,
        "hashes": h,
        "locked": entry,
    }


def cmd_plan(target_arg: str) -> int:
    targets = discover_targets(target_arg)
    any_work = False
    for target in targets:
        plan = load_plan(target)
        lock = load_lock(target)
        print(f"=== Target: {target} (v{plan['target_version']}, default_mode={plan['default_regen_mode']}) ===")
        for unit in plan["units"]:
            res = evaluate_unit(plan, lock, unit)
            if res["status"] != "HIT":
                any_work = True
            mode_info = ""
            if res["locked"]:
                mode_info = f" [last={res['locked'].get('regen_mode')}, exec={res['locked'].get('executor')}]"
            print(f"  [{res['status']:5}] {res['id']:<8} -> {', '.join(res['reasons'])}{mode_info}")
    return 0 if not any_work else 2


def run_conformance(target: str, plan: dict[str, Any]) -> tuple[bool, int, int]:
    verify_cfg = plan["verify"]
    cases_path = ROOT / verify_cfg["conformance_cases"]
    cases = json.loads(cases_path.read_text(encoding="utf-8"))
    base_cmd = [str(ROOT / c) if i == 0 and (ROOT / c).exists() else c for i, c in enumerate(verify_cfg["conformance_cmd"])]
    # Also resolve script path arguments relative to ROOT if they exist under ROOT
    resolved_cmd: list[str] = []
    for tok in base_cmd:
        cand = ROOT / tok
        resolved_cmd.append(str(cand) if cand.exists() and not Path(tok).is_absolute() else tok)

    passed = 0
    failed = 0
    for case in cases:
        proc = subprocess.run(
            resolved_cmd + case["args"],
            cwd=ROOT,
            capture_output=True,
            text=True,
            timeout=10,
        )
        ok = True
        errs = []
        if proc.returncode != case["exit_code"]:
            ok = False
            errs.append(f"exit_code={proc.returncode}, expected={case['exit_code']}")
        if "stdout" in case:
            actual_out = proc.stdout.strip()
            if actual_out != case["stdout"]:
                ok = False
                errs.append(f"stdout={actual_out!r}, expected={case['stdout']!r}")
        if "stderr_contains" in case:
            if case["stderr_contains"] not in proc.stderr.lower():
                ok = False
                errs.append(f"stderr={proc.stderr.strip()!r}, expected substring={case['stderr_contains']!r}")
        if case["exit_code"] != 0 and proc.stdout.strip() != "":
            ok = False
            errs.append(f"expected empty stdout on error, got {proc.stdout!r}")

        if ok:
            passed += 1
        else:
            failed += 1
            print(f"    FAIL [{case['id']}]: {'; '.join(errs)}")
    return failed == 0, passed, len(cases)


def verify_target(target: str) -> bool:
    plan = load_plan(target)
    verify_cfg = plan["verify"]
    print(f"=== Verify Layer 4: {target} ===")

    if verify_cfg.get("prepare_cmd"):
        prep_cwd = ROOT / verify_cfg.get("prepare_cwd", ".")
        proc = subprocess.run(verify_cfg["prepare_cmd"], cwd=prep_cwd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"  [FAIL] prepare: {' '.join(verify_cfg['prepare_cmd'])}")
            print(proc.stdout + proc.stderr)
            return False
        print(f"  [PASS] prepare ({' '.join(verify_cfg['prepare_cmd'])})")

    for check in verify_cfg.get("native_checks", []):
        chk_cwd = ROOT / check.get("cwd", ".")
        proc = subprocess.run(check["cmd"], cwd=chk_cwd, capture_output=True, text=True)
        if proc.returncode != 0:
            print(f"  [FAIL] {check['name']}")
            print(proc.stdout + proc.stderr)
            return False
        print(f"  [PASS] {check['name']}")

    ok, passed, total = run_conformance(target, plan)
    if not ok:
        print(f"  [FAIL] conformance ({passed}/{total} passed)")
        return False
    print(f"  [PASS] conformance ({passed}/{total} passed)")
    return True


def cmd_verify(target_arg: str) -> int:
    targets = discover_targets(target_arg)
    all_ok = True
    for target in targets:
        if not verify_target(target):
            all_ok = False
    return 0 if all_ok else 1


def cmd_lock(target: str, mode: str, executor: str, units_arg: str | None) -> int:
    plan = load_plan(target)
    if not verify_target(target):
        print(f"ERROR: Layer 4 verification failed for {target}; build.lock.json NOT updated.")
        return 1

    lock = load_lock(target)
    lock.setdefault("units", {})
    lock["target"] = target
    lock["target_version"] = plan["target_version"]
    lock["updated_at"] = datetime.now(timezone.utc).isoformat()

    selected_ids = None
    if units_arg:
        selected_ids = {u.strip() for u in units_arg.split(",") if u.strip()}

    now = datetime.now(timezone.utc).isoformat()
    updated = []
    for unit in plan["units"]:
        uid = unit["id"]
        eval_res = evaluate_unit(plan, lock, unit)
        should_update = (selected_ids is None and eval_res["status"] != "HIT") or (
            selected_ids is not None and uid in selected_ids
        )
        if not should_update:
            continue
        h = eval_res["hashes"]
        if h["missing_outputs"]:
            print(f"ERROR: missing outputs for unit {uid}: {h['missing_outputs']}")
            return 1
        lock["units"][uid] = {
            "input_hash": h["input_hash"],
            "input_components": h["input_components"],
            "output_hash": h["output_hash"],
            "regen_mode": mode,
            "executor": executor,
            "verified": True,
            "verified_at": now,
        }
        updated.append(uid)

    lock_path(target).write_text(json.dumps(lock, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"Updated {lock_path(target).relative_to(ROOT)} for units: {updated or ['(none - already clean)']}")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="Minimal Layer 2/4 driver for llm-build-proto")
    sub = parser.add_subparsers(dest="cmd", required=True)

    p_plan = sub.add_parser("plan", help="Compute deterministic hashes and show HIT/MISS/DIRTY per unit")
    p_plan.add_argument("--target", default="all")

    p_verify = sub.add_parser("verify", help="Run Layer 4 native checks + shared conformance tests")
    p_verify.add_argument("--target", default="all")

    p_lock = sub.add_parser("lock", help="Verify via Layer 4 and update build.lock.json")
    p_lock.add_argument("--target", required=True)
    p_lock.add_argument("--mode", choices=("clean", "patch"), required=True)
    p_lock.add_argument("--executor", required=True)
    p_lock.add_argument("--units", default=None, help="Comma-separated unit IDs (default: all non-HIT units)")

    args = parser.parse_args()
    if args.cmd == "plan":
        return cmd_plan(args.target)
    if args.cmd == "verify":
        return cmd_verify(args.target)
    if args.cmd == "lock":
        return cmd_lock(args.target, args.mode, args.executor, args.units)
    return 1


if __name__ == "__main__":
    raise SystemExit(main())
