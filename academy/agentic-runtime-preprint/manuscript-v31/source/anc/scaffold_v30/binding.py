"""Pure reference decisions for a single already-admitted node. No network I/O."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Contract:
    tenant: str
    operation: str
    payload_hash: str
    min_slots: int
    zone: str
    region: str
    lease_epoch: int
    code_digest: str
    model_profile: tuple
    tool_route: tuple


@dataclass(frozen=True)
class Observation:
    instance: str
    free_slots: int
    zone: str
    region: str
    lease_epoch: int
    valid_until: int
    loaded_digest: str
    model_profile: tuple
    tool_route: tuple


def bind(contract, observed, now):
    """Facts are trusted, measured at dispatch and valid at that instant."""
    for matches, reason in (
        (observed.zone == contract.zone, "isolation"),
        (observed.region == contract.region, "locality"),
        (observed.lease_epoch == contract.lease_epoch, "lease"),
        (now < observed.valid_until, "expiry"),
        (observed.loaded_digest == contract.code_digest, "artifact"),
        (observed.model_profile == contract.model_profile, "model"),
        (observed.tool_route == contract.tool_route, "authority"),
    ):
        if not matches:
            return "reject:" + reason
    if observed.free_slots < contract.min_slots:
        return "defer"
    return "bind"


@dataclass(frozen=True)
class EffectKey:
    tenant: str
    operation: str
    payload_hash: str
    request_id: str


def after_timeout(original_key, recovery_key, bound, receipt, dedup_live):
    """Receipt is an authoritative, key-matched status obtained by the caller.
    dedup_live means the route atomically deduplicates this key and payload
    across all candidate replicas for the entire retry horizon.
    """
    if original_key != recovery_key:
        return "hold"
    if receipt == "committed":
        return "return-receipt"
    if bound != "bind":
        return "hold"
    if receipt == "terminal-no-commit":
        return "retry-same-key"
    if receipt == "unknown" and dedup_live:
        return "retry-same-key"
    return "hold"
