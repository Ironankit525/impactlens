from backend.engine.evidence import assess_edge_evidence, assess_path_evidence, evidence_gaps
from backend.schemas import Dependency


def edge(edge_id, provider, consumer):
    return Dependency(edge_id=edge_id, provider_id=provider, consumer_id=consumer,
                      dependency_kind='hard', contract_key='API', evidence='Confirmed',
                      source_ids=('Dependencies!2',))


def test_observed_pair_direction_and_missing_information_are_distinct():
    result = evidence_gaps({'A', 'B', 'C'}, [edge('L1', 'A', 'B'), edge('L2', 'A', 'B'), edge('L3', 'B', 'C')], [
        {'source_id': 'Telemetry!2', 'provider_id': 'A', 'consumer_id': 'B'},
        {'source_id': 'Telemetry!3', 'provider_id': 'C', 'consumer_id': 'A'},
        {'source_id': 'Telemetry!4', 'provider_id': 'UNKNOWN', 'consumer_id': 'B'},
    ])
    assert result['counts'] == {'observed_pairs': 2, 'declared_pairs': 2,
                                'observed_undeclared': 1, 'declared_not_seen_in_sample': 1,
                                'unresolved_rows': 1}
    assert result['observed_undeclared'][0]['provider_id'] == 'C'
    assert result['observed_undeclared'][0]['source_ids'] == ('Telemetry!3',)
    assert result['declared_not_seen_in_sample'][0]['edge_ids'] == ('L3',)
    assert result['unresolved_source_ids'] == ('Telemetry!4',)
    assert 'Not seen does not mean absent' in result['interpretation']


def test_ordinal_evidence_preserves_unknown_freshness_and_conflict_status():
    confirmed = edge('confirmed', 'A', 'B')
    missing_source = confirmed.model_copy(update={'edge_id': 'missing', 'source_ids': ()})
    telemetry = confirmed.model_copy(update={'edge_id': 'observed', 'origin': 'telemetry'})
    assert assess_edge_evidence(confirmed).strength == 'STRONG'
    assert 'Dependencies!2' in assess_edge_evidence(confirmed).reason
    assert assess_edge_evidence(missing_source).strength == 'UNKNOWN'
    assert assess_edge_evidence(telemetry).strength == 'MEDIUM'
    path = assess_path_evidence(('confirmed', 'missing'), {'confirmed': confirmed, 'missing': missing_source})
    assert path.strength == 'UNKNOWN' and 'no source row' in path.reason
    assert path.freshness_status == 'unknown_no_as_of'
    assert path.conflict_status == 'not_assessed'
