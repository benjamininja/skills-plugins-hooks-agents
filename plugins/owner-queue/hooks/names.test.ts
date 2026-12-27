import { expect, test } from 'claude-code/testing'
import type { On } from 'claude-code/testing'
import { queueSetting } from './parse'

// A name for a queue (#185): an item of the `queues` setting may be
// `name = path`; the name stands wherever the mod names the queue.

const MINE = 'C:/work/own/.claude/memory/NEEDS-OWNER.md'
const DYN = 'C:/work/dynasty/.claude/memory/NEEDS-OWNER.md'
const THIRD = 'C:/work/third/.claude/memory/NEEDS-OWNER.md'
const NEW = 'C:/new/dynasty/.claude/memory/NEEDS-OWNER.md'
const OLD = 'C:/old/dynasty/.claude/memory/NEEDS-OWNER.md'

const FILE = (title: string) => `# NEEDS-OWNER

## Decisions

### [ ] ${title}
- Options: (a) yes; (b) no
`

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

const options = (found: { props: Record<string, unknown> } | undefined) =>
  (found?.props.options ?? []) as { value: string; label?: string }[]

function world(
  on: On,
  files: Map<string, string>,
  mine = MINE,
  store = new Map<string, unknown>(),
  records = new Map<string, string>(),
  locked = '',
) {
  const toasts: string[] = []
  const sent: string[] = []
  on('store.get', ($$, e) => ({ value: store.get(e.key) }))
  on('store.set', ($$, e) => {
    store.set(e.key, JSON.parse(JSON.stringify(e.value)))

    return { value: undefined }
  })
  on('store.delete', ($$, e) => {
    store.delete(e.key)

    return { value: undefined }
  })
  on('store.keys', () => ({ value: [...store.keys()] }))
  on('clock.now', () => ({ value: Date.UTC(2026, 11, 26, 12, 0, 0) }))
  on('env.get', () => ({ value: 'C:/home' }))
  // A session record by its file name, in the mod's own `sessions` folder.
  const recordOf = (path: string) => {
    const at = path.lastIndexOf('/sessions/')

    return at < 0 ? undefined : path.slice(at + 10)
  }
  on('fs.list', ($$, e) => {
    if (!e.path.replaceAll('\\', '/').endsWith('/sessions') || records.size === 0) throw new Error('ENOENT')

    return {
      value: [...records.keys()].map(name => ({ name, kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false })),
    }
  })
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    const path = e.path.replaceAll('\\', '/')
    const record = recordOf(path)
    const text = record === undefined ? files.get(path) : records.get(record)
    if (text === undefined) throw new Error('missing')

    return { value: text }
  })
  on('fs.write', ($$, e) => {
    const path = e.path.replaceAll('\\', '/')
    if (path === locked) throw new Error('EBUSY')
    const record = recordOf(path)
    if (record === undefined) files.set(path, e.text)
    else records.set(record, e.text)

    return { value: undefined }
  })
  on('fs.exists', ($$, e) => {
    const path = e.path.replaceAll('\\', '/')

    return { value: files.has(path) || (path.endsWith('/sessions') && records.size > 0) }
  })
  on('session.receive', ($$, e) => ({ text: e.text }))
  on('turn.start', ($$, e) => ({ turnId: e.turnId }))
  on('turn.complete', () => ({ text: '' }))
  on('classic.SessionStart', () => ({}))
  on('prompt.compose', () => ({ sections: [] }))
  on('process.run', () => ({
    value: {
      exitCode: 0,
      stdout: `${mine.slice(0, mine.indexOf('/.claude/'))}/.git\n`,
      stderr: '',
    },
  }))
  on('session.id', () => ({ value: 'planner-1' }))
  on('session.end', ($$, e) => ({ sessionId: e.sessionId }))
  on('prompt.submit', ($$, e) => {
    sent.push(e.text)

    return { text: e.text }
  })
  on('classic.UserPromptSubmit', () => ({}))
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', ($$, e) => {
    toasts.push(e.text)

    return { value: undefined }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))

  return { toasts, sent, store }
}

