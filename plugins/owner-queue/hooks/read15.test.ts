import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code/testing'

// #473: the pane reads the queue on a timer, every 15 seconds (it was 5).

const OWN = '.claude/memory/NEEDS-OWNER.md'
const OWN_FILE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-1
`

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

function world(on: On) {
  const reads = { queue: 0 }
  const time = mock.clock(on, { now: Date.UTC(2026, 11, 26, 12, 0, 0) })
  mock.env(on, { USERPROFILE: 'C:/home' })
  mock.store(on)
  const key = (path: string) => {
    const slashed = path.replaceAll('\\', '/')

    return slashed.endsWith(`/${OWN}`) ? OWN : slashed
  }
  on('fs.read', ($$, e) => {
    if (key(e.path) !== OWN) throw new Error('missing')
    reads.queue++

    return { value: OWN_FILE }
  })
  on('fs.stat', ($$, e) => {
    if (key(e.path) !== OWN) throw new Error('missing')

    return {
      value: { kind: 'file' as const, size: OWN_FILE.length, mtimeMs: 0, isLink: false, version: 1 },
    }
  })
  on('fs.write', () => ({ value: undefined }))
  on('fs.exists', ($$, e) => ({ value: key(e.path) === OWN }))
  on('fs.list', () => {
    throw new Error('ENOENT')
  })
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: 'session-1' }))
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('command.register', () => ({ value: undefined }))
  on('session.start', ($$, e) => ({ cwd: e.cwd }))

  return { reads, time }
}

test('#344: ten tool calls that are not AskUserQuestion start no read; the timer does', async ($, on) => {
  const w = world(on)
  on('tool.call', () => ({ result: {} }))
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  await $.ui.mount({ ...PANE, surface: 'terminal' })
  const start = w.reads.queue

  for (let i = 0; i < 10; i++) await $.tool.call({ tool: 'Read', path: 'x' } as never)
  expect(w.reads.queue).toBe(start)

  await w.time.advance(15000)
  expect(w.reads.queue).toBeGreaterThan(start)
})

test('#344: an AskUserQuestion in the main thread starts one read, and one of a subagent starts none', async ($, on) => {
  const w = world(on)
  on('tool.call', () => ({ result: {} }))
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  await $.ui.mount({ ...PANE, surface: 'terminal' })
  const questions = [{ question: 'Which?', header: 'Pick', options: [] }]

  const start = w.reads.queue
  await $.tool.call({ tool: 'AskUserQuestion', questions, agentId: 'sub-1' } as never)
  expect(w.reads.queue).toBe(start)

  await $.tool.call({ tool: 'AskUserQuestion', questions } as never)
  await w.time.advance(1)
  expect(w.reads.queue).toBeGreaterThan(start)
  await w.time.advance(1000)
})

test('#473: the timer reads the queue every 15 seconds, not sooner', async ($, on) => {
  const w = world(on)
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  await $.ui.mount({ ...PANE, surface: 'terminal' })
  const start = w.reads.queue
  expect(start).toBeGreaterThan(0)

  await w.time.advance(14000)
  expect(w.reads.queue).toBe(start)

  await w.time.advance(1000)
  expect(w.reads.queue).toBeGreaterThan(start)
})
