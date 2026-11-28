import json
import random
from pathlib import Path

import networkx as nx
import pytest
from pydantic import ValidationError

from backend.engine.graph import build_graph, cycle_groups, structural_paths
from backend.engine.policy import edge_risk, preview
from backend.schemas import Change, Component, Dependency, PreviewResult


def edge(key, provider, consumer, kind="hard", evidence="Confirmed", contract="API"):
    return Dependency(edge_id=key, provider_id=provider, consumer_id=consumer,
                      dependency_kind=kind, evidence=evidence, contract_key=contract,
                      source_ids=(f"fixture!{key}",))


def graph(edges, extra=()):
    ids = sorted({n for e in edges for n in (e.provider_id, e.consumer_id)} | set(extra))
    nodes = [Component(id=n, name=n, source_id=f"fixture!{n}") for n in ids]
    return build_graph(nodes, edges)


def impacts(g, root="A", change=None):
    return {row.component_id: row for row in preview(g, root, change or Change(type="unavailable")).impacts}


def test_direction_parallel_and_isolated_nodes():
    g = graph([edge("e1", "A", "B", "soft"), edge("e2", "A", "B")], extra=("Z",))
    assert isinstance(g, nx.MultiDiGraph)
    assert g.number_of_edges() == 2
    assert set(g["A"]["B"]) == {"e1", "e2"}
    assert set(structural_paths(g, "B")) == {"B"}
    assert set(structural_paths(g, "A")) == {"A", "B"}
    assert "Z" in g
    with pytest.raises(nx.NetworkXError):
        g.add_node("changed")


def test_graph_rejects_duplicate_and_dangling_ids():
    a = Component(id="A", name="A", source_id="fixture!1")
    with pytest.raises(ValueError, match="Duplicate component"):
        build_graph([a, a], [])
    with pytest.raises(ValueError, match="Dangling"):
        build_graph([a], [edge("e1", "A", "B")])
    with pytest.raises(ValueError, match="Duplicate edge"):
        graph([edge("e1", "A", "B"), edge("e1", "B", "A")])


def test_cycle_and_self_loop_terminate_without_root_reentry():
    g = graph([edge("1", "A", "B"), edge("2", "B", "A"),
               edge("3", "B", "B"), edge("4", "A", "D", contract="Data")])
    result = preview(g, "A", Change(type="incompatible", contract_key="API"))
    assert [r.component_id for r in result.impacts] == ["A", "B"]
    assert result.visited_states <= 3 * len(g)
    assert cycle_groups(g) == (("A", "B"),)
    assert cycle_groups(graph([edge("s", "A", "A")])) == (("A",),)


def test_excluded_shortcut_has_separate_admitted_depth():
    g = graph([edge("1", "A", "D", contract="Data"), edge("2", "A", "B"),
               edge("3", "B", "D", contract="Event")])
    row = impacts(g, change=Change(type="incompatible", contract_key="API"))["D"]
    assert row.structural_depth == 1
    assert row.minimum_depth == 2
    assert row.classification == "indirect"
    assert row.shortest_edge_path == ("2", "3")


def test_longer_stronger_path_keeps_shortest_and_risk_witnesses_separate():
    g = graph([edge("1", "A", "D", "soft"), edge("2", "A", "B"), edge("3", "B", "D")])
    row = impacts(g)["D"]
    assert row.risk_label == "High"
    assert row.minimum_depth == 1
    assert row.shortest_edge_path == ("1",)
    assert row.risk_edge_path == ("2", "3")
    assert row.source_ids == ("fixture!2", "fixture!3")


@pytest.mark.parametrize("kind,evidence,rank", [
    ("hard", "Confirmed", 3), ("hard", "Observed", 3),
    ("soft", "Confirmed", 2), ("soft", "Observed", 2),
    ("hard", "Inferred", 1), ("soft", "Inferred", 1),
    ("unknown", "Confirmed", 1), ("unknown", "Observed", 1), ("unknown", "Inferred", 1),
])
def test_r4_precedence(kind, evidence, rank):
    assert edge_risk(edge("e", "A", "B", kind, evidence)) == rank


