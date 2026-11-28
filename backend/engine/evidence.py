"""Compare sample observations with declarations without changing benchmark topology."""

from collections import defaultdict
from collections.abc import Iterable, Mapping
from dataclasses import dataclass

from backend.schemas import Dependency

EVIDENCE_TIER = {None: 0, "Inferred": 1, "Observed": 2, "Confirmed": 3}
EVIDENCE_LABEL = {0: "UNKNOWN", 1: "WEAK", 2: "MEDIUM", 3: "STRONG"}


@dataclass(frozen=True)
class EvidenceAssessment:
    tier: int
    strength: str
    reason: str
    freshness_status: str = "unknown_no_as_of"
    conflict_status: str = "not_assessed"


def assess_edge_evidence(edge: Dependency) -> EvidenceAssessment:
    """Grade source support only; do not convert it into failure probability."""
    tier = EVIDENCE_TIER[edge.evidence]
    reasons = [f"{edge.edge_id}: {edge.evidence or 'missing'} evidence, {edge.origin} origin"]
    if not edge.source_ids:
        tier = 0
        reasons.append("no source row")
    else:
        reasons.append("source rows: " + ", ".join(sorted(edge.source_ids)))
        if edge.origin == "telemetry" and tier > 2:
            tier = 2
            reasons.append("telemetry alone does not confirm hard coupling")
    reasons.append("freshness unknown without dataset as-of; conflicts not assessed")
    return EvidenceAssessment(tier=tier, strength=EVIDENCE_LABEL[tier], reason="; ".join(reasons))


def assess_path_evidence(path: tuple[str, ...], edges: Mapping[str, Dependency]) -> EvidenceAssessment:
    if not path:
        return EvidenceAssessment(tier=0, strength="UNKNOWN", reason="No dependency edge on path")
    weakest = min((assess_edge_evidence(edges[edge_id]) for edge_id in path),
                  key=lambda item: (item.tier, item.reason))
    return weakest


def evidence_gaps(components: set[str], dependencies: Iterable[Dependency],
                  telemetry: Iterable[Mapping]) -> dict:
    declared: dict[tuple[str, str], list[str]] = defaultdict(list)
    for edge in dependencies:
        declared[(edge.provider_id, edge.consumer_id)].append(edge.edge_id)
    observed: dict[tuple[str, str], list[str]] = defaultdict(list)
    unresolved = []
    for row in telemetry:
        provider, consumer = row["provider_id"], row["consumer_id"]
        if provider not in components or consumer not in components:
            unresolved.append(row["source_id"])
        else:
            observed[(provider, consumer)].append(row["source_id"])
    undeclared = [{"provider_id": provider, "consumer_id": consumer, "source_ids": tuple(sorted(sources))}
                  for (provider, consumer), sources in sorted(observed.items()) if (provider, consumer) not in declared]
    unseen = [{"provider_id": provider, "consumer_id": consumer, "edge_ids": tuple(sorted(edges))}
              for (provider, consumer), edges in sorted(declared.items()) if (provider, consumer) not in observed]
    return {"observed_undeclared": undeclared, "declared_not_seen_in_sample": unseen,
            "unresolved_source_ids": tuple(sorted(unresolved)),
            "counts": {"observed_pairs": len(observed), "declared_pairs": len(declared),
                       "observed_undeclared": len(undeclared), "declared_not_seen_in_sample": len(unseen),
                       "unresolved_rows": len(unresolved)},
            "interpretation": "Telemetry is a sample without contract type. These are review candidates only; no benchmark edges or evidence grades were changed. Not seen does not mean absent."}
