import { useMemo, useState } from 'react'
import type { FormEvent } from 'react'
import ImpactGraph from './ImpactGraph'
import { compareFiles, importId, sourceUrl, traceImpact } from './githubImpact'
import type { RepositorySnapshot, SourceImport } from './githubImpact'

function ImportLink({ snapshot, edge }: { snapshot: RepositorySnapshot; edge: SourceImport }) {
  return <a href={sourceUrl(snapshot, edge.consumer, edge.line)} target="_blank" rel="noreferrer">
    {edge.consumer}:{edge.line}
  </a>
}

export default function GitHubWorkspace() {
  const [url, setUrl] = useState('')
  const [current, setCurrent] = useState<RepositorySnapshot | null>(null)
  const [previous, setPrevious] = useState<RepositorySnapshot | null>(null)
  const [revision, setRevision] = useState<'current' | 'previous'>('current')
  const [changedFile, setChangedFile] = useState('')
  const [previewFile, setPreviewFile] = useState('')
  const [compare, setCompare] = useState(false)
  const [busy, setBusy] = useState(false)
  const [error, setError] = useState('')

  const snapshot = revision === 'previous' ? previous : current
  const changes = useMemo(() => previous && current ? compareFiles(previous, current) : [], [previous, current])
  const graph = useMemo(() => snapshot && ({
    components: snapshot.files.map(({ path }) => ({ id: path, name: path })),
    dependencies: snapshot.dependencies.map(edge => ({
      edge_id: importId(edge), provider_id: edge.provider, consumer_id: edge.consumer,
      contract_key: 'Import', dependency_kind: 'import', origin: 'source', evidence: 'Static import',
    })),
  }), [snapshot])
  const impacts = useMemo(() => {
    if (!snapshot) return []
    const roots = compare ? changes.map(change => change.path) : previewFile ? [previewFile] : []
    return traceImpact(snapshot, roots)
  }, [compare, changes, previewFile, snapshot])
  const graphRun = useMemo(() => {
    if (!snapshot || !impacts.length) return null
    return {
      id: JSON.stringify([snapshot.commit, impacts.filter(row => row.depth === 0).map(row => row.path)]),
      roots: impacts.filter(row => row.depth === 0).map(row => row.path),
      result: { impacts: impacts.map(row => ({
        component_id: row.path,
        risk_label: row.depth === 0 ? 'Changed' : row.depth === 1 ? 'Direct' : 'Indirect',
        risk_edge_path: row.via ? [importId(row.via)] : [],
      })) },
    }
  }, [impacts, snapshot])
  const affected = impacts.filter(row => row.depth > 0)

  async function scan(repositoryUrl: string) {
    setBusy(true)
    setError('')
    try {
      const response = await fetch('/api/v1/github/scan', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ url: repositoryUrl }),
      })
      const body = await response.json()
      if (!response.ok) throw new Error(typeof body.detail === 'string' ? body.detail : 'Enter a valid GitHub repository URL.')
      const next: RepositorySnapshot = body
      const baseline = current?.repository.toLowerCase() === next.repository.toLowerCase() ? current : null
      setPrevious(baseline)
      setCurrent(next)
      setUrl(`https://github.com/${next.repository}`)
      setChangedFile(next.files[0]?.path ?? '')
      setPreviewFile('')
      setCompare(Boolean(baseline))
      const detected = baseline ? compareFiles(baseline, next) : []
      setRevision(detected.length > 0 && detected.every(file => file.kind === 'Removed') ? 'previous' : 'current')
    } catch (err) {
      setError(err instanceof Error ? err.message : 'The repository scan failed.')
    } finally {
      setBusy(false)
    }
  }

  function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault()
    void scan(url.trim())
  }

  return <main id="main">
    <section className="intro">
      <div>
        <h1>GitHub <span>dependencies.</span></h1>
        <p className="lede">Scan a public repository, pick a file, and see what could be affected by a change.</p>
      </div>
    </section>
    <section className="panel github-section github-scan-panel">
      <h2>Scan repository</h2>
      <form className="github-scan-form" onSubmit={submit}>
        <label>Public GitHub repository
          <input type="url" value={url} onChange={event => setUrl(event.target.value)} required
            placeholder="https://github.com/owner/repo" maxLength={230} disabled={busy} />
        </label>
        <button className="primary" disabled={busy}>{busy ? 'Scanning…' : 'Scan repository'}</button>
      </form>
      {error && <p className="error" role="alert">{error}</p>}
      <p className="muted">Covers in-repository imports in Python and JavaScript/TypeScript. Source files are read without executing repository code.</p>
      {current && <div className="github-snapshot">
        <a href={`https://github.com/${current.repository}/tree/${current.commit}`} target="_blank" rel="noreferrer">
          {current.repository} · {current.commit.slice(0, 7)}
        </a>
        <button className="refresh" type="button" disabled={busy}
          onClick={() => void scan(`https://github.com/${current.repository}`)}>Refresh and compare</button>
      </div>}
    </section>

    {current && snapshot && graph && <>
      {previous && <section className="panel github-section">
        <h2>Changes since last scan</h2>
        <p className="muted">{previous.commit.slice(0, 7)} → {current.commit.slice(0, 7)}</p>
        {!changes.length && <p>No supported source files changed between these scans.</p>}
        {changes.length > 0 && <>
          <ul className="github-file-list">
            {changes.map(change => <li key={change.path}><strong>{change.kind}</strong> {change.path}</li>)}
          </ul>
          <div className="change-form github-actions">
            <label>View commit
              <select value={revision} onChange={event => {
                const next = event.target.value === 'previous' ? previous : current
                setRevision(next === previous ? 'previous' : 'current')
                setChangedFile(next.files[0]?.path ?? '')
                setPreviewFile('')
                setCompare(true)
              }}>
                <option value="current">Current commit · {current.commit.slice(0, 7)}</option>
                <option value="previous">Previous commit · {previous.commit.slice(0, 7)}</option>
              </select>
            </label>
            <button type="button" className="refresh" onClick={() => setCompare(true)}>Trace scanned changes</button>
          </div>
          <p className="muted">Select the previous commit to trace consumers of removed files.</p>
        </>}
      </section>}

      <div className="simulation-grid">
        <section className="panel">
          <h2>Preview a file change</h2>
          <form className="change-form" onSubmit={event => {
            event.preventDefault()
            setCompare(false)
            setPreviewFile(changedFile)
          }}>
            <label>Changed file
              <select value={changedFile} onChange={event => setChangedFile(event.target.value)}>
                {snapshot.files.map(file => <option key={file.path} value={file.path}>{file.path}</option>)}
              </select>
            </label>
            <button className="primary" disabled={!changedFile}>Trace file impact</button>
          </form>
          {snapshot.unreadable_paths.length > 0 && <details className="github-unreadable">
            <summary>{snapshot.unreadable_paths.length} source files could not be parsed</summary>
            <ul className="github-file-list">{snapshot.unreadable_paths.map(path => <li key={path}>{path}</li>)}</ul>
          </details>}
        </section>
        <section className="panel graph-panel">
          <h2>Repository dependency graph</h2>
          <ImpactGraph graph={graph} run={graphRun} selected={changedFile} onSelect={setChangedFile} repository />
        </section>
      </div>

      {(compare || previewFile) && <section className="panel github-section github-impact" aria-live="polite">
        <h2>Potentially affected files</h2>
        <p className="muted">{impacts.length - affected.length} changed · {affected.filter(row => row.depth === 1).length} direct · {affected.filter(row => row.depth > 1).length} indirect · commit {snapshot.commit.slice(0, 7)}</p>
        {!affected.length && <p>No downstream imports were resolved for this selection.</p>}
        {affected.length > 0 && <div className="result-table-wrap"><table>
          <thead><tr><th>File</th><th>Distance</th><th>Imported file</th><th>Source evidence</th></tr></thead>
          <tbody>{affected.map(row => row.via && <tr key={row.path}>
            <td>{row.path}</td>
            <td>{row.depth === 1 ? 'Direct' : `Indirect · ${row.depth} hops`}</td>
            <td>{row.via.provider}</td>
            <td><ImportLink snapshot={snapshot} edge={row.via} /></td>
          </tr>)}</tbody>
        </table></div>}
      </section>}

      <section className="panel github-section">
        <details>
          <summary>Resolved imports · {snapshot.dependencies.length} links</summary>
          {snapshot.dependencies.length > 0 && <div className="result-table-wrap"><table>
            <thead><tr><th>Imported file</th><th>Importer and line</th></tr></thead>
            <tbody>{snapshot.dependencies.map(edge => <tr key={importId(edge)}>
              <td>{edge.provider}</td><td><ImportLink snapshot={snapshot} edge={edge} /></td>
            </tr>)}</tbody>
          </table></div>}
        </details>
      </section>
    </>}
  </main>
}