def test_weakest_link_and_strongest_path_keep_alternative_uncertainty():
    g = graph([edge("1", "A", "B", "soft"), edge("2", "A", "B", "unknown"),
               edge("3", "B", "C")])
    rows = impacts(g)
    assert rows["B"].risk_label == rows["C"].risk_label == "Degraded"
    assert rows["B"].uncertainty_any and rows["C"].uncertainty_any
    assert rows["C"].risk_edge_path == ("1", "3")
    assert rows["B"].uncertain_edge_path == ("2",)
    assert rows["C"].uncertain_edge_path == ("2", "3")
    assert rows["C"].uncertain_source_ids == ("fixture!2", "fixture!3")
    assert "separate witness" in rows["C"].reason


def test_determinism_under_shuffled_inputs():
    edges = [edge("a", "A", "B"), edge("b", "A", "C"), edge("c", "B", "D"),
             edge("d", "C", "D"), edge("e", "D", "B", "unknown"), edge("f", "A", "D", "soft")]
    expected = preview(graph(edges), "A", Change(type="unavailable")).model_dump()
    for seed in range(12):
        random.Random(seed).shuffle(edges)
        assert preview(graph(edges), "A", Change(type="unavailable")).model_dump() == expected


@pytest.mark.parametrize("scope", [None, "", "*"])
def test_legacy_missing_scope_normalizes_and_blocks_public_preview(scope):
    dependency = edge("e", "A", "B", contract=scope)
    assert dependency.contract_key is None
    with pytest.raises(ValueError, match="explicit contract"):
        preview(graph([dependency]), "A", Change(type="unavailable"))


def test_invalid_change_extra_fields_and_counts_rejected():
    for payload in ({"type": "compatible"}, {"type": "incompatible"},
                    {"type": "unavailable", "contract_key": "API"},
                    {"type": "unavailable", "override_risk": "High"}):
        with pytest.raises(ValidationError):
            Change.model_validate(payload)
    result = preview(graph([], extra=("A",)), "A", Change(type="unavailable"))
    assert result.counts["total_including_root"] == 1
    assert result.counts["affected_downstream"] == 0
    altered = result.model_dump()
    altered["counts"]["High"] = 123
    with pytest.raises(ValidationError, match="counts"):
        PreviewResult.model_validate(altered)


def test_unknown_root_rejected():
    with pytest.raises(ValueError, match="Unknown changed"):
        preview(graph([], extra=("A",)), "missing", Change(type="unavailable"))


def test_two_manually_traced_public_cases(workbook_data):
    fixture = json.loads((Path(__file__).resolve().parents[2] / "fixtures/public_rule_cases.json").read_text())
    assert workbook_data.source_sha256 == fixture["source_sha256"]
    g = build_graph(workbook_data.components, workbook_data.dependencies)
    for case in fixture["cases"]:
        result = preview(g, case["component_id"], Change.model_validate(case["change"]))
        assert {r.component_id: r.risk_label for r in result.impacts} == case["expected_pairs"]
        assert {r.component_id: list(r.risk_edge_path) for r in result.impacts} == case["witnesses"]


def test_all_public_changes_have_bounded_valid_witnesses(workbook_data):
    g = build_graph(workbook_data.components, workbook_data.dependencies)
    by_edge = {e.edge_id: e for e in workbook_data.dependencies}
    for change in workbook_data.changes:
        result = preview(g, change.component_id, change.change)
        assert result.visited_states <= 3 * len(g)
        assert result.rule_status == "unverified" and result.persisted is False
        for row in result.impacts:
            for path in (row.shortest_edge_path, row.risk_edge_path):
                node = change.component_id
                for i, key in enumerate(path):
                    dependency = by_edge[key]
                    assert dependency.provider_id == node
                    if i == 0 and change.change.type == "incompatible":
                        assert dependency.contract_key == change.change.contract_key
                    node = dependency.consumer_id
                assert node == row.component_id
