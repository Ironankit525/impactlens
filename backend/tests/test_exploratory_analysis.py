import random

import pytest

from backend.engine.analyse import analyse
from backend.engine.graph import build_graph
from backend.schemas import Change, Component, Dependency


def edge(key, provider, consumer, kind="hard", evidence="Confirmed", contract="API"):
    return Dependency(edge_id=key, provider_id=provider, consumer_id=consumer,
                      dependency_kind=kind, evidence=evidence, contract_key=contract,
                      source_ids=(f"fixture!{key}",))


def graph(edges, extra=()):
    ids = sorted({node for item in edges for node in (item.provider_id, item.consumer_id)} | set(extra))
    nodes = [Component(id=node, name=node, source_id=f"fixture!{node}") for node in ids]
    return build_graph(nodes, edges)


def rows(edges, root="A", change=None):
    result = analyse(graph(edges), root, change or Change(type="unavailable"))
    return {item.component_id: item for item in result.impacts}, result


def test_known_soft_and_unknown_hard_paths_keep_separate_consequences():
    impacts, result = rows([edge("soft", "A", "B", "soft"),
                            edge("unknown", "A", "B", "unknown", "Inferred")])
    item = impacts["B"]
    assert item.possible_risk == "HIGH"
    assert item.known_risk == "MEDIUM"
    assert item.uncertainty_any
    assert item.possible_edge_path == item.uncertain_edge_path == ("unknown",)
    assert item.known_edge_path == ("soft",)
    assert item.evidence_strength == "WEAK"
    assert item.uncertain_source_ids == ("fixture!unknown",)
    assert "fixture!unknown" in item.explanation and "unknown coupling" in item.explanation
    assert item.rule_ids == ("ILL-01", "ILL-03", "ILL-04", "ILL-05")
    assert item.recommended_action.startswith("Verify unknown coupling on unknown")
    assert result.recommended_actions == (item.recommended_action,)
    assert result.policy_id == "illustrative-v1" and result.rule_status == "unverified"


def test_direction_and_parallel_contracts_for_incompatible_change():
    edges = [edge("api", "A", "B", contract="API"),
             edge("data", "A", "B", "soft", contract="Data"),
             edge("later", "B", "C", contract="Event")]
    impacts, _ = rows(edges, change=Change(type="incompatible", contract_key="API"))
    assert set(impacts) == {"B", "C"}
    assert impacts["B"].possible_edge_path == ("api",)
    assert impacts["C"].possible_edge_path == ("api", "later")
    assert impacts["C"].classification == "indirect"
    reverse, _ = rows(edges, root="B")
    assert set(reverse) == {"C"}  # No impact travels consumer-to-provider.


def test_diamond_keeps_known_and_uncertain_consequences_separate():
    impacts, _ = rows([edge("ab", "A", "B"), edge("bd", "B", "D", "soft"),
                       edge("ac", "A", "C"), edge("cd", "C", "D", "unknown", "Inferred")])
    item = impacts["D"]
    assert item.minimum_depth == 2 and item.structural_depth == 2
    assert item.possible_risk == "HIGH" and item.known_risk == "MEDIUM"
    assert item.possible_edge_path == item.uncertain_edge_path == ("ac", "cd")
    assert item.known_edge_path == ("ab", "bd")
    assert item.evidence_strength == "WEAK" and item.uncertainty_any


@pytest.mark.parametrize("scope", [None, "", "*"])
def test_missing_first_hop_scope_is_possible_but_explicit_mismatch_excluded(scope):
    change = Change(type="incompatible", contract_key="API")
    impacts, _ = rows([edge("absent", "A", "B", contract=scope),
                       edge("other", "A", "D", contract="Data"),
                       edge("later", "B", "C", contract="Event")], change=change)
    assert set(impacts) == {"B", "C"}
    assert all(item.possible_risk == "HIGH" and item.known_risk is None
               for item in impacts.values())
    assert impacts["C"].uncertain_edge_path == ("absent", "later")


def test_excluded_structural_shortcut_does_not_set_admitted_depth():
    impacts, _ = rows([edge("direct-other", "A", "D", contract="Data"),
                       edge("first", "A", "B", contract="API"),
                       edge("later", "B", "D", contract="Event")],
                      change=Change(type="incompatible", contract_key="API"))
    assert impacts["D"].structural_depth == 1
    assert impacts["D"].minimum_depth == 2
    assert impacts["D"].classification == "indirect"
    assert impacts["D"].known_edge_path == ("first", "later")


def test_longer_hard_path_can_outweigh_short_soft_path():
    impacts, _ = rows([edge("short", "A", "D", "soft"),
                       edge("first", "A", "B"), edge("second", "B", "D")])
    assert impacts["D"].minimum_depth == 1
    assert impacts["D"].shortest_edge_path == ("short",)
    assert impacts["D"].possible_risk == impacts["D"].known_risk == "HIGH"
    assert impacts["D"].possible_edge_path == ("first", "second")


def test_evidence_does_not_dilute_consequence():
    impacts, _ = rows([edge("weak", "A", "B", evidence=None)])
    assert impacts["B"].possible_risk == impacts["B"].known_risk == "HIGH"
    assert impacts["B"].evidence_strength == "UNKNOWN"
    assert impacts["B"].freshness_status == "unknown_no_as_of"
    assert impacts["B"].conflict_status == "not_assessed"
    assert "missing evidence" in impacts["B"].evidence_reason
    assert not impacts["B"].uncertainty_any


def test_cycles_are_bounded_and_shuffled_input_is_deterministic():
    edges = [edge("1", "A", "B"), edge("2", "B", "C", "soft"),
             edge("3", "C", "B", "unknown"), edge("4", "C", "A")]
    baseline = analyse(graph(edges), "A", Change(type="unavailable"))
    assert {item.component_id for item in baseline.impacts} == {"B", "C"}
    assert baseline.visited_states <= 24 * 3
    for seed in range(10):
        shuffled = edges.copy()
        random.Random(seed).shuffle(shuffled)
        assert analyse(graph(shuffled), "A", Change(type="unavailable")) == baseline


def test_shared_uncertain_edge_deduplicates_action_across_downstream_impacts():
    _, result = rows([edge("unknown", "A", "B", "unknown"), edge("later", "B", "C")])
    assert len(result.impacts) == 2
    assert len(result.recommended_actions) == 1
    assert result.recommended_actions[0].startswith("Verify unknown coupling on unknown")


def test_all_public_practice_changes_have_bounded_explained_illustrative_paths(workbook_data):
    topology = build_graph(workbook_data.components, workbook_data.dependencies)
    known_edges = {edge.edge_id for edge in workbook_data.dependencies}
    for change in workbook_data.changes:
        result = analyse(topology, change.component_id, change.change)
        assert result.visited_states <= 24 * len(topology)
        for item in result.impacts:
            assert set(item.possible_edge_path) <= known_edges
            assert item.rule_ids and item.explanation and item.recommended_action
            assert item.minimum_depth == len(item.shortest_edge_path)
