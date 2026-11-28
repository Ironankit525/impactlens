"""Deterministic, source-grounded explanations for the illustrative policy."""

from __future__ import annotations

from dataclasses import dataclass
from typing import TYPE_CHECKING

from backend.engine.evidence import assess_edge_evidence
from backend.schemas import Change, Dependency

if TYPE_CHECKING:
    from backend.engine.analyse import ExploratoryImpact


@dataclass(frozen=True)
class Explanation:
    text: str
    rule_ids: tuple[str, ...]
    recommended_action: str


def explain_impact(root: str, change: Change, impact: ExploratoryImpact,
                   edges: dict[str, Dependency]) -> Explanation:
    """Describe witnesses and the next check without implying an outage forecast."""
    possible = impact.possible_edge_path
    known = impact.known_edge_path
    uncertain = impact.uncertain_edge_path
    weakest = min(possible, key=lambda edge_id: (assess_edge_evidence(edges[edge_id]).tier,
                                                possible.index(edge_id)))
    source_text = ", ".join(impact.source_ids) or "no source rows"
    parts = [(f"Possible {impact.possible_risk} exposure from {root} to {impact.component_id} "
              f"via {', '.join(possible)} (ILL-01/03/04)."),
             f"Known-path consequence: {impact.known_risk or 'none established'}."]
    if known and known != possible:
        parts.append(f"Known witness: {', '.join(known)}.")
    if impact.shortest_edge_path != possible:
        parts.append(f"Shortest admitted path: {', '.join(impact.shortest_edge_path)}; "
                     "the strongest path differs.")
    uncertain_cause = None
    if uncertain:
        first_edge = edges[uncertain[0]]
        if change.type == "incompatible" and first_edge.contract_key is None:
            uncertain_cause = ("missing first-hop contract scope", first_edge.edge_id)
        else:
            unknown_edge = next((edges[edge_id] for edge_id in uncertain
                                 if edges[edge_id].dependency_kind == "unknown"), None)
            if unknown_edge:
                uncertain_cause = ("unknown coupling", unknown_edge.edge_id)
        parts.append(f"Uncertain witness: {', '.join(uncertain)}"
                     + (f" ({uncertain_cause[0]} at {uncertain_cause[1]})." if uncertain_cause else "."))
    parts.append(f"Weakest evidence on the possible witness: {weakest} = "
                 f"{impact.evidence_strength}; source rows: {source_text} (ILL-05). "
                 "Freshness is unknown and conflicts were not assessed.")

    if uncertain_cause:
        issue, edge_id = uncertain_cause
        action = f"Verify {issue} on {edge_id}; then run a focused consumer contract test."
    elif impact.evidence_strength in ("UNKNOWN", "WEAK"):
        action = f"Confirm source evidence for {weakest}; then run a downstream integration test."
    elif impact.possible_risk == "HIGH":
        action = f"Run a downstream integration test for {possible[-1]} before the change."
    else:
        action = f"Test degraded or fallback behavior across {possible[-1]} before the change."

    rules = ["ILL-01"]
    if change.type == "incompatible":
        rules.append("ILL-02")
    rules.extend(("ILL-03", "ILL-04", "ILL-05"))
    return Explanation(text=" ".join(parts), rule_ids=tuple(rules), recommended_action=action)
