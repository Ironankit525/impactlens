"""Deterministic provider-to-consumer topology; no risk or database side effects."""

from collections import deque
from collections.abc import Iterable

import networkx as nx

from backend.schemas import Component, Dependency


def build_graph(components: Iterable[Component], dependencies: Iterable[Dependency]) -> nx.MultiDiGraph:
    graph = nx.MultiDiGraph(direction="provider_to_consumer")
    for component in sorted(components, key=lambda item: item.id):
        if component.id in graph:
            raise ValueError(f"Duplicate component ID: {component.id}")
        graph.add_node(component.id, component=component)
    seen_edges = set()
    for edge in sorted(dependencies, key=lambda item: item.edge_id):
        if edge.edge_id in seen_edges:
            raise ValueError(f"Duplicate edge ID: {edge.edge_id}")
        if edge.provider_id not in graph or edge.consumer_id not in graph:
            raise ValueError(f"Dangling endpoint: {edge.edge_id}")
        seen_edges.add(edge.edge_id)
        graph.add_edge(edge.provider_id, edge.consumer_id, key=edge.edge_id, dependency=edge)
    # Topology is frozen; engines only read attributes and never mutate the baseline.
    return nx.freeze(graph)


def outgoing(graph: nx.MultiDiGraph, component_id: str) -> list[Dependency]:
    return sorted((data["dependency"] for _, _, data in graph.out_edges(component_id, data=True)),
                  key=lambda edge: edge.edge_id)


def structural_paths(graph: nx.MultiDiGraph, root: str) -> dict[str, tuple[str, ...]]:
    if root not in graph:
        raise ValueError(f"Unknown changed component: {root}")
    paths: dict[str, tuple[str, ...]] = {root: ()}
    queue = deque([root])
    while queue:
        provider = queue.popleft()
        for edge in outgoing(graph, provider):
            if edge.consumer_id not in paths:
                paths[edge.consumer_id] = (*paths[provider], edge.edge_id)
                queue.append(edge.consumer_id)
    return paths


def cycle_groups(graph: nx.MultiDiGraph) -> tuple[tuple[str, ...], ...]:
    return tuple(sorted(tuple(sorted(group)) for group in nx.strongly_connected_components(graph)
                        if len(group) > 1 or any(graph.has_edge(node, node) for node in group)))
