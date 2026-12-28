"""Read-only replay of the v29 masks and five lifecycle scenarios."""
import csv
import json
import sys
from collections import Counter
from dataclasses import replace
from hashlib import sha256
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "artifact_v29"
sys.path.insert(0, str(ROOT))
from evaluate import FAULTS
from ir_contract import Registry, Rejected, fixture

# Retrospective pins from the archived summary. They cannot establish chronology.
PINS = {
    "evaluate.py": "b06169c048f5910f7955f5444bb135b77902aa10ae220b686ffe5da2ee4038b7",
    "ir_contract.py": "892d3a8df65b89bf92a283bb2ff93073ffef58e668aedd08b0bb1372e574ef26",
}
REASONS = {
    "source_digest": "SOURCE_CHANGED", "theme_version": "THEME_CHANGED",
    "principal": "UNAUTHORIZED", "domain": "WRONG_DOMAIN", "period": "STALE",
    "unit": "SEMANTIC_MISMATCH", "rationale_id": "UNAPPROVED_RATIONALE",
    "relation": "RELATION_MISMATCH", "operation": "OPERATION_DENIED",
    "max_bytes": "BUDGET_EXCEEDED",
}
SIZE = 1 << len(REASONS)


def check_snapshot():
    archive = json.loads((ROOT / "results/summary.json").read_text())
    actual = {name: sha256((ROOT / name).read_bytes()).hexdigest() for name in PINS}
    if actual != PINS or archive["sha256"] != PINS or list(REASONS) != [k for k, _ in FAULTS]:
        raise ValueError("Snapshot or mutation order changed")
    return archive


def load_rows():
    with (ROOT / "results/fault-cases.csv").open(newline="") as f:
        return list(csv.DictReader(f))


def census(rows):
    archive = check_snapshot()
    ids = [int(r["mask"]) for r in rows]
    if len(ids) != SIZE or set(ids) != set(range(SIZE)):
        raise ValueError("Missing, duplicate or out-of-domain mask")
    occurrences, emitted, multiplicity = Counter(), Counter(), Counter()
    for mask, row in zip(ids, rows):
        source, base = fixture()
        changes = {k: v for i, (k, v) in enumerate(FAULTS) if mask & (1 << i)}
        registry = Registry(source)
        code = "OK"
        try:
            ticket = registry.prepare(replace(base, **changes), 10)
            envelope = registry.execute(ticket, 10)
            if envelope["digest"] != base.source_digest or envelope["bytes"] != source.content.decode():
                raise ValueError("Read mismatched source")
        except Rejected as exc:
            code = exc.code
        expected = REASONS[next(iter(changes))] if changes else "OK"
        if code != expected or row != {
            "mask": str(mask), "faults": ";".join(changes), "code": code,
            "accepted": str(int(code == "OK")), "expected": str(int(mask == 0)), "agrees": "1",
        }:
            raise ValueError(f"Gate or archived row disagrees at mask {mask}")
        multiplicity[len(changes)] += 1
        occurrences.update(changes.keys())
        emitted[code] += 1
    totals = dict(cases=len(rows), accepted=emitted["OK"], rejected=len(rows) - emitted["OK"],
                  fault_dimensions=len(REASONS), oracle_disagreements=0)
    if any(archive[k] != v for k, v in totals.items()):
        raise ValueError("Archived summary disagrees with replay")
    return {
        **totals, "single_fault_cases": multiplicity[1],
        "multiple_fault_cases": sum(v for k, v in multiplicity.items() if k > 1),
        "injected_occurrences": occurrences.total(),
        "first_reasons": totals["rejected"],
        "occurrences_not_named": occurrences.total() - totals["rejected"],
        "by_dimension": {k: {"injected": occurrences[k], "reason": v, "first": emitted[v]}
                         for k, v in REASONS.items()},
    }


def lifecycle():
    # Old ticket and fresh request see the same post-change registry state.
    records = []
    for label, changes, start, end in [
        ("unchanged", {}, 10, 10),
        ("extended_validity", {"expires": 200}, 10, 10),
        ("revoked", {"owners": frozenset()}, 10, 10),
        ("replaced_bytes", {"content": b"revenue=900"}, 10, 10),
        ("expired", {}, 99, 100),
    ]:
        source, contract = fixture()
        registry = Registry(source)
        old = registry.prepare(contract, start)
        before = registry.execute(old, start)
        if changes:
            registry.update(**changes)
        try:
            registry.execute(old, end)
            old_result = "OK"
        except Rejected as exc:
            old_result = exc.code
        try:
            fresh = registry.prepare(contract, end)
            after = registry.execute(fresh, end)
            new_result = "OK"
        except Rejected as exc:
            after, new_result = None, exc.code
        # No claim about an unobserved projection when the fresh read is denied.
        fields = ("source", "version", "digest", "bytes", "unit", "period", "operation")
        same = None if after is None else all(before[k] == after[k] for k in fields)
        records.append(dict(
            case=label, old_epoch=old.epoch, current_epoch=registry.epoch,
            old_ticket=old_result, fresh_request=new_result, same_read_projection=same,
            ticket_action=("withdraw_or_withhold" if after is None else
                           "keep" if old.epoch == fresh.epoch else "reissue"),
            projection_action="keep" if same else "withdraw_or_withhold",
        ))
    return records


def audit():
    return {
        "scope": "v29 single sales snapshot, fixed read contract at t=10, ten binary mutations",
        "snapshot_sha256": PINS, "universe": "one mask per integer in [0,1024)",
        "authority": "fixture authors, retrospective replay, no independent production inventory",
        "exclusions": ["all other fixtures and mutation values"], "unresolved_masks": [],
        "masks": census(load_rows()), "lifecycle": lifecycle(),
        "unmeasured": ["report support and release", "index coverage", "repair", "scaling"],
    }


if __name__ == "__main__":
    print(json.dumps(audit(), indent=2))
