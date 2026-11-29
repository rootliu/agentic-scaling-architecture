"""Run with Python 3.8+ using only the standard library."""
import json
from dataclasses import replace
from itertools import product

from binding import Contract, EffectKey, Observation, after_timeout, bind

profile = ("model@7", "tokenizer@2", "template@3", "decoding@1", "precision@1")
route = ("ledger.example", "tenant-A:append")
contract = Contract("A", "append", "payload-7", 2, "isolated", "east", 6,
                    "image+code-4", profile, route)
ready = Observation("worker-1", 2, "isolated", "east", 6, 100,
                    "image+code-4", profile, route)
# Each mutation falsifies one obligation. Expected classes depend only on the
# injected fault labels, independently of the inspected implementation result.
faults = [
    ("capacity", "free_slots", 1),
    ("isolation", "zone", "shared"),
    ("locality", "region", "west"),
    ("lease", "lease_epoch", 5),
    ("expiry", "valid_until", 90),
    ("artifact", "loaded_digest", "cached-code-3"),
    ("model", "model_profile", (*profile[:1], "tokenizer@1", *profile[2:])),
    ("authority", "tool_route", ("other.example", route[1])),
]


def check():
    counts = dict(bind=0, defer=0, reject=0)
    for bits in product((False, True), repeat=len(faults)):
        selected = [fault for bit, fault in zip(bits, faults) if bit]
        changed = {field: value for _, field, value in selected}
        expected = "reject" if any(bits[1:]) else ("defer" if bits[0] else "bind")
        actual = bind(contract, replace(ready, **changed), now=90)
        assert actual.split(":")[0] == expected, (selected, actual, expected)
        if len(selected) == 1 and expected == "reject":
            assert actual == "reject:" + selected[0][0], actual
        counts[expected] += 1
    assert bind(contract, replace(ready, instance="worker-2", free_slots=4), 90) == "bind"
    key = EffectKey(contract.tenant, contract.operation, contract.payload_hash, "request-42")
    cases = [
        ("committed", key, "bind", "committed", False, "return-receipt"),
        ("committed-after-expiry", key, "reject:expiry", "committed", False, "return-receipt"),
        ("terminal-no-commit", key, "bind", "terminal-no-commit", False, "retry-same-key"),
        ("uncertain-no-dedup", key, "bind", "unknown", False, "hold"),
        ("uncertain-live-dedup", key, "bind", "unknown", True, "retry-same-key"),
        ("stale-before-retry", key, "reject:expiry", "unknown", True, "hold"),
        ("busy-before-retry", key, "defer", "terminal-no-commit", True, "hold"),
        ("wrong-tenant", replace(key, tenant="B"), "bind", "committed", True, "hold"),
        ("changed-payload", replace(key, payload_hash="new"), "bind", "unknown", True, "hold"),
        ("changed-request", replace(key, request_id="new"), "bind", "unknown", True, "hold"),
    ]
    for name, recovery, bound, status, dedup, expected in cases:
        actual = after_timeout(key, recovery, bound, status, dedup)
        assert actual == expected, (name, actual, expected)
    return {"binding_vectors": sum(counts.values()), "outcomes": counts,
            "compatible_replica_controls": 1, "timeout_cases": len(cases)}


if __name__ == "__main__":
    print(json.dumps(check(), indent=2, sort_keys=True))