const THREE = () =>
  new Map([
    [MINE, FILE('Own thing')],
    [DYN, FILE('Their thing')],
    [THIRD, FILE('Third thing')],
  ])
const LISTED = [`main = ${MINE}`, `dff = ${DYN}`, THIRD]

test(
  'a session in each of two projects shows the same names, its own first; a plain path and a named one sit side by side',
  { options: { queues: LISTED } },
  async ($, on) => {
    world(on, THREE())
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(options(await ui.find({ key: 'project' })).map(one => one.value)).toEqual(['all', MINE, DYN, THIRD])
    expect(await ui.find({ text: /^main$/ })).toBeDefined()
    expect(await ui.find({ text: /^dff$/ })).toBeDefined()
    expect(await ui.find({ text: /^third$/ })).toBeDefined()
    expect(options(await ui.find({ key: 'project' }))[2].label).toContain('dff')
    await ui.unmount()
  },
)

test(
  'the same names from the other project, its own queue first',
  { options: { queues: LISTED } },
  async ($, on) => {
    world(on, THREE(), DYN)
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(options(await ui.find({ key: 'project' })).map(one => one.value)).toEqual(['all', DYN, MINE, THIRD])
    expect(await ui.find({ text: /^main$/ })).toBeDefined()
    expect(await ui.find({ text: /^dff$/ })).toBeDefined()
    await ui.unmount()
  },
)

test(
  'the own queue has its folder name when it is not in the list',
  { options: { queues: [`dff = ${DYN}`] } },
  async ($, on) => {
    world(on, THREE())
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await ui.find({ text: /^own$/ })).toBeDefined()
    expect(await ui.find({ text: /^dff$/ })).toBeDefined()
    await ui.unmount()
  },
)

test(
  'a name that is not allowed gives the folder name, and the path still counts',
  { options: { queues: [`bad_name! = ${DYN}`, `${'x'.repeat(25)} = ${THIRD}`] } },
  async ($, on) => {
    const { toasts } = world(on, THREE())
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await ui.find({ text: /^dynasty$/ })).toBeDefined()
    expect(await ui.find({ text: /^third$/ })).toBeDefined()
    expect(toasts.filter(one => /used twice/.test(one))).toHaveLength(0)
    await ui.unmount()
  },
)

test(
  'a name used twice, in any case, gives both queues their folder name, with one toast',
  { options: { queues: [`Dff = ${DYN}`, `dFF = ${THIRD}`] } },
  async ($, on) => {
    const { toasts } = world(on, THREE())
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'refresh' })
    expect(await ui.find({ text: /^dynasty$/ })).toBeDefined()
    expect(await ui.find({ text: /^third$/ })).toBeDefined()
    expect(toasts.filter(one => /used twice/.test(one))).toHaveLength(1)
    await ui.unmount()
  },
)

test('queueSetting reads a path, a name and a path, and leaves anything else as it was', () => {
  const read = queueSetting([
    'C:\\a\\NEEDS-OWNER.md',
    'dff = C:/b/NEEDS-OWNER.md',
    'C:/c=d/NEEDS-OWNER.md',
    'x = not/absolute',
    7,
  ])
  expect(read.files).toEqual([
    { file: 'C:/a/NEEDS-OWNER.md' },
    { file: 'C:/b/NEEDS-OWNER.md', name: 'dff' },
    { file: 'C:/c=d/NEEDS-OWNER.md' },
  ])
  expect(read.isClash).toBe(false)
})

