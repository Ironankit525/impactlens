"""Illustrative exploratory propagation, isolated from the public R1–R6 preview.

This policy models possible consequence and semantic uncertainty independently.
It is a deterministic engineering aid, not an official benchmark interpretation.
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass, replace
from typing import Literal
from uuid import UUID

import networkx as nx

from backend.engine.evidence import assess_edge_evidence, assess_path_evidence
from backend.engine.explain import explain_impact
from backend.engine.graph import outgoing, structural_paths
from backend.schemas import Change, Dependency

CONSEQUENCE = {1: "LOW", 2: "MEDIUM", 3: "HIGH"}
State = tuple[str, int, bool, int]  # component, consequence, uncertainty, evidence


@dataclass(frozen=True)
class ExploratoryImpact:
    component_id: str
    structural_depth: int
    minimum_depth: int
    classification: str
    possible_risk: str
    known_risk: str | None
    uncertainty_any: bool
    evidence_strength: str
    evidence_reason: str
    freshness_status: str
    conflict_status: str
    shortest_edge_path: tuple[str, ...]
    possible_edge_path: tuple[str, ...]
    known_edge_path: tuple[str, ...]
    uncertain_edge_path: tuple[str, ...]
    source_ids: tuple[str, ...]
    uncertain_source_ids: tuple[str, ...]
    rule_ids: tuple[str, ...] = ()
    explanation: str = ""
    recommended_action: str = ""


@dataclass(frozen=True)
class ExploratoryAnalysis:
    component_id: str
    change: Change
    impacts: tuple[ExploratoryImpact, ...]  # downstream only; root is a seed, not exposure
    visited_states: int
    recommended_actions: tuple[str, ...] = ()
    policy_id: str = "illustrative-v1"
    rule_status: str = "unverified"


@dataclass(frozen=True)
class ExploratoryPreview:
    dataset_id: UUID
    analysis: ExploratoryAnalysis
    persisted: Literal[False] = False


def _sources(path: tuple[str, ...], edges: dict[str, Dependency]) -> tuple[str, ...]:
    return tuple(sorted({source for edge_id in path for source in edges[edge_id].source_ids}))


def _choice(state: State, paths: dict[State, tuple[str, ...]]) -> tuple:
    """Prefer higher consequence, certain semantics, stronger evidence, shorter path."""
    path = paths[state]
    return (-state[1], state[2], -state[3], len(path), path)


def analyse(graph: nx.MultiDiGraph, root: str, change: Change) -> ExploratoryAnalysis:
    """Traverse bounded semantic states, preserving competing path interpretations.

    For incompatible changes, an explicit different contract blocks only the first
    hop. Missing first-hop scope admits a *possible* path and marks it uncertain.
    Later hops propagate impairment across any contract. Weak source evidence
    lowers the evidence tier, never the consequence.
    """
    structural = structural_paths(graph, root)
    edges = {key: data["dependency"] for _, _, key, data in graph.edges(keys=True, data=True)}
    start: State = (root, 3, False, 3)
    paths: dict[State, tuple[str, ...]] = {start: ()}
    queue = deque([start])

    while queue:
        provider, consequence, uncertain, evidence = queue.popleft()
        path = paths[provider, consequence, uncertain, evidence]
        for edge in outgoing(graph, provider):
            if edge.consumer_id == root:
                continue  # No feedback amplification or first-hop filter bypass through a cycle.
            missing_scope = False
            if provider == root and change.type == "incompatible":
                if edge.contract_key is not None and edge.contract_key != change.contract_key:
                    continue
                missing_scope = edge.contract_key is None
            next_state: State = (
                edge.consumer_id,
                min(consequence, 2) if edge.dependency_kind == "soft" else consequence,
                uncertain or edge.dependency_kind == "unknown" or missing_scope,
                min(evidence, assess_edge_evidence(edge).tier),
            )
            if next_state not in paths:
                paths[next_state] = (*path, edge.edge_id)
                queue.append(next_state)

    impacts = []
    for component_id in sorted({state[0] for state in paths} - {root}):
        states = [state for state in paths if state[0] == component_id]
        possible = min(states, key=lambda state: _choice(state, paths))
        known = min((state for state in states if not state[2]),
                    key=lambda state: _choice(state, paths), default=None)
        uncertain_state = min((state for state in states if state[2]),
                              key=lambda state: _choice(state, paths), default=None)
        shortest = min((paths[state] for state in states), key=lambda path: (len(path), path))
        possible_path = paths[possible]
        uncertain_path = paths[uncertain_state] if uncertain_state else ()
        evidence_assessment = assess_path_evidence(possible_path, edges)
        impacts.append(ExploratoryImpact(
            component_id=component_id,
            structural_depth=len(structural[component_id]),
            minimum_depth=len(shortest),
            classification="direct" if len(shortest) == 1 else "indirect",
            possible_risk=CONSEQUENCE[possible[1]],
            known_risk=CONSEQUENCE[known[1]] if known else None,
            uncertainty_any=uncertain_state is not None,
            evidence_strength=evidence_assessment.strength,
            evidence_reason=evidence_assessment.reason,
            freshness_status=evidence_assessment.freshness_status,
            conflict_status=evidence_assessment.conflict_status,
            shortest_edge_path=shortest,
            possible_edge_path=possible_path,
            known_edge_path=paths[known] if known else (),
            uncertain_edge_path=uncertain_path,
            source_ids=_sources(possible_path, edges),
            uncertain_source_ids=_sources(uncertain_path, edges),
        ))
    impacts.sort(key=lambda impact: (impact.minimum_depth, impact.component_id))
    explained = []
    for impact in impacts:
        detail = explain_impact(root, change, impact, edges)
        explained.append(replace(impact, rule_ids=detail.rule_ids, explanation=detail.text,
                                 recommended_action=detail.recommended_action))
    actions = tuple(dict.fromkeys(impact.recommended_action for impact in explained))
    return ExploratoryAnalysis(component_id=root, change=change, impacts=tuple(explained),
                               visited_states=len(paths), recommended_actions=actions)
