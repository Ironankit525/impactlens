import assert from 'node:assert/strict'
import test from 'node:test'
import { compareFiles, sourceUrl, traceImpact } from '../src/githubImpact.ts'
import type { RepositorySnapshot } from '../src/githubImpact.ts'

const before: RepositorySnapshot = {
  repository: 'acme/demo',
  commit: 'a'.repeat(40),
  files: [
    { path: 'old.py', digest: 'a' },
    { path: 'service.py', digest: 'b' },
    { path: 'main.py', digest: 'c' },
  ],
  dependencies: [
    { provider: 'old.py', consumer: 'service.py', line: 3 },
    { provider: 'service.py', consumer: 'main.py', line: 8 },
    { provider: 'main.py', consumer: 'service.py', line: 9 },
  ],
  unreadable_paths: [],
}

test('traces direct and indirect consumers through cycles exactly once', () => {
  assert.deepEqual(traceImpact(before, ['old.py', 'old.py', 'unknown']), [
    { path: 'old.py', depth: 0 },
    { path: 'service.py', depth: 1, via: before.dependencies[0] },
    { path: 'main.py', depth: 2, via: before.dependencies[1] },
  ])
  assert.deepEqual(traceImpact(before, ['old.py', 'service.py']).map(row => row.depth), [0, 0, 1])
})

test('detects added, modified and removed files and traces removals on the prior commit', () => {
  const current = {
    ...before,
    commit: 'b'.repeat(40),
    files: [before.files[2], { path: 'new.py', digest: 'd' }, { path: 'service.py', digest: 'e' }],
    dependencies: before.dependencies.slice(1),
  }
  assert.deepEqual(compareFiles(before, current), [
    { path: 'new.py', kind: 'Added' },
    { path: 'old.py', kind: 'Removed' },
    { path: 'service.py', kind: 'Modified' },
  ])
  assert.equal(traceImpact(current, ['old.py']).length, 0)
  assert.equal(traceImpact(before, ['old.py']).length, 3)
  assert.deepEqual(compareFiles(current, current), [])
})

test('links source lines to the immutable commit and escapes path segments', () => {
  assert.equal(sourceUrl(before, 'src/a #.py', 7),
    'https://github.com/acme/demo/blob/' + before.commit + '/src/a%20%23.py#L7')
})
