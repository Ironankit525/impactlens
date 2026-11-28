"""Opt-in live acceptance smoke; prints no credentials or raw source payloads."""
from __future__ import annotations

from fastapi.testclient import TestClient

from backend.main import create_app
from backend.settings import Settings


def main() -> None:
    settings = Settings()
    assert settings.database_url.get_secret_value(), 'DATABASE_URL is missing'
    with TestClient(create_app(settings)) as client:
        ready = client.get('/api/v1/health/ready')
        assert ready.status_code == 200 and ready.json()['benchmark_enabled'] is False
        datasets = client.get('/api/v1/datasets').json()
        assert any(str(d['id']) == settings.default_dataset_id for d in datasets)
        graph = client.get('/api/v1/graph', params={'dataset_id': settings.default_dataset_id}).json()
        assert len(graph['components']) == 60 and len(graph['dependencies']) == 107
        gaps = client.get('/api/v1/evidence-gaps', params={'dataset_id': settings.default_dataset_id}).json()
        assert gaps['counts']['observed_pairs'] == 105
        assert gaps['counts']['declared_not_seen_in_sample'] == 2
        assert gaps['counts']['observed_undeclared'] == 0
        changes = client.get('/api/v1/practice-changes', params={'dataset_id': settings.default_dataset_id}).json()
        assert len(changes) == 36
        first = changes[0]['payload']
        request = {'dataset_id': settings.default_dataset_id, 'rule_set_id': settings.default_rule_set_id,
                   'component_id': first['component_id'], 'mode': 'exploratory', 'change': first['change']}
        created = client.post('/api/v1/simulations', json=request)
        assert created.status_code in (200, 201), created.status_code
        run = created.json()
        assert run['persisted'] is True and run['result']['rule_status'] == 'unverified'
        assert run['result']['counts']['total_including_root'] == len(run['result']['impacts'])
        assert all('evidence_strength' in impact and 'recommended_action' in impact
                   for impact in run['result']['impacts'])
        repeated = client.post('/api/v1/simulations', json=request)
        assert repeated.status_code == 200 and repeated.json()['id'] == run['id']
        key = 'smoke-idempotency-key-' + run['result']['engine_version'].replace('.', '-')
        keyed = client.post('/api/v1/simulations', json=request, headers={'Idempotency-Key': key})
        assert keyed.status_code in (200, 201)
        conflict = client.post('/api/v1/simulations', json={**request, 'change': {**request['change'], 'description': 'different request'}},
                               headers={'Idempotency-Key': key})
        assert conflict.status_code == 409
        retrieved = client.get('/api/v1/simulations/' + run['id'])
        assert retrieved.status_code == 200 and retrieved.json()['result'] == run['result']
        exported = client.get('/api/v1/simulations/' + run['id'] + '/export.csv')
        assert exported.status_code == 200 and exported.headers['x-impactlens-rule-status'] == 'unverified'
        assert 'exploratory' in exported.text and 'component_id' in exported.text
        forbidden = client.post('/api/v1/simulations', json={**request, 'mode': 'benchmark'})
        assert forbidden.status_code == 409
        print('Live smoke passed: ready, 60/107/36 data, evidence gaps, saved/retrieved idempotent run, benchmark disabled')


if __name__ == '__main__':
    main()
