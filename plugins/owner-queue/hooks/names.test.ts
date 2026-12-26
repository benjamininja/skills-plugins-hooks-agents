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

function world(on: On, files: Map<string, string>, mine = MINE, store = new Map<string, unknown>()) {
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
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    const text = files.get(e.path.replaceAll('\\', '/'))
    if (text === undefined) throw new Error('missing')

    return { value: text }
  })
  on('fs.write', ($$, e) => {
    files.set(e.path.replaceAll('\\', '/'), e.text)

    return { value: undefined }
  })
  on('fs.exists', ($$, e) => ({ value: files.has(e.path.replaceAll('\\', '/')) }))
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
  { options: { queues: [`dff = ${DYN}`] } },
  async ($, on) => {
    const { sent } = world(on, THREE())
    await $.command.run({ command: 'owner', args: 'role planner' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: 'expand-all' })
    await ui.press({ key: `bring:${DYN}|decision:Their thing` })
    expect(sent).toHaveLength(1)
    expect(sent[0]).toContain(', queue dff')
    const { additionalContext: context = [] } = await $.classic.UserPromptSubmit({ prompt: sent[0] })
    expect(context.join('\n')).toContain('of the queue dff.')
    await ui.unmount()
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