test(
  'the name stands in both texts of Bring to chat',
  { options: { queues: [`main = ${MINE}`] } },
  async ($, on) => {
    const { sent } = world(on, THREE())
    await $.command.run({ command: 'owner', args: 'role planner' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'expand-all' })
    await ui.press({ key: 'bring:decision:Own thing' })
    expect(sent).toHaveLength(1)
    expect(sent[0]).toContain(', queue main')
    const { additionalContext: context = [] } = await $.classic.UserPromptSubmit({ prompt: sent[0] })
    expect(context.join('\n')).toContain('of the queue main.')
    await ui.unmount()
  },
)

test(
  'the link to a queue file in the pane carries the set name',
  { options: { queues: [`dff = ${DYN}`] } },
  async ($, on) => {
    world(on, THREE())
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    expect(await ui.find({ text: /Open the dff queue file/ })).toBeDefined()
    await ui.unmount()
  },
)

test(
  'the step text of a take-over that stopped carries the set name',
  { options: { queues: [`dff = ${DYN}`] } },
  async ($, on) => {
    const records = new Map<string, string>()
    const files = new Map([
      [MINE, FILE('Own thing')],
      [DYN, `${FILE('Their thing')}- Session: old-1 (manager)\n`],
    ])
    const base = world(on, files, MINE, new Map(), records, DYN)
    records.set(
      'old-1.json',
      JSON.stringify({
        id: 'old-1',
        role: 'manager',
        kind: 'manager',
        project: MINE,
        branch: 'state/tools-central-builder-manager',
        name: 'old-1',
        state: 'idle',
        turnStart: 0,
        turnEnd: 0,
        workStart: 0,
        tokens: 0,
        beat: Date.UTC(2026, 11, 26, 12, 0, 0),
        ran: 0,
        sent: {},
      }),
    )
    const text =
      "Act as the builder manager of `benjamininja/skills-plugins-hooks-agents`. Load the session-rules skill and follow the role's read list. State branch: `state/tools-central-builder-manager`. Act on the state file's Next list."
    await $.prompt.submit({ text, wait: false, origin: { kind: 'composer' } } as never)
    const { additionalContext = [] } = await $.classic.UserPromptSubmit({ prompt: text } as never)
    const told = (additionalContext as string[]).join('\n') + base.toasts.join('\n')
    expect(told).toContain('stopped part way')
    expect(told).toContain('not moved: the Session lines in dff')
  },
)

test(
  'a moved checkout is found by its folder while its queue has a set name',
  { options: { queues: [`dff = ${NEW}`] } },
  async ($, on) => {
    const files = new Map([
      [MINE, FILE('Own thing')],
      [NEW, FILE('Their thing')],
    ])
    const given = '(b) no | pane, 2026-11-20 11:00:00, session session-2'
    const { store } = world(on, files, MINE, new Map([['answers', { [`${OLD}|decision:Their thing`]: given }]]))
    await $.command.run({ command: 'owner', args: '' })
    expect(JSON.stringify(store.get('answers'))).toContain(`${NEW}|decision:Their thing`)
    expect(JSON.stringify(store.get('answers'))).not.toContain(OLD)
  },
)

test('the bare /owner show numbers what waits, as show d2 does, with answered entries after and unnumbered', async ($, on) => {
  const text = `# NEEDS-OWNER

## Decisions

### [ ] Closed one
- Options: (a) yes; (b) no
- Answer: (a) yes | pane, 2026-11-20 11:00:00, session session-2

### [ ] Open one
- Options: (a) yes; (b) no

### [ ] Open two
- Options: (a) yes; (b) no
`
  world(on, new Map([[MINE, text]]))
  const bare = JSON.stringify(await $.command.run({ command: 'owner', args: 'show' }))
  expect(bare).toContain('**1. Open one**')
  expect(bare).toContain('**2. Open two**')
  expect(bare).not.toMatch(/\d\. Closed one/)
  expect(bare.indexOf('Open two')).toBeLessThan(bare.indexOf('Closed one'))
  const two = JSON.stringify(await $.command.run({ command: 'owner', args: 'show d2' }))
  expect(two).toContain('Open two')
})
