"""Public R1-R6 preview; assumptions explicit, never an official validated benchmark."""

from collections import deque

import networkx as nx

from backend.engine.graph import outgoing, structural_paths
from backend.schemas import Change, Dependency, Impact, PreviewResult

RANK = {"Uncertain": 1, "Degraded": 2, "High": 3}
LABEL = {rank: label for label, rank in RANK.items()}
EVIDENCE = {"Inferred": 1, "Observed": 2, "Confirmed": 3}
EVIDENCE_LABEL = {0: "None", 1: "Weak", 2: "Medium", 3: "Strong"}
ASSUMPTIONS = (
    "Project-final ideal interpretation: High > Degraded > Uncertain for weakest-link/strongest-path ranking; uncertainty remains separate.",
    "Project-final ideal interpretation: Schema incompatible maps to Data for first-hop filtering only.",
    "Project-final ideal interpretation; official expected-output validation remains unavailable.",
)


def edge_risk(edge: Dependency) -> int:
    if edge.dependency_kind == "unknown" or edge.evidence == "Inferred":
        return RANK["Uncertain"]
    if edge.evidence not in ("Confirmed", "Observed"):
        raise ValueError("Public-rule preview requires explicit dependency evidence")
    return RANK["High" if edge.dependency_kind == "hard" else "Degraded"]


def preview(graph: nx.MultiDiGraph, root: str, change: Change) -> PreviewResult:
    structural = structural_paths(graph, root)
    edges = {key: data["dependency"] for _, _, key, data in graph.edges(keys=True, data=True)}
    if any(edge.contract_key is None or edge.evidence is None for edge in edges.values()):
        raise ValueError("Public-rule preview requires explicit contract and evidence on every edge")
    # At most three states per non-root node. BFS + edge-ID ordering gives stable witnesses.
    paths: dict[tuple[str, int], tuple[str, ...]] = {(root, 3): ()}
    queue = deque([(root, 3)])
    while queue:
        provider, risk = queue.popleft()
        path = paths[provider, risk]
        for edge in outgoing(graph, provider):
            if edge.consumer_id == root:
                continue  # Root stays High; a cycle must not bypass the first-hop contract filter.
            if not path and change.type == "incompatible" and edge.contract_key != change.contract_key:
                continue
            state = (edge.consumer_id, min(risk, edge_risk(edge)))
            if state not in paths:
                paths[state] = (*path, edge.edge_id)
                queue.append(state)
    impacts = []
    for component_id in sorted({node for node, _ in paths}):
        admitted = [(rank, path) for (node, rank), path in paths.items() if node == component_id]
        risk, witness = max(admitted, key=lambda item: item[0])
        shortest = min((path for _, path in admitted), key=lambda path: (len(path), path))
        uncertain_witness = min((path for rank, path in admitted if rank == RANK["Uncertain"]),
                                key=lambda path: (len(path), path), default=())
        classification = "root" if component_id == root else "direct" if len(shortest) == 1 else "indirect"
        sources = tuple(sorted({source for edge_id in witness for source in edges[edge_id].source_ids}))
        uncertain_sources = tuple(sorted({source for edge_id in uncertain_witness
                                          for source in edges[edge_id].source_ids}))
        evidence = min((EVIDENCE[edges[edge_id].evidence] for edge_id in witness), default=0)
        known = max((candidate for candidate, _ in admitted if candidate > 1), default=None)
        action = ("Review the proposed change and validate its contract." if classification == "root" else
                  "Confirm the dependency and add a targeted integration test." if risk == 1 else
                  "Run a contract and downstream integration test before release.")
        impacts.append(Impact(
            component_id=component_id, risk_label=LABEL[risk], classification=classification,
            structural_depth=len(structural[component_id]), minimum_depth=len(shortest),
            shortest_edge_path=shortest, risk_edge_path=witness, uncertain_edge_path=uncertain_witness,
            source_ids=sources, uncertain_source_ids=uncertain_sources,
            rule_ids=("R5", "R6") if classification == "root" else ("R1", "R2", "R3", "R4", "R5", "R6"),
            uncertainty_any=any(rank == 1 for rank, _ in admitted),
            evidence_strength=EVIDENCE_LABEL[evidence], known_risk=LABEL[known] if known else None,
            recommended_action=action,
            reason="Changed component is High under R5." if classification == "root" else
                   (f"Strongest admitted path is {LABEL[risk]}; weakest edge on that witness sets its label (R4/R5)."
                    + (" Another admitted path is Uncertain; inspect its separate witness."
                       if uncertain_witness and risk > RANK["Uncertain"] else "")),
        ))
    impacts.sort(key=lambda impact: (impact.minimum_depth, impact.component_id))
    counts = {
        "total_including_root": len(impacts), "affected_downstream": len(impacts) - 1,
        "direct": sum(impact.classification == "direct" for impact in impacts),
        "indirect": sum(impact.classification == "indirect" for impact in impacts),
        **{label: sum(impact.risk_label == label for impact in impacts) for label in RANK},
    }
    return PreviewResult(component_id=root, change=change, impacts=tuple(impacts), counts=counts,
                         visited_states=len(paths), warnings=ASSUMPTIONS)
