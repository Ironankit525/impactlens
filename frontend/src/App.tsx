import { useEffect, useState } from 'react'
import ImpactGraph from './ImpactGraph'
import GitHubWorkspace from './GitHubWorkspace'
import './App.css'

type Component = { id: string; name: string }
type Edge = { edge_id: string; provider_id: string; consumer_id: string; contract_key: string | null; dependency_kind: string; origin: string; evidence: string }
type Graph = { components: Component[]; dependencies: Edge[] }
type Change = { type: 'unavailable' | 'incompatible'; contract_key: 'API' | 'Data' | 'Event' | 'Auth' | null; description?: string }
type Practice = { change_id: string; component_id: string; payload: { change: Change } }
type Impact = { component_id: string; risk_label: string; known_risk: string | null; evidence_strength: string; recommended_action: string; classification: string; minimum_depth: number; risk_edge_path: string[]; uncertain_edge_path?: string[]; source_ids: string[]; uncertain_source_ids?: string[]; uncertainty_any: boolean; reason: string }
type Run = { id: string; dataset_id: string; rule_set_id: string; request: { component_id: string; change: Change }; result: { impacts: Impact[]; counts: Record<string, number>; warnings: string[] } }
type Setup = { persistence_ready: boolean; default_dataset_id: string | null; default_rule_set_id: string | null }
type Gaps = { counts: { observed_pairs: number; declared_pairs: number; observed_undeclared: number; declared_not_seen_in_sample: number; unresolved_rows: number }; observed_undeclared: { provider_id: string; consumer_id: string; source_ids: string[] }[]; declared_not_seen_in_sample: { provider_id: string; consumer_id: string; edge_ids: string[] }[]; interpretation: string }

class ApiError extends Error {
  status: number
  constructor(status: number, message: string) { super(message); this.status = status }
}

function describeError(error: unknown): string {
  if (error instanceof ApiError) {
    if (error.status === 503) return 'Database unavailable. Check the backend and Supabase connection, then retry.'
    if (error.status === 404) return 'The requested snapshot or saved run was not found. Refresh the workspace.'
    if (error.status === 409) return `This change cannot run under the selected rule set: ${error.message}`
    if (error.status === 422) return `Check the change fields: ${error.message}`
    return `Request failed (${error.status}): ${error.message}`
  }
  return 'Cannot reach the local API. Start the backend, then retry.'
}

async function api<T>(path: string, options?: RequestInit): Promise<T> {
  const response = await fetch(`/api/v1${path}`, options)
  const data = await response.json()
  if (!response.ok) throw new ApiError(response.status, data.detail || 'Request failed')
  return data as T
}


