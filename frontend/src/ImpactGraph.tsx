import { useEffect, useRef, useState } from 'react'
import cytoscape from 'cytoscape'
import type { Core } from 'cytoscape'

type Graph = {
  components: { id: string; name: string }[]
  dependencies: { edge_id: string; provider_id: string; consumer_id: string; contract_key: string | null; dependency_kind: string; origin: string; evidence: string }[]
}
type Run = {
  id: string
  roots?: string[]
  result: { impacts: { component_id: string; risk_label: string; risk_edge_path: string[]; uncertain_edge_path?: string[] }[] }
}

/** Keep small results readable instead of enlarging two nodes to fill the canvas. */
function fitGraph(cy: Core) {
  if (cy.destroyed() || !cy.nodes().length) return
  cy.resize()
  cy.fit(cy.elements(), 48)
  cy.zoom(Math.min(cy.zoom(), 1))
  cy.center()
}

export default function ImpactGraph({ graph, run, selected, onSelect, repository = false }: {
  graph: Graph; run: Run | null; selected: string; onSelect: (id: string) => void; repository?: boolean
}) {
  const host = useRef<HTMLDivElement>(null)
  const instance = useRef<Core | null>(null)
  const selectHandler = useRef(onSelect)
  const selectedRef = useRef(selected)
  const [expandedRunId, setExpandedRunId] = useState<string | null>(null)
  const [large, setLarge] = useState(false)
  const [zoom, setZoom] = useState(100)
  const showAll = Boolean(run && expandedRunId === run.id)
  const focus = Boolean(run && !showAll)
  const impacts = new Set(run?.result.impacts.map(i => i.component_id) || [])
  const paths = new Set(run?.result.impacts.flatMap(i => [...i.risk_edge_path, ...(i.uncertain_edge_path || [])]) || [])
  const nodeCount = focus ? graph.components.filter(c => impacts.has(c.id)).length : graph.components.length
  const edgeCount = focus ? graph.dependencies.filter(e => paths.has(e.edge_id)).length : graph.dependencies.length

  useEffect(() => { selectHandler.current = onSelect }, [onSelect])
  useEffect(() => { selectedRef.current = selected }, [selected])

  useEffect(() => {
    if (!host.current) return
    const roots = new Set(run?.roots ?? [selectedRef.current])
    const impacted = new Map(run?.result.impacts.map(i => [i.component_id, i.risk_label]) || [])
    const witness = new Set(run?.result.impacts.flatMap(i => i.risk_edge_path) || [])
    const uncertain = new Set(run?.result.impacts.flatMap(i => i.uncertain_edge_path || []) || [])
    const nodes = graph.components.filter(c => !focus || impacted.has(c.id))
    const cy = cytoscape({
      container: host.current,
      elements: [
        ...nodes.map(c => ({
          data: { id: c.id, label: repository
            ? c.name + (impacted.has(c.id) ? '\n' + impacted.get(c.id) : '')
            : c.name + '\n' + c.id + (impacted.has(c.id) ? ' · ' + impacted.get(c.id) : '') },
          classes: roots.has(c.id) ? 'root' : impacted.has(c.id) ? 'affected' : '',
        })),
        ...graph.dependencies.filter(e => !focus || witness.has(e.edge_id) || uncertain.has(e.edge_id)).map(e => ({
          data: { id: e.edge_id, source: e.provider_id, target: e.consumer_id, label: e.contract_key || '?' },
          classes: [e.dependency_kind, e.origin, witness.has(e.edge_id) ? 'witness' : '', uncertain.has(e.edge_id) && !witness.has(e.edge_id) ? 'uncertain-witness' : ''].join(' '),
        })),
      ],
      style: [
        { selector: 'node', style: { shape: 'round-rectangle', width: 142, height: 54, label: 'data(label)', 'font-family': 'Inter, system-ui, sans-serif', 'font-size': 12, 'font-weight': 500, color: '#303b46', 'text-wrap': 'wrap', 'text-max-width': '130px', 'text-valign': 'center', 'text-halign': 'center', 'background-color': '#f0f5f8', 'border-color': '#b8cbd5', 'border-width': 1.5, 'overlay-opacity': 0 } },
        { selector: 'node.root', style: { 'background-color': '#fff0e7', 'border-color': '#ff5a0a', 'border-width': 2.5, color: '#8c350b', 'font-weight': 700 } },
        { selector: 'node.affected', style: { 'background-color': '#fff8e8', 'border-color': '#d3ad58' } },
        { selector: 'node:selected', style: { 'border-color': '#ff5a0a', 'border-width': 3 } },
        { selector: 'edge', style: { width: 1.5, 'line-color': '#b4c3ce', 'target-arrow-color': '#b4c3ce', 'target-arrow-shape': 'triangle', 'arrow-scale': 1, 'curve-style': 'bezier', opacity: .75 } },
        { selector: 'edge.soft', style: { 'line-style': 'dashed' } },
        { selector: 'edge.unknown', style: { 'line-style': 'dotted' } },
        { selector: 'edge.telemetry', style: { 'line-color': '#7194b6', 'target-arrow-color': '#7194b6' } },
        { selector: 'edge.manual', style: { 'line-color': '#9b78a5', 'target-arrow-color': '#9b78a5' } },
        { selector: 'edge.witness', style: { width: 2.5, 'line-color': '#e76623', 'target-arrow-color': '#e76623', opacity: 1 } },
        { selector: 'edge.uncertain-witness', style: { width: 2.5, 'line-color': '#8068a3', 'target-arrow-color': '#8068a3', 'line-style': 'dotted', opacity: 1 } },
      ],
      layout: focus
        ? { name: 'breadthfirst', directed: true, roots: [...roots], spacingFactor: 1.1, avoidOverlap: true, nodeDimensionsIncludeLabels: true, animate: false, fit: false }
        : { name: 'cose', animate: false, randomize: false, nodeDimensionsIncludeLabels: true, nodeRepulsion: () => 220000, idealEdgeLength: () => 180, componentSpacing: 150, fit: false },
      minZoom: .04, maxZoom: 2, wheelSensitivity: .2,
    })
    instance.current = cy
    cy.on('tap', 'node', event => selectHandler.current(event.target.id()))
    cy.on('zoom', () => setZoom(Math.round(cy.zoom() * 100)))
    fitGraph(cy)
    let frame = 0
    const observer = new ResizeObserver(() => {
      cancelAnimationFrame(frame)
      frame = requestAnimationFrame(() => fitGraph(cy))
    })
    observer.observe(host.current)
    return () => {
      observer.disconnect()
      cancelAnimationFrame(frame)
      instance.current = null
      cy.destroy()
    }
  }, [graph, run, focus, repository])

  useEffect(() => {
    const cy = instance.current
    if (!cy || cy.destroyed()) return
    cy.nodes('.root').removeClass('root')
    for (const root of run?.roots ?? [selected]) cy.getElementById(root).addClass('root')
  }, [selected, graph, run, focus])

  function changeZoom(factor: number) {
    const cy = instance.current
    if (!cy) return
    cy.zoom({
      level: Math.max(cy.minZoom(), Math.min(cy.maxZoom(), cy.zoom() * factor)),
      renderedPosition: { x: cy.width() / 2, y: cy.height() / 2 },
    })
  }

  return <div className={'impact-graph' + (large ? ' impact-graph-large' : '')}>
    <div className="graph-toolbar">
      <div className="graph-view-label"><span className="graph-live-dot" /><span>{focus ? 'Impact paths' : 'Full topology'}</span><span className="graph-count">{nodeCount} {repository ? (nodeCount === 1 ? 'file' : 'files') : (nodeCount === 1 ? 'component' : 'components')} · {edgeCount} {edgeCount === 1 ? 'link' : 'links'}</span></div>
      <div className="graph-view-actions">
        {run && <button type="button" aria-pressed={showAll} onClick={() => setExpandedRunId(showAll ? null : run.id)}>{showAll ? 'Focus on impact' : 'Show full graph'}</button>}
        <button type="button" aria-expanded={large} onClick={() => setLarge(v => !v)}>{large ? 'Compact view' : 'Larger view'}</button>
      </div>
    </div>
    <div className="graph-stage">
      <div ref={host} className="graph-canvas" role="img" aria-label={repository
        ? 'Directed imported file to importer graph. Use the file selector or import table for keyboard access.'
        : 'Directed provider to consumer dependency graph. Drag to pan, pinch or use zoom buttons. Use the Changed component selector as a keyboard alternative.'} />
      {!nodeCount && <p className="graph-empty" role="status">No components in this view.</p>}
      <div className="graph-zoom" role="group" aria-label="Graph zoom controls">
        <button type="button" onClick={() => changeZoom(1.25)} aria-label="Zoom in">+</button>
        <output aria-label="Graph zoom level">{zoom}%</output>
        <button type="button" onClick={() => changeZoom(.8)} aria-label="Zoom out">−</button>
        <span className="graph-control-divider" />
        <button type="button" onClick={() => instance.current && fitGraph(instance.current)} aria-label="Fit graph to view">Fit</button>
      </div>
      <span className="graph-pan-hint" aria-hidden="true">Drag to pan · pinch to zoom</span>
    </div>
    <div className="graph-legend" aria-label="Graph legend">
      <span><i className="graph-key graph-key-root" />{repository ? 'Changed file' : 'Changed root'}</span>
      <span><i className="graph-key graph-key-exposed" />{repository ? 'Potentially affected' : 'Exposed'}</span>
      <span><i className="graph-line graph-line-witness" />{repository ? 'Import path' : 'Strongest path'}</span>
      {!repository && <>
        <span><i className="graph-line graph-line-uncertain" />Uncertain alternative</span>
        <details><summary>Relationship styles</summary><div className="graph-style-legend"><span><i className="graph-line" />Hard</span><span><i className="graph-line graph-line-soft" />Soft</span><span><i className="graph-line graph-line-unknown" />Unknown</span><span>Blue: telemetry · purple: manual</span></div></details>
      </>}
    </div>
    <p className="graph-help">{repository
      ? 'Arrows point from the imported file to the file that imports it.'
      : 'Select an exposed node to inspect its result. Use the Changed component field to propose a different change. Result rows provide paths and evidence without using the graph.'}</p>
  </div>
}
