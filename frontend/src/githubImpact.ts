export type RepositorySnapshot = {
  repository: string
  commit: string
  files: { path: string; digest: string }[]
  dependencies: SourceImport[]
  unreadable_paths: string[]
}

export type SourceImport = { provider: string; consumer: string; line: number }
export type FileChange = { path: string; kind: 'Added' | 'Modified' | 'Removed' }
export type FileImpact = { path: string; depth: number; via?: SourceImport }

export function compareFiles(previous: RepositorySnapshot, current: RepositorySnapshot): FileChange[] {
  const before = new Map(previous.files.map(file => [file.path, file.digest]))
  const after = new Map(current.files.map(file => [file.path, file.digest]))
  const paths = [...new Set([...before.keys(), ...after.keys()])].sort()
  return paths.flatMap<FileChange>(path => {
    if (!before.has(path)) return [{ path, kind: 'Added' }]
    if (!after.has(path)) return [{ path, kind: 'Removed' }]
    if (before.get(path) !== after.get(path)) return [{ path, kind: 'Modified' }]
    return []
  })
}

export function traceImpact(snapshot: RepositorySnapshot, roots: string[]): FileImpact[] {
  const paths = new Set(snapshot.files.map(file => file.path))
  const next = new Map<string, SourceImport[]>()
  for (const edge of snapshot.dependencies) {
    const entries = next.get(edge.provider)
    if (entries) entries.push(edge)
    else next.set(edge.provider, [edge])
  }
  const queue = [...new Set(roots)].filter(path => paths.has(path)).map(path => ({ path, depth: 0 } as FileImpact))
  const seen = new Set(queue.map(row => row.path))
  for (let index = 0; index < queue.length; index++) {
    const current = queue[index]
    for (const edge of next.get(current.path) ?? []) {
      if (seen.has(edge.consumer)) continue
      seen.add(edge.consumer)
      queue.push({ path: edge.consumer, depth: current.depth + 1, via: edge })
    }
  }
  return queue
}

export function importId(edge: SourceImport) {
  return JSON.stringify([edge.provider, edge.consumer])
}

export function sourceUrl(snapshot: RepositorySnapshot, path: string, line?: number) {
  const encoded = path.split('/').map(encodeURIComponent).join('/')
  return `https://github.com/${snapshot.repository}/blob/${snapshot.commit}/${encoded}${line ? `#L${line}` : ''}`
}