function SimulationWorkspace() {
  const [setup, setSetup] = useState<Setup | null>(null)
  const [activeSnapshot, setActiveSnapshot] = useState<{ datasetId: string; ruleSetId: string } | null>(null)
  const [graph, setGraph] = useState<Graph | null>(null)
  const [practice, setPractice] = useState<Practice[]>([])
  const [gaps, setGaps] = useState<Gaps | null>(null)
  const [component, setComponent] = useState('')
  const [changeType, setChangeType] = useState<Change['type']>('unavailable')
  const [contract, setContract] = useState<NonNullable<Change['contract_key']>>('API')
  const [description, setDescription] = useState('')
  const [run, setRun] = useState<Run | null>(null)
  const [selectedImpact, setSelectedImpact] = useState('')
  const [riskFilter, setRiskFilter] = useState('All')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const [refresh, setRefresh] = useState(0)
  useEffect(() => {
    let active = true
    api<Setup>('/setup').then(async s => {
      if (!active) return
      setSetup(s)
      if (!s.persistence_ready || !s.default_dataset_id || !s.default_rule_set_id) { setError('Database or published dataset is not ready. Check Supabase configuration, then retry.'); return }
      const savedId = window.location.hash.match(/^#run=([0-9a-f-]{36})$/)?.[1]
      const saved = savedId ? await api<Run>(`/simulations/${savedId}`) : null
      if (!active) return
      const datasetId = saved?.dataset_id || s.default_dataset_id
      const ruleSetId = saved?.rule_set_id || s.default_rule_set_id
      const id = encodeURIComponent(datasetId)
      const [g, p, evidence] = await Promise.all([api<Graph>(`/graph?dataset_id=${id}`), api<Practice[]>(`/practice-changes?dataset_id=${id}`), api<Gaps>(`/evidence-gaps?dataset_id=${id}`)])
      if (active) {
        setActiveSnapshot({ datasetId, ruleSetId }); setGraph(g); setPractice(p); setGaps(evidence)
        setComponent(saved?.request.component_id || g.components[0]?.id || '')
        setChangeType(saved?.request.change.type || 'unavailable')
        setContract(saved?.request.change.contract_key || 'API')
        setDescription(saved?.request.change.description || '')
        setRun(saved)
        setSelectedImpact(saved?.result.impacts.find(i => i.classification !== 'root')?.component_id || saved?.request.component_id || '')
      }
    }).catch(e => { if (active) setError(describeError(e)) })
    return () => { active = false }
  }, [refresh])
  const reload = () => {
    setError(''); setGraph(null); setRun(null); setRefresh(value => value + 1)
  }
  const name = (id: string) => graph?.components.find(c => c.id === id)?.name || id
  const clearRun = () => {
    setRun(null); setSelectedImpact(''); setRiskFilter('All')
    window.history.replaceState(null, '', window.location.pathname)
  }
  const selectPractice = (id: string) => {
    const item = practice.find(c => c.change_id === id)
    if (!item) return
    setComponent(item.component_id); setChangeType(item.payload.change.type)
    setContract(item.payload.change.contract_key || 'API')
    setDescription(item.payload.change.description || '')
    clearRun()
  }
  const simulate = async (event: React.FormEvent) => {
    event.preventDefault()
    if (!activeSnapshot) return
    setBusy(true); setError('')
    try {
      const next = await api<Run>('/simulations', { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify({
        dataset_id: activeSnapshot.datasetId, rule_set_id: activeSnapshot.ruleSetId, component_id: component,
        mode: 'exploratory', change: { type: changeType, contract_key: changeType === 'incompatible' ? contract : null, description: description || null },
      }) })
      setRun(next); setRiskFilter('All'); setSelectedImpact(next.result.impacts.find(i => i.classification !== 'root')?.component_id || component)
      window.history.replaceState(null, '', `#run=${next.id}`)
    } catch (e) { setError(describeError(e)) }
    finally { setBusy(false) }
  }
  const current = run?.result.impacts.find(i => i.component_id === selectedImpact)
  const visibleImpacts = run?.result.impacts.filter(i => riskFilter === 'All' || i.risk_label === riskFilter) || []
  const witnessDetails = current?.risk_edge_path.map(id => graph?.dependencies.find(edge => edge.edge_id === id)).filter((edge): edge is Edge => Boolean(edge)) || []
  return <main id="main">
      <section className="intro"><div><p className="eyebrow">PS-04 / BEFORE IT BREAKS</p><h1>One change.<br /><span>The whole picture.</span></h1><p className="lede">Trace the dependencies. Understand the exposure. Know what to test next.</p></div><div className="intro-aside"><span className="workspace-kicker">ANALYSIS WORKSPACE / 01</span><p>Every path has a reason.<br />Every result has its evidence.</p><button className="refresh" onClick={reload}>Refresh dataset <span>↻</span></button></div></section>
      {graph && activeSnapshot && (
        <aside className="dataset-status">
          <strong>Dataset ready · Simulation mode</strong>
          <details>
            <summary>About these results</summary>
            <p>R2 treats “Schema incompatible” as a Data contract change on the first hop. Later hops follow every downstream contract type.</p>
            <p>R5 displays the strongest supported path, ordered High, Degraded, then Uncertain. An uncertain alternative stays visible with its evidence.</p>
            <p>Exposure identifies components to test before release. Official scoring requires the organizers’ expected results.</p>
            <p className="snapshot-meta">Dataset {activeSnapshot.datasetId} · Rule set {activeSnapshot.ruleSetId}{activeSnapshot.datasetId !== setup?.default_dataset_id && ' · Historical snapshot'}</p>
          </details>
        </aside>
      )}
      {error && <div className="error" role="alert"><strong>Action needs attention</strong><p>{error}</p><button onClick={reload}>Retry connection</button></div>}
      {!graph && !error && <p className="loading" role="status">Loading components and dependencies…</p>}
      {graph && <>
        <section className="metrics"><div className="metric"><strong>{graph.components.length}</strong><span>Components</span></div><div className="metric"><strong>{graph.dependencies.length}</strong><span>Dependencies</span></div><div className="metric"><strong>{practice.length}</strong><span>Practice changes</span></div><div className="metric"><strong>{run?.result.counts.affected_downstream ?? '—'}</strong><span>Downstream exposed</span></div></section>
        <div className="simulation-grid">
          <section className="panel"><p className="eyebrow">01 / CHANGE</p><h2>Propose a change</h2><form onSubmit={simulate} className="change-form">
            <label>Use a practice change<select defaultValue="" onChange={e => selectPractice(e.target.value)}><option value="">Manual change</option>{practice.map(p => <option key={p.change_id} value={p.change_id}>{p.change_id} · {name(p.component_id)}</option>)}</select></label>
            <label>Changed component<select value={component} onChange={e => { setComponent(e.target.value); clearRun() }}>{graph.components.map(c => <option key={c.id} value={c.id}>{c.name} ({c.id})</option>)}</select></label>
            <label>Change type<select value={changeType} onChange={e => { setChangeType(e.target.value as Change['type']); clearRun() }}><option value="unavailable">Unavailable</option><option value="incompatible">Incompatible contract</option></select></label>
            {changeType === 'incompatible' && <label>Contract<select value={contract} onChange={e => { setContract(e.target.value as NonNullable<Change['contract_key']>); clearRun() }}>{['API', 'Data', 'Event', 'Auth'].map(c => <option key={c}>{c}</option>)}</select></label>}
            <label>Description (optional)<textarea value={description} onChange={e => { setDescription(e.target.value); clearRun() }} maxLength={2000} rows={3} placeholder="What will change?" /></label>
            <button className="primary" disabled={busy || !component}>{busy ? 'Analysing…' : 'Run impact analysis'}</button>
          </form></section>
          <section className="panel graph-panel"><div className="panel-heading"><div><p className="eyebrow">02 / TOPOLOGY</p><h2>Dependency graph</h2></div><span className="subtle-badge">Provider → consumer</span></div><ImpactGraph graph={graph} run={run} selected={run?.request.component_id || component} onSelect={id => { if (run) { if (run.result.impacts.some(impact => impact.component_id === id)) setSelectedImpact(id) } else setComponent(id) }} /></section>
        </div>
        {run && <div className="results-grid"><section className="panel"><div className="panel-heading"><div><p className="eyebrow">03 / RESULTS</p><h2>Potentially affected components</h2></div><a className="export-link" href={`/api/v1/simulations/${run.id}/export.csv`}>Export exploratory CSV</a></div><p className="muted">Saved run · {run.result.counts.direct} direct · {run.result.counts.indirect} indirect · root included in total</p><div className="result-filter"><label>Show risk <select value={riskFilter} onChange={e => setRiskFilter(e.target.value)}>{['All', 'High', 'Degraded', 'Uncertain'].map(label => <option key={label}>{label}</option>)}</select></label><span>Visible {visibleImpacts.length} of {run.result.impacts.length}; analysis totals stay unchanged</span></div><div className="result-table-wrap"><table><caption className="sr-only">Impact results. Activate a component button to inspect its evidence and witness path.</caption><thead><tr><th>Component</th><th>Path</th><th>Risk label</th><th>Evidence gap</th></tr></thead><tbody>{visibleImpacts.map(i => <tr key={i.component_id} className={selectedImpact === i.component_id ? 'selected-row' : ''}><td><button className="row-button" aria-pressed={selectedImpact === i.component_id} aria-controls="impact-explanation" onClick={() => setSelectedImpact(i.component_id)}>{name(i.component_id)}</button></td><td>{i.classification} · {i.minimum_depth} {i.minimum_depth === 1 ? 'hop' : 'hops'}</td><td><span className={`risk risk-${i.risk_label.toLowerCase()}`}>{i.risk_label}</span></td><td>{i.uncertainty_any ? 'Possible' : '—'}</td></tr>)}</tbody></table>{visibleImpacts.length === 0 && <p className="empty-results" role="status">No components match this display filter.</p>}</div></section>
          <aside id="impact-explanation" className="panel explanation" aria-live="polite"><p className="eyebrow">04 / WHY</p><h2>{current ? name(current.component_id) : 'Select a result'}</h2>{current && <><p>{current.reason}</p><dl><dt>Risk witness edge IDs</dt><dd>{current.risk_edge_path.join(' → ') || 'Changed root'}</dd><dt>Relationship details</dt><dd>{witnessDetails.length ? witnessDetails.map(e => <div key={e.edge_id} className="witness-detail">{e.edge_id}: {name(e.provider_id)} → {name(e.consumer_id)} · {e.dependency_kind} · {e.contract_key || 'missing scope'} · {e.evidence} · {e.origin}</div>) : 'Changed root'}</dd><dt>Source rows</dt><dd>{current.source_ids.join(', ') || 'Root change'}</dd><dt>Evidence strength</dt><dd>{current.evidence_strength}</dd><dt>Known-path risk</dt><dd>{current.known_risk || 'None established'}</dd><dt>Uncertainty on any path</dt><dd>{current.uncertainty_any ? 'Yes — inspect missing/inferred relationships' : 'No under mapped rules'}</dd>{current.uncertainty_any && <><dt>Uncertain alternative edge IDs</dt><dd>{current.uncertain_edge_path?.join(' → ') || 'Not captured in this saved run'}</dd><dt>Uncertain path source rows</dt><dd>{current.uncertain_source_ids?.join(', ') || 'Not captured in this saved run'}</dd></>}<dt>Recommended check</dt><dd>{current.recommended_action}</dd></dl></>}{run.result.warnings.map(w => <p className="warning" key={w}>{w}</p>)}<details className="fingerprint"><summary>Run ID</summary><code>{run.id}</code></details></aside></div>}
        {gaps && <section className="panel evidence-panel"><div><p className="eyebrow">05 / EVIDENCE GAPS</p><h2>Declared relationships versus sampled telemetry</h2><p className="muted">{gaps.interpretation}</p></div><div><strong>{gaps.counts.observed_undeclared}</strong><span>Observed without declaration</span></div><div><strong>{gaps.counts.declared_not_seen_in_sample}</strong><span>Declared, not seen in sample</span></div>{gaps.declared_not_seen_in_sample.map(item => <p key={item.edge_ids.join(',')} className="gap-item">{name(item.provider_id)} → {name(item.consumer_id)} · {item.edge_ids.join(', ')}</p>)}{gaps.observed_undeclared.map(item => <p key={item.source_ids.join(',')} className="gap-item">Candidate: {name(item.provider_id)} → {name(item.consumer_id)} · {item.source_ids.length} observations</p>)}</section>}
        <footer><span>ImpactLens / deterministic change impact analysis</span><span>Rule preview, not official benchmark validation</span></footer>
      </>}
  </main>
}

export default function App() {
  const github = new URLSearchParams(window.location.search).get('mode') === 'github'
  return <div className="workspace">
    <a className="skip-link" href="#main">Skip to analysis</a>
    <header className="topbar"><a className="brand" href="/" aria-label="ImpactLens home"><svg className="brand-symbol" viewBox="0 0 48 48" aria-hidden="true"><rect width="48" height="48" rx="13" fill="#ff5a0a"/><path d="M30 30L39 39" stroke="#1f2126" strokeWidth="5.5" strokeLinecap="round"/><circle cx="21" cy="21" r="13.5" fill="#1f2126" stroke="#fff" strokeWidth="2.5"/><path d="M15 22L23 15M15 22L26 26" stroke="#fff" strokeWidth="1.8"/><circle cx="15" cy="22" r="3.4" fill="#ff5a0a"/><circle cx="23" cy="15" r="2.6" fill="#fff"/><circle cx="26" cy="26" r="2.6" fill="#fff"/></svg><span>Impact<em>Lens</em></span></a><nav className="workspace-nav" aria-label="Main navigation"><a href="/">Overview</a><a href="/workspace.html" aria-current={github ? undefined : 'page'}>Workspace</a><a href="/workspace.html?mode=github" aria-current={github ? 'page' : undefined}>GitHub</a></nav><span className="local-label"><span /> {github ? 'Source import analysis' : 'Pre-change simulation'}</span></header>
    {github ? <GitHubWorkspace /> : <SimulationWorkspace />}
  </div>
}
