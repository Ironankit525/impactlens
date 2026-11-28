"""Compare sample observations with declarations without changing benchmark topology."""

from collections import defaultdict
from collections.abc import Iterable, Mapping

from backend.schemas import Dependency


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
