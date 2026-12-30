import { expect, mock, test } from 'claude-code/testing'
import type { Engine, On } from 'claude-code/testing'

// The claim (#351): a role session is known by its kind, its project and its
// state branch. A start line, `/owner role` or an agent role claims it, and
// the claim takes over from the last session of that role.

const OWN = '.claude/memory/NEEDS-OWNER.md'
const DYN = 'C:/work/dynasty/.claude/memory/NEEDS-OWNER.md'
const NOW = Date.UTC(2026, 11, 23, 12, 0, 0)
const THROWS = '<throws>'

const BRANCH = 'state/tools-central-builder-manager'
const MANAGER =
  "Act as the builder manager of `benjamininja/skills-plugins-hooks-agents`. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: `state/tools-central-builder-manager`. Act on the state file's Next list."
const PLANNER =
  "Act as the central-planner of `benjamininja/skills-plugins-hooks-agents`. Load the session-rules skill and follow the role's read list. State branch: `state/tools-central-planner`. Act on the state file's Next list."

const PROMPT = {
  model: 'model',
  promptModel: 'model',
  surfaces: [],
  tools: [],
  outputStyle: null,
  traits: [],
} as const

const queue = (...ids: string[]) =>
  `# NEEDS-OWNER\n\n## Decisions\n\n${ids
    .map((id, at) => `### [ ] Entry ${at + 1}\n- Options: (a) yes; (b) no\n- Session: ${id} (manager)\n`)
    .join('\n')}`

function world(on: On, files = new Map([[OWN, queue('old-1', 'other-9')]]), start: Record<string, unknown> = {}, env: Record<string, string> = {}) {
  const records = new Map<string, string>()
  const lines = new Map<string, { text: string; mtime: number }>()
  // Every path the mod wrote.
  const writes: string[] = []
  const store = new Map<string, unknown>(Object.entries(start))
  const sent: string[] = []
  const toasts: string[] = []
  const ids = { now: 'old-1' }
  // A store key, or every key a pattern matches, that cannot be read; a path
  // part whose read, or whose write, is refused (a lock on Windows).
  // `once` is a path part whose first read alone fails (a record read while its own session rewrites it).
  // `cut` is a path part whose first read alone comes back cut, and not as an error.
  const faults: {
    key?: string
    keys?: RegExp
    read?: string
    once?: string
    cut?: string
    write?: string
    list?: boolean
  } = {}
  const time = mock.clock(on, { now: NOW })
  // A test's own step, run while a variable is read (#644, F1 of PR #649).
  const during: { env?: () => Promise<unknown>; list?: () => Promise<unknown> } = {}
  // `env` holds the variables; a value of `THROWS` is a variable whose read fails (#643).
  on('env.get', async (_$, e) => {
    const name = (e as { name?: string; key?: string }).name ?? (e as { key?: string }).key ?? ''
    const value = { USERPROFILE: 'C:/home', ...env }[name]
    if (name === 'CLAUDE_CODE_HOST_SESSION_ID' && during.env !== undefined) await during.env()
    if (value === THROWS) throw new Error('the environment is gone')

    return { value }
  })
  on('store.get', ($$, e) => {
    if (e.key === faults.key || faults.keys?.test(e.key) === true) throw new Error('the store is gone')

    return { value: store.get(e.key) }
  })
  on('store.set', ($$, e) => {
    store.set(e.key, JSON.parse(JSON.stringify(e.value)))

    return { value: undefined }
  })
  on('store.delete', ($$, e) => {
    store.delete(e.key)

    return { value: undefined }
  })
  on('store.keys', () => ({ value: [...store.keys()] }))
  const slash = (path: string) => path.replaceAll('\\', '/')
  // A record and a start line by their file name, in the mod's own folders.
  const named = (path: string, dir: string) => {
    const one = slash(path)
    const cut = one.lastIndexOf(`/${dir}/`)

    return cut < 0 ? undefined : one.slice(cut + dir.length + 2)
  }
  const key = (path: string) => {
    const one = slash(path)

    return !files.has(one) && one.endsWith(`/${OWN}`) ? OWN : one
  }
  on('fs.list', async ($$, e) => {
    if (during.list !== undefined) {
      const step = during.list
      during.list = undefined
      await step()
    }
    if (!slash(e.path ?? '').endsWith('/sessions') || records.size === 0) throw new Error('ENOENT')
    if (faults.list === true) throw new Error('EBUSY')

    return {
      value: [...records.keys()].map(name => ({
        name,
        kind: 'file' as const,
        size: 1,
        mtimeMs: 0,
        isLink: false,
      })),
    }
  })
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    if (faults.read !== undefined && slash(e.path).includes(faults.read)) throw new Error('EBUSY')
    if (faults.once !== undefined && slash(e.path).includes(faults.once)) {
      faults.once = undefined
      throw new Error('EBUSY')
    }
    if (faults.cut !== undefined && slash(e.path).includes(faults.cut)) {
      faults.cut = undefined

      return { value: '{"id": "old-1", "ro' }
    }
    const record = named(e.path, 'sessions')
    const line = named(e.path, 'start-lines')
    const text =
      record !== undefined
        ? records.get(record)
        : line !== undefined
          ? lines.get(line)?.text
          : files.get(key(e.path))
    if (text === undefined) throw new Error('missing')

    return { value: text }
  })
  on('fs.write', ($$, e) => {
    if (faults.write !== undefined && slash(e.path).includes(faults.write)) throw new Error('EBUSY')
    const record = named(e.path, 'sessions')
    const line = named(e.path, 'start-lines')
    writes.push(slash(e.path))
    if (record !== undefined) records.set(record, e.text)
    else if (line !== undefined) lines.set(line, { text: e.text, mtime: time.now() })
    else files.set(key(e.path), e.text)

    return { value: undefined }
  })
  on('fs.stat', ($$, e) => {
    const line = named(e.path, 'start-lines')
    const one = line === undefined ? undefined : lines.get(line)
    if (one === undefined) throw new Error('ENOENT')

    return { value: { kind: 'file' as const, size: one.text.length, mtimeMs: one.mtime, isLink: false } }
  })
  on('fs.exists', ($$, e) => ({
    value: files.has(key(e.path)) || (slash(e.path).endsWith('/sessions') && records.size > 0),
  }))
  on('process.run', () => ({ value: { exitCode: 128, stdout: '', stderr: 'not a repository' } }))
  on('session.id', () => ({ value: ids.now }))
  on('session.end', ($$, e) => ({ sessionId: e.sessionId }))
  on('session.receive', ($$, e) => ({ text: e.text }))
  on('turn.start', ($$, e) => ({ turnId: e.turnId }))
  on('turn.complete', () => ({ text: '' }))
  on('classic.SessionStart', () => ({}))
  on('classic.UserPromptSubmit', () => ({}))
  on('prompt.compose', () => ({ sections: [] }))
  on('prompt.submit', ($$, e) => {
    sent.push(e.text)

    return { text: e.text }
  })
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', ($$, e) => {
    toasts.push(e.text)

    return { value: undefined }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))

  const record = (id: string) => {
    const text = records.get(`${id}.json`)

    return text === undefined ? undefined : JSON.parse(text)
  }
  /** Another session's own record, as that session's mod writes it. */
  const other = (id: string, fields: Record<string, unknown>) =>
    records.set(
      `${id}.json`,
      JSON.stringify({
        id,
        role: 'manager',
        kind: 'manager',
        project: OWN,
        branch: BRANCH,
        name: id,
        state: 'idle',
        turnStart: 0,
        turnEnd: 0,
        workStart: 0,
        tokens: 0,
        beat: time.now(),
        ran: 0,
        sent: {},
        ...fields,
      }),
    )

  /** How many times a session's own record was written. */
  const saved = (id: string) => writes.filter(path => path.endsWith(`/sessions/${id}.json`)).length

  return { files, records, lines, store, sent, toasts, ids, faults, time, record, other, writes, saved, during }
}

/** A prompt as the owner types it, or as a peer's message arrives. */
const say = ($: Engine, text: string) =>
  $.prompt.submit({ text, wait: false, origin: { kind: 'composer' } } as never)
const read = ($: Engine) => $.command.run({ command: 'owner', args: '' })
const composed = async ($: Engine) => JSON.stringify(await $.prompt.compose(PROMPT as never))
/**
 * A prompt as a live session takes it (#439): `prompt.submit` first, which is
 * where a start line claims, then the settings event that hands the model its
 * `additionalContext`. What the model reads beside the prompt comes back.
 */
const live = async ($: Engine, text: string) => {
  await say($, text)
  const { additionalContext = [] } = await $.classic.UserPromptSubmit({ prompt: text } as never)

  return additionalContext as string[]
}
/** The prompt's next turn as the session reads it: the context beside the text. */
const told = async ($: Engine, text = 'go on') => (await live($, text)).join('\n')
const LINES = ['owner-queue:start-line', 'owner-queue:stopped', 'owner-queue:unbranched', 'owner-queue:lost']
const CLEAR = (id: string) => ({ reason: 'clear', sessionId: id, resume: { id } }) as const

test('a first prompt that is a start line claims; another first prompt, and a start line as a second prompt while the role runs, change nothing', async ($, on) => {
  const w = world(on)
  // #627: a later start line claims while the role is free, so a holder runs here.
  w.other('old-1', { state: 'idle' })
  w.ids.now = 'new-1'
  await say($, 'What is open today?')
  await say($, MANAGER)
  expect(w.record('new-1')).toBe(undefined)

  w.ids.now = 'new-2'
  await say($, MANAGER)
  const one = w.record('new-2')
  expect(one?.kind).toBe('manager')
  expect(one?.branch).toBe(BRANCH)
  expect(one?.project).toBe(OWN)
})

test('an agent role claims at its first prompt, with the branch of the start line; nothing of another manager moves', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('first-1')]]), { 'delivered:first-1': { x: 'given' } })
  w.other('first-1', { branch: 'state/branch-a' })
  w.ids.now = 'second-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'second-1', agent_type: 'tools:tools-central-builder-manager' })
  // The start claims nothing: the first one's record, entries and store stay.
  expect(w.record('second-1')).toBe(undefined)
  expect(w.record('first-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('first-1'))
  expect(w.store.has('delivered:first-1')).toBe(true)

  await say($, 'Act as the builder manager of x. State branch: `state/branch-b`. Act on the Next list.')
  expect(w.record('second-1')?.kind).toBe('manager')
  expect(w.record('second-1')?.role).toBe('tools-central-builder-manager')
  expect(w.record('second-1')?.branch).toBe('state/branch-b')
  expect(w.record('first-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('first-1'))
  expect(w.store.has('delivered:first-1')).toBe(true)
  expect(w.store.has('delivered:second-1')).toBe(false)
})

test('an agent role whose first prompt is no start line claims with no branch named', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'new-1', agent_type: 'tools-central-builder-manager' })
  expect(w.record('new-1')).toBe(undefined)
  await say($, 'What is open today?')
  expect(w.record('new-1')?.kind).toBe('manager')
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')
})

test('/owner role claims with each kind; any other word is refused', async ($, on) => {
  const w = world(on)
  for (const kind of ['planner', 'manager', 'assistant']) {
    w.ids.now = `${kind}-1`
    await $.command.run({ command: 'owner', args: `role ${kind} state/${kind}` })
    expect(w.record(`${kind}-1`)?.kind).toBe(kind)
    expect(w.record(`${kind}-1`)?.branch).toBe(`state/${kind}`)
  }
  w.ids.now = 'builder-1'
  const refused = await $.command.run({ command: 'owner', args: 'role builder' })
  expect(JSON.stringify(refused)).toContain('takes planner, manager or assistant, not \\"builder\\"')
  expect(w.record('builder-1')).toBe(undefined)
})

test('a start with no role keeps the record it has; a compact and a resume claim nothing', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.other('old-2', {})
  for (const source of ['compact', 'resume'] as const) {
    await $.classic.SessionStart({ source, session_id: 'old-1' })
    await read($)
    expect(w.record('old-1')?.kind).toBe('manager')
    expect(w.record('old-1')?.state).not.toBe('ended')
    expect(w.record('old-2')?.state).toBe('idle')
  }
  const named = await $.command.run({ command: 'owner', args: 'id' })
  expect(JSON.stringify(named)).toContain('/start-lines/old-1.md')
})

// #643: a record holds the app's own id of its chat, from the environment.
const CHAT = 'local_0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d'
const CHAT_OLD = 'local_11111111-2222-4333-8444-555555555555'
const CHAT_VAR = 'CLAUDE_CODE_HOST_SESSION_ID'

test('#643: a claimed record holds the chat id the environment gives', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('new-1')?.chat).toBe(CHAT)
})

test('#643: a record refreshed at a resume holds the chat id of now, not the one it had', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  w.other('old-1', { chat: CHAT_OLD })
  await $.classic.SessionStart({ source: 'resume', session_id: 'old-1' })
  await read($)
  expect(w.record('old-1')?.chat).toBe(CHAT)
})

for (const [what, env] of [
  ['unset', {}],
  ['not an id', { [CHAT_VAR]: 'local_not-a-uuid' }],
  ['an id with more text', { [CHAT_VAR]: `${CHAT} extra` }],
] as const) {
  test(`#643: with the variable ${what} the field is not there, and an older value is taken out`, async ($, on) => {
    const w = world(on, undefined, {}, env)
    w.other('old-1', { chat: CHAT_OLD })
    await $.classic.SessionStart({ source: 'resume', session_id: 'old-1' })
    await read($)
    expect(w.record('old-1')?.state).not.toBe('ended')
    expect(w.record('old-1')).not.toHaveProperty('chat')
  })

  test(`#643: with the variable ${what} a claimed record has no chat field`, async ($, on) => {
    const w = world(on, undefined, {}, env)
    w.ids.now = 'new-1'
    await say($, MANAGER)
    expect(w.record('new-1')?.kind).toBe('manager')
    expect(w.record('new-1')).not.toHaveProperty('chat')
  })
}

test('#643: a read of the variable that throws leaves the claim as it is', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: THROWS })
  w.ids.now = 'new-1'
  await say($, MANAGER)
  const one = w.record('new-1')
  expect(one?.kind).toBe('manager')
  expect(one?.branch).toBe(BRANCH)
  expect(one).not.toHaveProperty('chat')
})

test(
  'a claim moves the Session lines, the three store records, the start line and the registration, and marks the earlier record ended',
  { options: { queues: [DYN] } },
  async ($, on) => {
    const files = new Map([
      [OWN, queue('old-1', 'other-9')],
      [DYN, queue('old-1')],
    ])
    const place = `${OWN}|decision:Entry 1`
    const w = world(on, files, {
      'delivered:old-1': { [place]: 'given' },
      'noted:old-1': { [place]: ['a note'] },
      'done:old-1': ['Action: one, marked done'],
      planners: { [`${OWN}|planner`]: { id: 'old-1', at: 1 } },
      'bring:old-1': { [`${OWN}|action:Some action`]: { kind: 'action', title: 'Some action', time: '2026-12-23 11:00' } },
    })
    w.other('old-1', { kind: 'planner', role: 'central-planner', branch: 'state/tools-central-planner' })
    w.lines.set('old-1.md', { text: 'the start line', mtime: 0 })

    w.ids.now = 'new-1'
    const first = await told($, PLANNER)

    expect(w.files.get(OWN)).toBe(queue('new-1', 'other-9'))
    expect(w.files.get(DYN)).toBe(queue('new-1'))
    for (const name of ['delivered', 'noted', 'done', 'bring']) {
      expect(w.store.has(`${name}:old-1`)).toBe(false)
      expect(w.store.has(`${name}:new-1`)).toBe(true)
    }
    expect(Object.values(w.store.get('planners') as object).map(one => one.id)).toEqual(['new-1'])
    expect(w.lines.get('new-1.md')?.text).toBe('the start line')
    expect(w.lines.get('old-1.md')?.text).toBe('')
    expect(w.record('old-1')?.state).toBe('ended')
    expect(w.record('old-1')?.endedAt).toBe(NOW)
    expect(first).toContain('holds the planner role')
    expect(first).not.toContain('stopped part way')
  },
)

test('two claims of one kind: the claim ends the earlier record, and the earlier session stops tracking and is told so', async ($, on) => {
  const w = world(on)
  w.other('run-1', { state: 'busy' })
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('run-1')?.state).toBe('ended')

  // The other side: this session's own record is ended by a later claim.
  const mine = w.record('new-1')
  w.other('new-1', { ...mine, state: 'ended', endedAt: NOW })
  await $.turn.start({ text: '', turnId: 't1' })
  const text = await told($)
  expect(text).toContain('another session claimed the manager role of this project')
  expect(text).toContain(BRANCH)
  expect(w.record('new-1')?.state).toBe('ended')
})

test('the same kind in two projects: neither claim touches the other', { options: { queues: [DYN] } }, async ($, on) => {
  const files = new Map([
    [OWN, queue('old-1')],
    [DYN, queue('dyn-1')],
  ])
  const w = world(on, files)
  w.other('dyn-1', { project: DYN })
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('dyn-1')?.state).toBe('idle')
  expect(w.files.get(DYN)).toBe(queue('dyn-1'))
  expect(w.record('old-1')?.state).toBe('ended')
})

test('two managers with different branches in one project do not touch each other; after a clear one takes over only its own', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1', 'docs-1')]]))
  w.other('old-1', {})
  w.other('docs-1', { branch: 'state/docs-manager' })
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.record('docs-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('new-1', 'docs-1'))

  // The same manager clears; its next id takes over its own record only.
  await $.session.end(CLEAR('new-1'))
  w.ids.now = 'new-2'
  await read($)
  expect(w.record('new-1')?.state).toBe('ended')
  expect(w.record('docs-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('new-2', 'docs-1'))
})

test('two lane managers in one project: a start line takes over only the record with its own state branch', async ($, on) => {
  const ETL =
    "Act as the dff-etl-manager of benjamininja/Python-PowerBI-DynastyFantasyFootball, lane etl, role file .claude/agents/dff-builder-manager.md. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: state/dff-etl-manager. Act on the state file's Next list."
  const w = world(on, new Map([[OWN, queue('bm-1', 'etl-1')]]))
  w.other('bm-1', { branch: 'state/dff-builder-manager' })
  w.other('etl-1', { branch: 'state/dff-etl-manager' })
  w.ids.now = 'etl-2'
  await say($, ETL)
  expect(w.record('etl-2')?.branch).toBe('state/dff-etl-manager')
  expect(w.record('etl-1')?.state).toBe('ended')
  expect(w.record('bm-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('bm-1', 'etl-2'))
})

test('the assistant: a claim from a folder with no queue file takes over the record and the start line, and reports no fault', async ($, on) => {
  const ASSISTANT =
    "Act as the personal-assistant. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: `assistant/state`. Act on the state file's Next list."
  const w = world(on, new Map())
  w.other('asst-1', { kind: 'assistant', role: 'personal-assistant', branch: 'assistant/state' })
  w.lines.set('asst-1.md', { text: 'the start line', mtime: 0 })
  w.ids.now = 'asst-2'
  await say($, ASSISTANT)
  expect(w.record('asst-2')?.kind).toBe('assistant')
  expect(w.record('asst-1')?.state).toBe('ended')
  expect(w.lines.get('asst-2.md')?.text).toBe('the start line')
  expect(w.lines.get('asst-1.md')?.text).toBe('')
  // No queue file, so no Session line moved, and none was written.
  expect(w.files.size).toBe(0)
  expect(w.toasts.filter(one => one.includes('stopped part way'))).toEqual([])
  expect(await told($)).not.toContain('stopped part way')
})

test('a claim with no branch works with one manager in the project and is refused with two', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await $.command.run({ command: 'owner', args: 'role manager' })
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')

  w.other('docs-1', { branch: 'state/docs-manager' })
  w.ids.now = 'new-2'
  const refused = await $.command.run({ command: 'owner', args: 'role manager' })
  expect(JSON.stringify(refused)).toContain('Name one')
  expect(w.record('new-2')).toBe(undefined)
  expect(w.record('docs-1')?.state).toBe('idle')
  // Named, the branch claims.
  await $.command.run({ command: 'owner', args: 'role manager `state/docs-manager`' })
  expect(w.record('new-2')?.branch).toBe('state/docs-manager')
  expect(w.record('docs-1')?.state).toBe('ended')
})

test('a start line a peer sends in its frame claims; a message that quotes one does not', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-1'
  await say($, `Another Claude session sent a message:\n<cross-session-message from="x">\nUse this one: ${MANAGER}\n</cross-session-message>`)
  expect(w.record('peer-1')).toBe(undefined)
  w.ids.now = 'peer-2'
  await say($, `Another Claude session sent a message:\n<cross-session-message from="x">\n${MANAGER}\n</cross-session-message>`)
  expect(w.record('peer-2')?.kind).toBe('manager')
})

// One session per test: the mod holds one session's role in the process, so a
// second id after a claim is no first prompt and would pass these vacuously.
const tagged = (text: string) => `<cross-session-message from="x">\n${text}\n</cross-session-message>`

test('#443: a start line in the cross-session tag alone, with no heading, claims', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-3'
  await say($, tagged(MANAGER))
  expect(w.record('peer-3')?.kind).toBe('manager')
  expect(w.record('peer-3')?.branch).toBe(BRANCH)
})

test('#443: the tag only mentioned further on claims nothing', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-5'
  await say($, `Use this one: ${tagged(MANAGER)}`)
  expect(w.record('peer-5')).toBe(undefined)
})

test('#443: the tag after a first line of other text claims nothing', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-6'
  await say($, `Here it is.\n${tagged(MANAGER)}`)
  expect(w.record('peer-6')).toBe(undefined)
})

test('#455: a claim made at prompt.submit takes the title the settings event carries after it', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-7'
  // The start gave no title: the app sets it a few milliseconds later.
  await $.classic.SessionStart({ source: 'startup', session_id: 'peer-7' })
  await say($, MANAGER)
  await $.classic.UserPromptSubmit({ prompt: MANAGER, session_title: 'Tools manager' } as never)
  expect(w.record('peer-7')?.kind).toBe('manager')
  expect(w.record('peer-7')?.name).toBe('Tools manager')
})

test('two clears with no read between leave nothing under any earlier id', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]), { 'delivered:old-1': { x: 'given' } })
  await say($, MANAGER)
  await $.session.end(CLEAR('old-1'))
  w.ids.now = 'mid-1'
  await $.session.end(CLEAR('mid-1'))
  w.ids.now = 'new-1'
  await read($)

  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.record('mid-1')?.state).toBe('ended')
  expect([...w.store.keys()].filter(one => /old-1|mid-1/.test(one))).toEqual([])
  expect(w.store.has('delivered:new-1')).toBe(true)
  expect(w.files.get(OWN)).toBe(queue('new-1'))
})

test('an id that changes in one process at a clear is claimed again with no command', async ($, on) => {
  const w = world(on)
  await say($, MANAGER)
  await $.session.end(CLEAR('old-1'))
  w.ids.now = 'new-1'
  const first = await told($)
  expect(first).toContain('holds the manager role')
  expect(first).toContain('/start-lines/new-1.md')
  expect(w.record('new-1')?.kind).toBe('manager')
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')
})

test('a take-over that stops is said in the first request; a clean one says nothing', async ($, on) => {
  const w = world(on, undefined, { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', {})
  w.faults.key = 'delivered:old-1'
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(text).toContain('stopped part way; not moved: the delivered records')
  expect(text).toContain("Send this session's id to the manager")
  // A failed read is never a clean take-over: the earlier record stays.
  expect(w.record('old-1')?.state).toBe('idle')

  w.faults.key = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  // The retry is clean: nothing is reported as not moved, and the earlier line is taken back (#439).
  const clean = await told($)
  expect(clean).not.toContain('not moved')
  expect(clean).toContain('no longer holds')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.store.has('delivered:new-1')).toBe(true)
})

// The review of PR #429, F1 to F7.

test('F1: /owner role with no branch in a session that holds one keeps its own branch, and takes no other', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('docs-1')]]))
  w.other('docs-1', { branch: 'state/docs-manager' })
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  await $.command.run({ command: 'owner', args: 'role manager' })
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  expect(w.record('docs-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('docs-1'))
})

test('F2: a clear inside one process keeps a record with no branch to its own, and takes no other branch', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('a-1', 'b-1')]]))
  w.ids.now = 'a-1'
  await $.command.run({ command: 'owner', args: 'role manager' })
  expect(w.record('a-1')?.branch).toBe(undefined)
  w.other('b-1', { branch: 'state/b-manager' })
  await $.session.end(CLEAR('a-1'))
  w.ids.now = 'a-2'
  await read($)
  expect(w.record('a-2')?.kind).toBe('manager')
  expect(w.record('a-2')?.branch).toBe(undefined)
  expect(w.record('a-1')?.state).toBe('ended')
  expect(w.record('b-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('a-2', 'b-1'))
})

test('F4: a session whose record a later claim ended takes its role back, and is tracked again', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.ids.now = 'new-1'
  await say($, MANAGER)
  // Session b-1 claimed the role since, and ended this record.
  w.files.set(OWN, queue('b-1'))
  w.other('b-1', {})
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.record('new-1')?.state).not.toBe('ended')
  expect(w.record('b-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('new-1'))
  expect(await told($)).not.toContain('another session claimed')
})

test('F5: one step that fails for two earlier records leaves both of them, and neither is marked ended', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1', 'old-2')]]), {
    'delivered:old-1': { a: 'given' },
    'delivered:old-2': { b: 'given' },
  })
  w.other('old-1', { beat: NOW - 2 })
  w.other('old-2', { beat: NOW - 1 })
  w.faults.keys = /^delivered:old-/
  w.ids.now = 'new-1'
  const first = await told($, MANAGER)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(w.record('old-2')?.state).toBe('idle')
  expect(first).toContain('stopped part way')
})

test('F6: a queue file that is there but cannot be read stops the take-over; none at all is clean', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', {})
  w.faults.read = 'NEEDS-OWNER.md'
  w.ids.now = 'new-1'
  const first = await told($, MANAGER)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(first).toContain('stopped part way')
})

test('F6: an earlier start line that is there but cannot be read stops the take-over', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', {})
  w.lines.set('old-1.md', { text: 'the start line', mtime: 0 })
  w.faults.read = 'start-lines/old-1.md'
  w.ids.now = 'new-1'
  const first = await told($, MANAGER)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(first).toContain('not moved: the start line')
})

test('F3: a role held with no branch takes the branch of its first start line of the same kind', async ($, on) => {
  const w = world(on)
  w.ids.now = 'p-1'
  await $.command.run({ command: 'owner', args: 'role planner' })
  expect(w.record('p-1')?.branch).toBe(undefined)
  // A start line of another kind gives no branch.
  await say($, MANAGER)
  expect(w.record('p-1')?.kind).toBe('planner')
  expect(w.record('p-1')?.branch).toBe(undefined)
  await say($, PLANNER)
  expect(w.record('p-1')?.kind).toBe('planner')
  expect(w.record('p-1')?.branch).toBe('state/tools-central-planner')
})

test('F3: a named claim leaves a record of its kind with no branch alone, and says so with the prompt', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: undefined })
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(w.record('new-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('old-1', 'other-9'))
  expect(text).toContain('old-1')
  expect(text).toContain('no state branch')
  expect(text).toContain("until the queue's manager re-keys them")
})

test('F7, the re-check: a done mark moves at once, so a stopped take-over that is tried again does not say it twice', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]), { 'done:old-1': ['Action: one, marked done'] })
  w.other('old-1', {})
  w.faults.write = 'NEEDS-OWNER.md'
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(w.store.has('done:old-1')).toBe(false)
  expect(w.store.get('done:new-1')).toEqual(['Action: one, marked done'])
  // The new session says the mark and empties its record; the retry adds nothing.
  w.store.set('done:new-1', [])
  w.faults.write = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.store.get('done:new-1')).toEqual([])
  expect(w.record('old-1')?.state).toBe('ended')
})

test(
  'F7, the re-check: a retried take-over keeps what the new session was told over the earlier record',
  { options: { queues: [DYN] } },
  async ($, on) => {
    const place = `${OWN}|decision:Entry 1`
    const files = new Map([
      [OWN, queue('old-1')],
      [DYN, queue('old-1')],
    ])
    const w = world(on, files, { 'delivered:old-1': { [place]: 'A' } })
    w.other('old-1', {})
    w.faults.write = 'dynasty'
    w.ids.now = 'new-1'
    await say($, MANAGER)
    expect(w.files.get(OWN)).toBe(queue('new-1'))
    expect(w.record('old-1')?.state).toBe('idle')
    // The owner changed the answer to B, and the new session was told so.
    w.store.set('delivered:new-1', { [place]: 'B' })
    w.faults.write = undefined
    await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
    expect(w.store.get('delivered:new-1')).toEqual({ [place]: 'B' })
    expect(w.files.get(DYN)).toBe(queue('new-1'))
  },
)

test('N1: a claim that cannot write its own record ends no other record, and says so', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.ids.now = 'new-1'
  await say($, MANAGER)
  w.files.set(OWN, queue('b-1'))
  w.other('b-1', {})
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  w.faults.write = 'sessions/new-1.json'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.record('b-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('b-1'))
  expect(await told($)).toContain("not moved: this session's own record")
})

test('F7: the earlier records stay until the Session lines have moved, so a running earlier session sends no answer again', async ($, on) => {
  const place = `${OWN}|decision:Entry 1`
  const w = world(on, new Map([[OWN, queue('old-1')]]), {
    'delivered:old-1': { [place]: 'given' },
    'noted:old-1': { [place]: ['a note'] },
  })
  w.other('old-1', {})
  w.faults.write = 'NEEDS-OWNER.md'
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.files.get(OWN)).toBe(queue('old-1'))
  expect(w.store.get('delivered:old-1')).toEqual({ [place]: 'given' })
  expect(w.store.get('noted:old-1')).toEqual({ [place]: ['a note'] })
  expect(w.record('old-1')?.state).toBe('idle')

  w.faults.write = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.files.get(OWN)).toBe(queue('new-1'))
  expect(w.store.has('delivered:old-1')).toBe(false)
  expect(w.store.has('noted:old-1')).toBe(false)
  expect(w.store.get('delivered:new-1')).toEqual({ [place]: 'given' })
  expect(w.store.get('noted:new-1')).toEqual({ [place]: ['a note'] })
  expect(w.record('old-1')?.state).toBe('ended')
})

// The role lines go with the prompt (#439): `prompt.submit` first, then the
// settings event, as a live session raises them.

test('#439: a start line typed as the first prompt is answered in that turn with the role, the branch and the start line path; the composed prompt holds none of the four lines', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  const first = (await live($, MANAGER)).join('\n')
  expect(first).toContain('holds the manager role')
  expect(first).toContain(`state branch ${BRANCH}`)
  expect(first).toContain('/start-lines/new-1.md')
  const made = await composed($)
  for (const id of LINES) expect(made).not.toContain(id)
  expect(made).not.toContain('holds the manager role')
  // Once: the next prompt carries nothing new.
  expect(await live($, 'go on')).toEqual([])
})

test('#439: a start line another session sends in its frame is answered the same way', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-2'
  const first = await told(
    $,
    `Another Claude session sent a message:\n<cross-session-message from="x">\n${MANAGER}\n</cross-session-message>`,
  )
  expect(first).toContain('holds the manager role')
  expect(first).toContain('/start-lines/peer-2.md')
})

test('#439: an agent role is answered at its first prompt, a start line or not', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'new-1', agent_type: 'tools-central-builder-manager' })
  const first = await told($, 'What is open today?')
  expect(first).toContain('holds the manager role')
  expect(first).toContain('/start-lines/new-1.md')
})

test('#439: /owner role is answered with the next prompt, once', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const first = await told($)
  expect(first).toContain('holds the manager role')
  expect(first).toContain('/start-lines/new-1.md')
  expect(await live($, 'and again')).toEqual([])
})

test('#439: an id that changed at a clear inside the process is answered by the first prompt of the new id, with its own path', async ($, on) => {
  const w = world(on)
  w.ids.now = 'old-1'
  const before = await told($, MANAGER)
  expect(before).toContain('/start-lines/old-1.md')
  await $.session.end(CLEAR('old-1'))
  w.ids.now = 'new-1'
  // The first prompt of the new id: no claim ran before it, no read either.
  const first = await told($, MANAGER)
  expect(w.record('new-1')?.kind).toBe('manager')
  expect(first).toContain('holds the manager role')
  expect(first).toContain('/start-lines/new-1.md')
  expect(first).not.toContain('old-1')
  expect(await live($, 'go on')).toEqual([])
})

test('#439: each line goes once per change; a stopped take-over is not said again, and a changed line is said again', async ($, on) => {
  const w = world(on, undefined, { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', {})
  w.faults.key = 'delivered:old-1'
  w.ids.now = 'new-1'
  const first = await told($, MANAGER)
  expect(first).toContain('stopped part way')
  expect(await live($, 'go on')).toEqual([])
  // A retried take-over that stops for another reason is another text.
  w.faults.key = 'noted:old-1'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const again = await told($)
  expect(again).toContain('not moved: the noted records')
  expect(again).not.toContain('the delivered records')
  expect(again).not.toContain('holds the manager role')
  // A changed text of a fact still true takes nothing back.
  expect(again).not.toContain('no longer holds')
  expect(await live($, 'go on')).toEqual([])
})

test('#439: the line about records with no state branch, and the line that another session claimed the role, each reach the session once with its next prompt', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: undefined })
  w.ids.now = 'new-1'
  const first = await told($, MANAGER)
  expect(first).toContain('no state branch')
  expect(first).toContain("until the queue's manager re-keys them")
  expect(await live($, 'go on')).toEqual([])

  // Another session claims the role since: this record is ended.
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  await $.turn.start({ text: '', turnId: 't1' })
  const lost = await told($)
  expect(lost).toContain('another session claimed the manager role of this project')
  expect(lost).not.toContain('holds the manager role')
  expect(await live($, 'go on')).toEqual([])
  expect(await composed($)).not.toContain('another session claimed')
})

test('#439: after a compact the lines that are true go again with the next prompt', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('holds the manager role')
  expect(await live($, 'go on')).toEqual([])
  await $.classic.SessionStart({ source: 'compact', session_id: 'new-1' })
  const after = await told($, 'back again')
  expect(after).toContain('holds the manager role')
  expect(after).toContain('/start-lines/new-1.md')
  expect(await live($, 'go on')).toEqual([])
})

// The planner's ruling on #439, point 4: a line that stops being true is taken back, once.

test('#439: a stopped take-over that a later claim finished is taken back with the next prompt, once, and the role line is not sent again', async ($, on) => {
  const w = world(on, undefined, { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', {})
  w.faults.key = 'delivered:old-1'
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('stopped part way')
  w.faults.key = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('is finished')
  expect(back).toContain('no longer holds')
  expect(back).toContain('nothing is to be sent to the manager')
  expect(back).not.toContain('holds the manager role')
  expect(await live($, 'go on')).toEqual([])
})

test('#439: a line about records left alone is taken back when none is left', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: undefined })
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('no state branch')
  // The old record is gone; the next claim leaves nothing alone.
  w.records.delete('old-1.json')
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('no record of this session')
  expect(back).toContain('no longer holds')
  expect(await live($, 'go on')).toEqual([])
})

test('#439: a lost role that is claimed again is taken back, with the role line, once each', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('holds the manager role')
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  await $.turn.start({ text: '', turnId: 't1' })
  const lost = await told($)
  expect(lost).toContain('another session claimed the manager role')
  // The start line needs no take-back: nothing says "holds" here, nor takes it back.
  expect(lost).not.toContain('no longer holds')

  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const again = await told($)
  expect(again).toContain('this session holds its role again')
  expect(again).toContain('no longer holds')
  expect(again.split('holds the manager role')).toHaveLength(2)
  expect(await live($, 'go on')).toEqual([])
})

// F1 and F2 of the code review of PR #440: only a claim that read every record, and only for
// the role it claimed, ends a fact.

test('#439 F1: a lost role is not taken back by a claim that could not read another session\'s record, until one reads it', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  await told($, MANAGER)
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  w.other('b-1', {})
  await $.turn.start({ text: '', turnId: 't1' })
  expect(await told($)).toContain('another session claimed the manager role')

  w.faults.read = 'sessions/b-1.json'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const blind = await told($)
  expect(blind).not.toContain('no longer holds')
  expect(blind).not.toContain('holds its role again')

  w.faults.read = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('holds its role again')
  expect(await live($, 'go on')).toEqual([])
})

test('#439 F1: a stopped line is not taken back by a claim whose listing of the records failed', async ($, on) => {
  const w = world(on, undefined, { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', {})
  w.faults.key = 'delivered:old-1'
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('stopped part way')

  w.faults.key = undefined
  w.faults.list = true
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(await told($)).not.toContain('no longer holds')

  w.faults.list = false
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('is finished')
  expect(back).toContain('no longer holds')
  expect(await live($, 'go on')).toEqual([])
})

test('#439: a left-alone line is kept when the records could not be read, and taken back once a read shows none', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: undefined })
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('no state branch')

  // A listed record that cannot be read: the claim knows no record, and says nothing of it.
  w.faults.read = 'sessions/old-1.json'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const blind = await told($)
  expect(blind).not.toContain('no longer holds')
  expect(blind).not.toContain('no state branch')

  w.faults.read = undefined
  w.records.delete('old-1.json')
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('no record of this session')
  expect(back).toContain('no longer holds')
})

test('#439 F2: a claim of another role takes nothing back for the earlier one, and the claim of the earlier one does', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  await told($, MANAGER)
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  await $.turn.start({ text: '', turnId: 't1' })
  expect(await told($)).toContain('another session claimed the manager role')

  // Another kind, then the same kind on another branch: the manager role is still lost.
  await $.command.run({ command: 'owner', args: 'role planner state/planner-x' })
  const planner = await told($)
  expect(planner).toContain('holds the planner role')
  expect(planner).not.toContain('no longer holds')
  await $.command.run({ command: 'owner', args: 'role manager state/manager-y' })
  const other = await told($)
  expect(other).not.toContain('holds its role again')
  expect(other).not.toContain('no longer holds')

  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('holds its role again')
  expect(back.split('no longer holds')).toHaveLength(2)
})

test('#439 F1: a lost role is not taken back by a claim that read every record and then stopped part way', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('b-1')]]))
  w.other('b-1', {})
  w.ids.now = 'new-1'
  await told($, MANAGER)
  // Another session claimed the role: this one is ended, and b-1 runs again.
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  w.other('b-1', {})
  await $.turn.start({ text: '', turnId: 't1' })
  expect(await told($)).toContain('another session claimed the manager role')

  w.faults.read = 'NEEDS-OWNER.md'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const stopped = await told($)
  expect(stopped).toContain('stopped part way')
  expect(stopped).not.toContain('holds its role again')

  w.faults.read = undefined
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const back = await told($)
  expect(back).toContain('holds its role again')
  expect(back).toContain('is finished')
})

test('#439 F11: a record that comes back cut is not a whole read, so nothing is taken back', async ($, on) => {
  const w = world(on)
  w.ids.now = 'new-1'
  await told($, MANAGER)
  w.other('new-1', { ...w.record('new-1'), state: 'ended', endedAt: NOW })
  await $.turn.start({ text: '', turnId: 't1' })
  expect(await told($)).toContain('another session claimed the manager role')

  // Another session is rewriting its record as this claim reads it.
  w.records.set('c-1.json', '{"id": "c-1", "ki')
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const cut = await told($)
  expect(cut).not.toContain('holds its role again')
  expect(cut).not.toContain('no longer holds')

  w.records.delete('c-1.json')
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(await told($)).toContain('holds its role again')
})

test('#439 F10: a session opened again after another session claimed its role is told so once, and takes nothing back', async ($, on) => {
  const w = world(on)
  // The record a claim by another session ended; this process has held no role.
  w.other('new-1', { state: 'ended', endedAt: NOW })
  w.ids.now = 'new-1'
  await $.classic.SessionStart({ source: 'resume', session_id: 'new-1' })
  const first = await told($)
  expect(first).toContain('another session claimed the manager role')
  expect(first).not.toContain('holds the manager role')
  expect(await live($, 'go on')).toEqual([])
  // Nothing was claimed, taken over or ended by it.
  expect(w.record('new-1')?.state).toBe('ended')
})

test('#439 F10: a record that ended in any other way says nothing of a lost role', async ($, on) => {
  const w = world(on)
  w.other('new-1', { state: 'closed' })
  w.ids.now = 'new-1'
  await $.classic.SessionStart({ source: 'resume', session_id: 'new-1' })
  expect(await told($)).not.toContain('another session claimed')
})

test('#439: when the lines are not known nothing is sent and nothing is taken back', async ($, on) => {
  const w = world(on, undefined, { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', {})
  w.faults.key = 'delivered:old-1'
  w.ids.now = 'new-1'
  expect(await told($, MANAGER)).toContain('stopped part way')
  // An id that changed with no clear: no claim has run for it, so the record is not its own.
  w.ids.now = 'other-1'
  expect(await told($)).toBe('')
  w.ids.now = 'new-1'
  // The earlier line was neither taken back nor lost: the fact still holds and was sent.
  expect(await told($)).toBe('')
})

// A start line another session sends (#443). `prompt.submit` is raised for a
// peer's message, as the live runs of 2026-12-26 showed: the claim is read there
// alone, and the other events that carry the text claim nothing.

const FRAME = (text: string) =>
  `Another Claude session sent a message:\n<cross-session-message from="x">\n${text}\n</cross-session-message>`
/** The delivery reaches the session, before it is queued. */
const received = ($: Engine, text: string) =>
  $.session.receive({ text, origin: { kind: 'peer' } } as never)
/** The prompt as another session's message enters it. */
const submitted = ($: Engine, text: string) =>
  $.prompt.submit({ text, wait: false, isMeta: true, origin: { kind: 'peer' } } as never)
/** The settings event, as it follows `prompt.submit`; what the model reads beside the prompt. */
const settled = async ($: Engine, prompt: string, source = 'system') =>
  (((await $.classic.UserPromptSubmit({ prompt, source } as never)).additionalContext ?? []) as string[]).join('\n')
const turned = ($: Engine, text: string, turnId = 't1') => $.turn.start({ text, turnId })

test('#443: a start line that only session.receive, the settings event or turn.start carries claims nothing: the claim is read at prompt.submit alone', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await received($, FRAME(MANAGER))
  expect(await settled($, FRAME(MANAGER))).toBe('')
  await turned($, FRAME(MANAGER))
  await $.classic.UserPromptSubmit({ prompt: tagged(MANAGER) } as never)
  expect(w.record('peer-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('closed')
  expect(w.files.get(OWN)).toBe(queue('old-1', 'other-9'))
})

test('#443: the events of a planner reset, in the order seen live, with the text in the tag alone, find one claim', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'peer-1' })
  await received($, tagged(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  await submitted($, tagged(MANAGER))
  const once = w.saved('peer-1')
  expect(once).toBeGreaterThan(0)
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('peer-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')
  const first = await settled($, tagged(MANAGER))
  await turned($, tagged(MANAGER))
  // No second claim: the record was written once more, by the turn's own start mark.
  expect(w.saved('peer-1')).toBe(once + 1)
  expect(first.match(/holds the manager role/g)?.length).toBe(1)
  expect(first).toContain('/start-lines/peer-1.md')
  expect(await settled($, 'go on', 'user')).toBe('')
})

test('#443: a text that is no start line, and a slash command, use up nothing: the first prompt that is read still claims by its start line', async ($, on) => {
  const w = world(on)
  w.ids.now = 'peer-1'
  await received($, FRAME('What is open today?'))
  await settled($, '/owner show', 'user')
  await turned($, 'What is open today?')
  expect(w.record('peer-1')).toBe(undefined)
  await $.prompt.submit({ text: '/owner show', wait: false, origin: { kind: 'composer' }, command: 'owner' } as never)
  expect(w.record('peer-1')).toBe(undefined)
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
})

// A prompt nobody typed uses no read up (#555): a note from another session, or
// the notice of a background task, that is no start line leaves the next prompt
// to be read.
const notice = ($: Engine, text: string) =>
  $.prompt.submit({ text, wait: false, isMeta: true, origin: { kind: 'task-notification' } } as never)

test('#555: a note from another session that is no start line leaves the read, so a start line another session sends claims and moves the entries', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await submitted($, FRAME('What is open today?'))
  expect(w.record('peer-1')).toBe(undefined)
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('peer-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('peer-1'))
})

test('#555: a note from another session, then a start line the owner types, claims', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await submitted($, FRAME('What is open today?'))
  await say($, MANAGER)
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
})

test('#555: the notice of a background task, then a start line, claims', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await notice($, '<task-notification>\nA task ended.\n</task-notification>')
  expect(w.record('peer-1')).toBe(undefined)
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
})

test('#555: two notes, then a start line, claim', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.ids.now = 'peer-1'
  await submitted($, FRAME('What is open today?'))
  await notice($, '<task-notification>\nA task ended.\n</task-notification>')
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
})

test('#627: a refused start line costs no role: a second one claims nothing while the holder runs, a third claims once it is down', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', HOLDER)
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('old-1'))
  w.other('old-1', { state: 'closed' })
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('peer-1'))
})

// #627: the role comes back whenever the start line comes. A later start line
// claims while the role is free, whatever came before it.
/** The app's own note that a session it started finished a turn: it has no origin. */
const appNote = ($: Engine) =>
  $.prompt.submit({ text: 'The session you started has finished a turn.', wait: false } as never)

const BEFORE: [string, ($: Engine) => Promise<unknown>][] = [
  ['a note of the app', appNote],
  ["another session's message", $ => submitted($, FRAME('What is open today?'))],
  ['a typed word', $ => say($, 'Hello')],
]

for (const [what, first] of BEFORE) {
  test(`#627: after ${what}, a start line another session sends claims while the role is free`, async ($, on) => {
    const w = world(on, new Map([[OWN, queue('old-1')]]))
    w.other('old-1', { state: 'closed' })
    w.ids.now = 'peer-1'
    await first($)
    await appNote($)
    await submitted($, FRAME(MANAGER))
    expect(w.record('peer-1')?.kind).toBe('manager')
    expect(w.record('peer-1')?.branch).toBe(BRANCH)
    expect(w.record('old-1')?.state).toBe('ended')
    expect(w.files.get(OWN)).toBe(queue('peer-1'))
    expect(await settled($, 'go on', 'user')).toContain('holds the manager role')
  })

  test(`#627: after ${what}, a typed start line claims while the role is free`, async ($, on) => {
    const w = world(on)
    w.other('old-1', { state: 'idle', beat: NOW - 4 * 30000 })
    w.ids.now = 'typed-1'
    await first($)
    await say($, MANAGER)
    expect(w.record('typed-1')?.kind).toBe('manager')
    expect(w.record('old-1')?.state).toBe('ended')
  })

  test(`#627: after ${what}, a later start line gives no role while a holder runs, sent or typed, and says so`, async ($, on) => {
    const w = world(on, new Map([[OWN, queue('old-1')]]))
    w.other('old-1', { state: 'busy' })
    w.ids.now = 'late-1'
    await first($)
    await submitted($, FRAME(MANAGER))
    await say($, MANAGER)
    expect(w.record('late-1')).toBe(undefined)
    expect(w.record('old-1')?.state).toBe('busy')
    expect(w.files.get(OWN)).toBe(queue('old-1'))
    expect(await settled($, 'go on', 'user')).toContain(`/owner role manager ${BRANCH}`)
  })
}

test('F4 of PR #634: a second refused start line in the next prompt is told too, and neither is told again after a compact', async ($, on) => {
  const w = world(on)
  w.other('old-1', HOLDER)
  w.ids.now = 'late-1'
  await say($, 'Hello')
  await submitted($, FRAME(MANAGER))
  expect(await settled($, FRAME(MANAGER))).toContain(`/owner role manager ${BRANCH}`)
  await submitted($, FRAME(MANAGER))
  expect(await settled($, FRAME(MANAGER))).toContain(`/owner role manager ${BRANCH}`)
  await $.classic.SessionStart({ source: 'compact', session_id: 'late-1' })
  expect(await settled($, 'go on', 'user')).toBe('')
})

test('#627: a later start line is refused while the records cannot be read whole', async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'closed' })
  w.faults.list = true
  w.ids.now = 'late-1'
  await say($, 'Hello')
  await say($, MANAGER)
  expect(w.record('late-1')).toBe(undefined)
  expect(await settled($, 'go on', 'user')).toContain('could not be read')
})

test('#627: a start line typed as the first prompt still takes over from a running holder', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'busy' })
  w.ids.now = 'typed-1'
  await say($, MANAGER)
  expect(w.record('typed-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('typed-1'))
})

const APP_BLOCKS =
  '<system-reminder>\nThe note on linked sessions.\n</system-reminder>\n<artifact-view-context>\nThe view.\n</artifact-view-context>\n'

test("#443: a typed start line behind the app's own blocks claims", async ($, on) => {
  const w = world(on)
  w.other('old-1', { state: 'busy' })
  w.ids.now = 'typed-1'
  await say($, `${APP_BLOCKS}${MANAGER}`)
  expect(w.record('typed-1')?.kind).toBe('manager')
  expect(w.record('typed-1')?.branch).toBe(BRANCH)
  expect(w.record('old-1')?.state).toBe('ended')
})

test("#443: a start line behind other words, or inside one of the app's blocks, claims nothing", async ($, on) => {
  const w = world(on)
  w.ids.now = 'typed-2'
  await say($, `Here it is.\n${APP_BLOCKS}${MANAGER}`)
  await say($, `<system-reminder>\n${MANAGER}\n</system-reminder>`)
  expect(w.record('typed-2')).toBe(undefined)
})

// Who may claim by a sent line (F11 of #443, the owner's decision, comment
// 8067226317): a start line a peer sends claims only when the role is free.
const HOLDER = { state: 'idle' } as const

test('F11: a sent start line while the holder is idle claims nothing, moves no entry, and the chat says so in one line with the command that takes the role', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]), { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', HOLDER)
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  expect(w.saved('peer-1')).toBe(0)
  expect(w.record('old-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('old-1'))
  expect(w.store.has('delivered:old-1')).toBe(true)
  expect(w.store.has('delivered:peer-1')).toBe(false)
  expect(w.lines.size).toBe(0)
  const said = await settled($, FRAME(MANAGER))
  expect(said.split('\n')).toHaveLength(1)
  expect(said).toContain(`/owner role manager ${BRANCH}`)
  expect(said).not.toContain('holds the manager role')
  expect(w.toasts.some(text => text.includes(`/owner role manager ${BRANCH}`))).toBe(true)
  // Said once; and the next prompt is not a first prompt, so nothing claims.
  expect(await settled($, 'go on', 'user')).toBe('')
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  // The command takes the role, as it does with a holder running.
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('peer-1'))
})

test('F11: a sent start line while the holder is busy claims nothing and moves no entry', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]), { 'delivered:old-1': { x: 'given' } })
  w.other('old-1', { state: 'busy' })
  w.ids.now = 'peer-1'
  await submitted($, tagged(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('busy')
  expect(w.files.get(OWN)).toBe(queue('old-1'))
  expect(w.store.has('delivered:old-1')).toBe(true)
  expect(await settled($, tagged(MANAGER))).toContain(`/owner role manager ${BRANCH}`)
})

for (const [word, fields] of [
  ['closed', { state: 'closed' }],
  ['cleared', { state: 'cleared' }],
  ['ended', { state: 'ended' }],
  ['stopped, its heartbeat three beats old', { state: 'idle', beat: NOW - 4 * 30000 }],
] as const)
  test(`F11: a sent start line after the holder is ${word} claims as today`, async ($, on) => {
    const w = world(on, new Map([[OWN, queue('old-1')]]))
    w.other('old-1', fields)
    w.ids.now = 'peer-1'
    await submitted($, FRAME(MANAGER))
    expect(w.record('peer-1')?.kind).toBe('manager')
    expect(w.record('peer-1')?.branch).toBe(BRANCH)
    if (fields.state !== 'ended') expect(w.record('old-1')?.state).toBe('ended')
    // An ended record's entries were moved by the claim that ended it.
    expect(w.files.get(OWN)).toBe(fields.state === 'ended' ? queue('old-1') : queue('peer-1'))
    expect(await settled($, FRAME(MANAGER))).toContain('holds the manager role')
  })

test('F11: a sent start line claims as today when the holder has another branch, kind or project', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: 'state/other-manager' })
  w.other('old-2', { kind: 'planner', role: 'planner' })
  w.other('old-3', { project: DYN })
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  for (const id of ['old-1', 'old-2', 'old-3']) expect(w.record(id)?.state).toBe('idle')
})

test('F11: a typed start line while the holder runs still takes over', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'busy' })
  w.ids.now = 'typed-1'
  await say($, MANAGER)
  expect(w.record('typed-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('typed-1'))
})

test('F11: an agent role while the holder runs still takes over, whether the first prompt is sent or typed', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', HOLDER)
  w.ids.now = 'agent-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'agent-1', agent_type: 'tools-central-builder-manager' })
  await submitted($, FRAME(MANAGER))
  expect(w.record('agent-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('agent-1'))
})

test('#555: an agent role whose first prompt is a note from another session that is no start line claims at that note', async ($, on) => {
  const w = world(on)
  w.ids.now = 'agent-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'agent-1', agent_type: 'tools-central-builder-manager' })
  await submitted($, FRAME('What is open today?'))
  expect(w.record('agent-1')?.kind).toBe('manager')
})

test('F11: /owner role while the holder runs still takes over', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'busy' })
  w.ids.now = 'cmd-1'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.record('cmd-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
})

// F1 of PR #483: a role whose records cannot be read is not known to be free.
const UNREAD: [string, (w: ReturnType<typeof world>) => void][] = [
  ['a record that comes back cut', w => void w.records.set('old-1.json', '{"id": "old-1", "ro')],
  ['a record whose read throws', w => void (w.faults.read = 'sessions/old-1.json')],
  ['a folder that cannot be listed', w => void (w.faults.list = true)],
]

for (const [what, spoil] of UNREAD) {
  test(`F1 of PR #483: with ${what}, a sent start line claims nothing, moves no entry, and the line says the records could not be read`, async ($, on) => {
    const w = world(on, new Map([[OWN, queue('old-1')]]), { 'delivered:old-1': { x: 'given' } })
    w.other('old-1', HOLDER)
    spoil(w)
    w.ids.now = 'peer-1'
    await submitted($, FRAME(MANAGER))
    expect(w.record('peer-1')).toBe(undefined)
    expect(w.saved('peer-1')).toBe(0)
    expect(w.files.get(OWN)).toBe(queue('old-1'))
    expect(w.store.has('delivered:old-1')).toBe(true)
    expect(w.store.has('delivered:peer-1')).toBe(false)
    const said = await settled($, FRAME(MANAGER))
    expect(said.split('\n')).toHaveLength(1)
    expect(said).toContain('could not be read')
    expect(said).toContain(`/owner role manager ${BRANCH}`)
    expect(said).not.toContain('holds the manager role')
    expect(said).not.toContain('is running')
    expect(w.toasts.some(text => text.includes('could not be read'))).toBe(true)
  })

  test(`F1 of PR #483: with ${what}, a typed start line goes on as today`, async ($, on) => {
    const typed = world(on, new Map([[OWN, queue('old-1')]]))
    typed.other('old-1', HOLDER)
    spoil(typed)
    typed.ids.now = 'typed-1'
    await say($, MANAGER)
    expect(typed.record('typed-1')?.kind).toBe('manager')
    expect(typed.record('typed-1')?.branch).toBe(BRANCH)
  })
}

test('F1 of PR #483: a record that is cut once and whole at the next read is judged by what it says', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'closed' })
  w.faults.once = 'sessions/old-1.json'
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
})

test('F1 of PR #483: a record that is cut once and whole at the next read, with the holder running, is refused as running', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', HOLDER)
  w.faults.once = 'sessions/old-1.json'
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  const said = await settled($, FRAME(MANAGER))
  expect(said).toContain('another session holds that role and is running')
  expect(said).not.toContain('could not be read')
})

test('F1 of PR #483: /owner role with unreadable records still claims', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', HOLDER)
  w.faults.list = true
  w.ids.now = 'cmd-1'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  expect(w.record('cmd-1')?.kind).toBe('manager')
})

test('F2 of PR #483: the refusal line is said once, not again after a compact, and not to another id', async ($, on) => {
  const w = world(on)
  w.other('old-1', HOLDER)
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(await settled($, FRAME(MANAGER))).toContain('/owner role manager')
  await $.classic.SessionStart({ source: 'compact', session_id: 'peer-1' })
  w.other('old-1', { state: 'closed' })
  expect(await settled($, 'go on', 'user')).toBe('')
})

test('F2 of PR #483: a refusal not yet told is not told to the id a clear gives the chat', async ($, on) => {
  const w = world(on)
  w.other('old-1', HOLDER)
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  w.ids.now = 'peer-2'
  expect(await settled($, 'go on', 'user')).toBe('')
})

test('F3 of PR #483: an agent role with no state branch is not given a running holder\'s branch by a sent line, and the line says it keeps its role', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('holder-1')]]))
  w.ids.now = 'agent-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'agent-1', agent_type: 'tools-central-builder-manager' })
  await say($, 'What is open today?')
  expect(w.record('agent-1')?.kind).toBe('manager')
  expect(w.record('agent-1')?.branch).toBe(undefined)
  w.other('holder-1', HOLDER)
  await submitted($, FRAME(MANAGER))
  expect(w.record('agent-1')?.branch).toBe(undefined)
  expect(w.record('holder-1')?.state).toBe('idle')
  expect(w.files.get(OWN)).toBe(queue('holder-1'))
  const said = await settled($, FRAME(MANAGER))
  expect(said).toContain('keeps its own role')
  expect(said).toContain(`/owner role manager ${BRANCH}`)
})

test('#443: a start line typed as the first prompt claims once, and the later events add no claim', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await say($, MANAGER)
  const once = w.saved('new-1')
  expect(once).toBeGreaterThan(0)
  expect(w.record('old-1')?.state).toBe('ended')
  await received($, MANAGER)
  await settled($, MANAGER, 'user')
  expect(w.saved('new-1')).toBe(once)
})

test('#443: an agent role claims once at its first prompt, and a start line at the later events claims nothing more', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await $.classic.SessionStart({ source: 'startup', session_id: 'new-1', agent_type: 'tools-central-builder-manager' })
  await say($, 'What is open today?')
  const once = w.saved('new-1')
  expect(w.record('new-1')?.kind).toBe('manager')
  await received($, FRAME(MANAGER))
  await settled($, FRAME(MANAGER))
  expect(w.saved('new-1')).toBe(once)
})

test('#443: /owner role claims once, and a start line at the later events claims nothing more', async ($, on) => {
  const w = world(on)
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await $.command.run({ command: 'owner', args: `role manager ${BRANCH}` })
  const once = w.saved('new-1')
  expect(w.record('new-1')?.kind).toBe('manager')
  await received($, FRAME(MANAGER))
  await settled($, FRAME(MANAGER))
  expect(w.saved('new-1')).toBe(once)
})

test('#443: an id that changed at a clear inside one process claims once, and a start line at the later events claims nothing more', async ($, on) => {
  const w = world(on)
  await say($, MANAGER)
  await $.session.end(CLEAR('old-1'))
  w.ids.now = 'new-1'
  await told($)
  const once = w.saved('new-1')
  expect(w.record('new-1')?.kind).toBe('manager')
  await received($, FRAME(MANAGER))
  await settled($, FRAME(MANAGER))
  expect(w.saved('new-1')).toBe(once)
})

// #438: a claim that could not read every session record says so.

test('#438: a claim whose listing of the records fails says that the take-over stopped, and names the session records', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', {})
  w.faults.list = true
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(text).toContain('stopped part way')
  expect(text).toContain('not moved: the session records')
  expect(w.record('new-1')?.kind).toBe('manager')
})

test('#438: a claim that meets a cut record names its id, and still takes over the others', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', {})
  w.records.set('c-1.json', '{"id": "c-1", "ki')
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(text).toContain('stopped part way')
  expect(text).toContain('not moved: the record of c-1.')
  expect(text).not.toContain('the session records')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('new-1'))
})

test('#438: each cut record is named, and a sent start line is refused as before', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'closed' })
  w.records.set('c-1.json', '{"id": "c-1", "ki')
  w.records.set('c-2.json', '')
  w.ids.now = 'peer-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('peer-1')).toBe(undefined)
  expect(await settled($, FRAME(MANAGER))).toContain('could not be read')

  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(text).toContain('not moved: the record of c-1; the record of c-2.')
})

test('#438: a record that is cut once and whole at the next read is taken over, and nothing is said, for a typed start line too', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]))
  w.other('old-1', { state: 'closed' })
  w.faults.cut = 'sessions/old-1.json'
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(w.record('new-1')?.kind).toBe('manager')
  expect(w.record('old-1')?.state).toBe('ended')
  expect(w.files.get(OWN)).toBe(queue('new-1'))
  expect(text).not.toContain('stopped part way')
  expect(text).not.toContain('not moved')
  expect(w.toasts.filter(one => one.includes('stopped part way'))).toHaveLength(0)
})

test('#438: a cut record beside one with no state branch: the line about the record left alone is sent', async ($, on) => {
  const w = world(on)
  w.other('old-1', { branch: undefined })
  w.records.set('c-1.json', '{"id": "c-1", "ki')
  w.ids.now = 'new-1'
  const text = await told($, MANAGER)
  expect(text).toContain('left alone the manager record of old-1')
  expect(text).toContain("until the queue's manager re-keys them")
  expect(text).toContain('not moved: the record of c-1')
})

// #438: the cases of `rekeyed` that went with rekey.test.ts (deleted in 6491d6b), each through a claim.

const GIVEN = '(b) no | pane, 2026-11-08 11:00:00, session session-9'
const NOTE = 'keep - Session: old-1 as it is | pane, 2026-11-08 11:05:00'
const FENCE = '```'

/** A claim by new-1 of the manager role, from old-1, over this queue text. */
async function rekeyClaim(
  on: On,
  $: Engine,
  text: string,
  fault?: (w: ReturnType<typeof world>) => void,
) {
  const w = world(on, new Map([[OWN, text]]))
  w.other('old-1', {})
  fault?.(w)
  w.ids.now = 'new-1'
  await say($, MANAGER)

  return w
}

test('#438 rekeyed: an Answer line and a Note line stay as they were', async ($, on) => {
  const text = `## Decisions

### [ ] Who merges
- Options: (a) yes; (b) no
- Session: old-1 (planner)
- Answer: ${GIVEN}
- Note: ${NOTE}
`
  const w = await rekeyClaim(on, $, text)
  expect(w.files.get(OWN)).toBe(text.replace('- Session: old-1 (planner)', '- Session: new-1 (planner)'))
  expect(w.files.get(OWN)).toContain(`- Answer: ${GIVEN}\n`)
  expect(w.files.get(OWN)).toContain(`- Note: ${NOTE}\n`)
})

test('#438 rekeyed: an entry that names a third id is left alone', async ($, on) => {
  const text = `## Decisions

### [ ] Who merges
- Session: old-1

### [ ] Third party
- Options: (a) yes; (b) no
- Session: session-3
`
  const w = await rekeyClaim(on, $, text)
  expect(w.files.get(OWN)).toBe(text.replace('- Session: old-1', '- Session: new-1'))
  expect(w.files.get(OWN)).toContain('### [ ] Third party\n- Options: (a) yes; (b) no\n- Session: session-3\n')
})

test('#438 rekeyed: an entry is judged by its first Session line, and counted once', async ($, on) => {
  const w = await rekeyClaim(
    on,
    $,
    `## Decisions

### [ ] Two lines
- Session: old-1
- Session: old-1 (again)

### [ ] Third id first
- Session: session-3
- Session: old-1
`,
  )
  expect(w.files.get(OWN)).toBe(`## Decisions

### [ ] Two lines
- Session: new-1
- Session: new-1 (again)

### [ ] Third id first
- Session: session-3
- Session: old-1
`)
  expect(w.toasts).toContain("Re-keyed 1 entry to this session's id")
})

test('#438 rekeyed: a Session field is read as the parser reads it: a space before the colon, the id on the next line, marks', async ($, on) => {
  const w = await rekeyClaim(
    on,
    $,
    `## Decisions

### [ ] Space before the colon
- Session : old-1

### [ ] Id on the next line
- Session:
  old-1 (planner)

### [ ] Marked
* **Session:** old-1
`,
  )
  expect(w.files.get(OWN)).toBe(`## Decisions

### [ ] Space before the colon
- Session : new-1

### [ ] Id on the next line
- Session:
  new-1 (planner)

### [ ] Marked
* **Session:** new-1
`)
  expect(w.toasts).toContain("Re-keyed 3 entries to this session's id")
})

test('#438 rekeyed: a block straight after a bare Session line names no id, as the parser reads it (F7 of #121)', async ($, on) => {
  const text = `## Decisions

### [ ] Block after the field
- Session:
${FENCE}
example
${FENCE}
old-1
`
  const w = await rekeyClaim(on, $, text)
  expect(w.files.get(OWN)).toBe(text)
  expect(w.toasts.filter(one => one.startsWith('Re-keyed'))).toHaveLength(0)
})

test('F2 of PR #504, rekeyed: a Session line inside a fenced block stays as written, and the entry\'s own line below it is re-keyed', async ($, on) => {
  const text = `## Decisions

### [ ] Fenced example
- Options: (a) yes; (b) no
${FENCE}
- Session: old-1
${FENCE}
- Session: old-1
`
  const w = await rekeyClaim(on, $, text)
  expect(w.files.get(OWN)).toBe(`## Decisions

### [ ] Fenced example
- Options: (a) yes; (b) no
${FENCE}
- Session: old-1
${FENCE}
- Session: new-1
`)
  expect(w.toasts).toContain("Re-keyed 1 entry to this session's id")
})

test('#347 rekeyed: an indented Session bullet inside a field is text, and is not re-keyed', async ($, on) => {
  const text = `## Decisions

### [ ] Indented example
- Options: (a) yes; (b) no
- Steps: first
  - Session: old-1
- Session: old-1
`
  const w = await rekeyClaim(on, $, text)
  expect(w.files.get(OWN)).toBe(`## Decisions

### [ ] Indented example
- Options: (a) yes; (b) no
- Steps: first
  - Session: old-1
- Session: new-1
`)
})

test('#438 rekeyed: a failed write of a queue file says that the take-over stopped, once', async ($, on) => {
  const text = queue('old-1')
  const w = await rekeyClaim(on, $, text, one => void (one.faults.write = 'NEEDS-OWNER.md'))
  expect(w.files.get(OWN)).toBe(text)
  expect(w.toasts.filter(one => one.includes('stopped part way'))).toHaveLength(1)
  expect(w.toasts.filter(one => one.startsWith('Re-keyed'))).toHaveLength(0)
  expect(w.record('old-1')?.state).toBe('idle')
  const first = await settled($, 'go on', 'user')
  expect(first.split('stopped part way')).toHaveLength(2)
  expect(await settled($, 'go on', 'user')).toBe('')
})

// #644: a cleared planner's chat knows itself by the app's own id of the chat,
// and takes its role back at any first message.
const PBRANCH = 'state/tools-central-planner'
/** Words of the fixed text a chat that took its role back is told, once. */
const KNOWN = "this chat is the planner's by the app's own id of the chat"
/** A planner's record in this chat, as its mod left it at the clear. */
const planned = (w: ReturnType<typeof world>, id: string, fields: Record<string, unknown> = {}) =>
  w.other(id, {
    kind: 'planner',
    role: 'central-planner',
    branch: PBRANCH,
    state: 'closed',
    chat: CHAT,
    beat: NOW - 10000,
    ...fields,
  })
const count = (text: string, part: string) => text.split(part).length - 1

const ORIGINS: [string, ($: Engine) => Promise<string>][] = [
  ['a typed word', $ => told($, 'Hello')],
  ["another session's message", async $ => {
    await submitted($, FRAME('What is open today?'))
    return settled($, FRAME('What is open today?'))
  }],
  ['a note of the app', async $ => {
    await appNote($)
    return settled($, 'The session you started has finished a turn.')
  }],
  ["a background task's notice", async $ => {
    await notice($, '<task-notification>\nA task ended.\n</task-notification>')
    return settled($, '<task-notification>\nA task ended.\n</task-notification>')
  }],
]

for (const [what, first] of ORIGINS) {
  test(`#644: ${what} gives a cleared planner's chat its role and the text, once`, async ($, on) => {
    const w = world(on, new Map([[OWN, queue('old-1')]]), {}, { [CHAT_VAR]: CHAT })
    planned(w, 'old-1')
    w.ids.now = 'new-1'
    const said = await first($)
    const one = w.record('new-1')
    expect(one?.kind).toBe('planner')
    expect(one?.branch).toBe(PBRANCH)
    expect(one?.role).toBe('central-planner')
    expect(one?.chat).toBe(CHAT)
    expect(w.record('old-1')?.state).toBe('ended')
    expect(w.files.get(OWN)).toBe(queue('new-1'))
    expect(count(said, KNOWN)).toBe(1)
    expect(said).toContain('holds the planner role')
    expect(await settled($, 'go on', 'user')).not.toContain(KNOWN)
  })
}

test('#644: after a compact the role lines come again and the text does not', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toContain(KNOWN)
  await $.classic.SessionStart({ source: 'compact', session_id: 'new-1' })
  const after = await settled($, 'go on', 'user')
  expect(after).toContain('holds the planner role')
  expect(after).not.toContain(KNOWN)
})

const NO_ROLE: [string, (w: ReturnType<typeof world>) => void, Record<string, string>?][] = [
  ["another chat's record", w => planned(w, 'old-1', { chat: CHAT_OLD })],
  ['a record of another kind that is newer in the same chat', w => {
    planned(w, 'old-1', { beat: NOW - 60000 })
    w.other('mgr-1', { state: 'closed', chat: CHAT, beat: NOW - 10000 })
  }],
  ['a record a claim has ended', w => planned(w, 'old-1', { state: 'ended', endedAt: NOW - 5000 })],
  ['a role that runs', w => planned(w, 'old-1', { state: 'idle', beat: NOW })],
  ["a role whose newest record is another chat's", w => {
    planned(w, 'old-1', { beat: NOW - 120000 })
    planned(w, 'old-2', { beat: NOW - 60000, chat: CHAT_OLD })
  }],
  ['a session that has a record of its own', w => {
    planned(w, 'old-1')
    w.other('new-1', { state: 'closed', beat: NOW - 600000 })
  }],
  ['a record that names no branch', w => planned(w, 'old-1', { branch: undefined })],
  ['a chat with no id', w => planned(w, 'old-1'), {}],
]

for (const [what, set, env] of NO_ROLE) {
  test(`#644: no role, and nothing said, for ${what}`, async ($, on) => {
    const w = world(on, undefined, {}, env ?? { [CHAT_VAR]: CHAT })
    set(w)
    const before = w.record('new-1')
    w.ids.now = 'new-1'
    const said = await told($, 'Hello')
    expect(w.record('new-1')).toEqual(before)
    expect(said).toBe('')
    expect(w.toasts).toEqual([])
  })
}

test('#644: a refused try says nothing, and the next prompt takes the role', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1', { state: 'busy', beat: NOW })
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toBe('')
  expect(w.toasts).toEqual([])
  expect(w.record('new-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('busy')
  planned(w, 'old-1', { state: 'closed' })
  const said = await told($, 'go on')
  expect(w.record('new-1')?.kind).toBe('planner')
  expect(count(said, KNOWN)).toBe(1)
})

test('#644: a read of the records that was not whole looks again at the next prompt', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.faults.list = true
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toBe('')
  expect(w.toasts).toEqual([])
  expect(w.record('new-1')).toBe(undefined)
  w.faults.list = false
  expect(await told($, 'go on')).toContain(KNOWN)
  expect(w.record('new-1')?.kind).toBe('planner')
})

test('#644: after one whole read with no match the session does not look again', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1', { chat: CHAT_OLD })
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toBe('')
  planned(w, 'old-1')
  expect(await told($, 'go on')).toBe('')
  expect(w.record('new-1')).toBe(undefined)
})

for (const [what, wrap] of [
  ['bare', (text: string) => text],
  ['inside a paste tag', (text: string) => `<pasted_content>\n${text}\n</pasted_content>`],
] as const) {
  test(`#644: a manager's start line as first text, ${what}, gives the manager's role in a planner's chat`, async ($, on) => {
    const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
    planned(w, 'old-1')
    w.other('mgr-1', { state: 'closed', beat: NOW - 60000 })
    w.ids.now = 'new-1'
    const said = await told($, wrap(MANAGER))
    expect(w.record('new-1')?.kind).toBe('manager')
    expect(w.record('new-1')?.branch).toBe(BRANCH)
    expect(w.record('old-1')?.state).toBe('closed')
    expect(w.record('mgr-1')?.state).toBe('ended')
    expect(said).not.toContain(KNOWN)
  })
}

test('#644 (F1 of PR #649): a record keeps a change made while the chat id is read', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  on('session.measure', ($$, e) => ({ changed: e.changed }))
  w.other('old-1', {})
  w.ids.now = 'new-1'
  await say($, MANAGER)
  expect(w.record('new-1')?.kind).toBe('manager')
  w.during.env = async () => {
    w.during.env = undefined
    await $.session.measure({ context: { tokens: 123456, window: 1000000 }, rateLimits: [], changed: ['context'] } as never)
  }
  await $.classic.SessionStart({ source: 'compact', session_id: 'new-1' })
  expect(w.record('new-1')?.tokens).toBe(123456)
  expect(w.record('new-1')?.chat).toBe(CHAT)
})

const CONSULTANT =
  "Act as the Supabase consultant of `benjamininja/skills-plugins-hooks-agents`. Load the session-rules skill. No state branch: it keeps no state file."

test('#644 M1: a start line of a role the mod does not track stops the chat taking the planner role by its id', async ($, on) => {
  const w = world(on, new Map([[OWN, queue('old-1')]]), {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.ids.now = 'new-1'
  await told($, CONSULTANT)
  expect(await told($, 'go on')).toBe('')
  expect(w.record('new-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('closed')
  expect(w.files.get(OWN)).toBe(queue('old-1'))
})

test('#644 M1: a start line of another role that was refused stops it too', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.other('mgr-1', { state: 'idle', beat: NOW })
  w.ids.now = 'new-1'
  await submitted($, FRAME(MANAGER))
  expect(w.record('new-1')).toBe(undefined)
  await told($, 'go on')
  expect(w.record('new-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('closed')
})

test('#644 M2: a chat that took its role by its id and lost it takes it back by a typed start line only while the role is free', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.ids.now = 'new-1'
  await told($, 'Hello')
  expect(w.record('new-1')?.kind).toBe('planner')
  // Another chat takes the role with /owner role planner: this record is ended, and that one runs.
  const mine = w.record('new-1')
  w.records.set('new-1.json', JSON.stringify({ ...mine, state: 'ended', endedAt: NOW }))
  planned(w, 'other-2', { state: 'idle', beat: NOW, chat: CHAT_OLD })
  await $.turn.start({ text: '', turnId: 't2' })
  await say($, PLANNER)
  expect(w.record('new-1')?.state).toBe('ended')
  expect(w.record('other-2')?.state).toBe('idle')
})

test('#644 M4: a record caught in the middle of a write at the first message is read again, and the chat takes its role', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.faults.cut = 'old-1'
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toContain(KNOWN)
  expect(w.record('new-1')?.kind).toBe('planner')
})

// M8 (the planner's ruling, issuecomment-8227281351): a session started from a
// chat's shell carries `CLAUDE_CODE_CHILD_SESSION` and never counts as that chat.
const CHILD = 'CLAUDE_CODE_CHILD_SESSION'

for (const [what, marker] of [['set', '1'], ['unreadable', THROWS]] as const) {
  test(`#644 M8: a session whose child marker is ${what} takes no role by the id, and its record has no chat`, async ($, on) => {
    const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT, [CHILD]: marker })
    planned(w, 'old-1')
    w.ids.now = 'child-1'
    expect(await told($, 'Hello')).toBe('')
    expect(w.record('child-1')).toBe(undefined)
    expect(w.record('old-1')?.state).toBe('closed')
    w.ids.now = 'child-2'
    await say($, MANAGER)
    expect(w.record('child-2')?.kind).toBe('manager')
    expect(w.record('child-2')).not.toHaveProperty('chat')
  })
}

test('#644 M8: after a child session ran in a cleared planner\'s chat, the chat still takes its role back', async ($, on) => {
  const env: Record<string, string> = { [CHAT_VAR]: CHAT, [CHILD]: '1' }
  const w = world(on, undefined, {}, env)
  planned(w, 'old-1')
  w.ids.now = 'child-1'
  await say($, MANAGER)
  expect(w.record('child-1')?.kind).toBe('manager')
  await $.session.end({ reason: 'other', sessionId: 'child-1' } as never)
  delete env[CHILD]
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toContain(KNOWN)
  expect(w.record('new-1')?.kind).toBe('planner')
})

test('#644: a claim that starts while the chat reads its records waits its turn: the read is not shared', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.ids.now = 'new-1'
  let said = ''
  w.during.list = async () => {
    said = JSON.stringify(await $.command.run({ command: 'owner', args: 'role manager' }))
  }
  await told($, 'Hello')
  expect(said).toContain('A claim is already running.')
  expect(w.record('new-1')?.kind).toBe('planner')
})

test('#644 (F2 of PR #649): a reload of the mod gives an open role chat its chat field', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  on('session.start', ($$, e) => ({ cwd: (e as { cwd?: string }).cwd }))
  on('command.register', () => ({ value: undefined }))
  w.other('old-1', { state: 'idle' })
  expect(w.record('old-1')).not.toHaveProperty('chat')
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' } as never)
  expect(w.record('old-1')?.chat).toBe(CHAT)
  expect(w.record('old-1')?.kind).toBe('manager')
})

test("#644 M10: a refused start line of the planner itself leaves the take-back on, and the next prompt takes the role", async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1', { state: 'busy', beat: NOW })
  w.ids.now = 'new-1'
  await submitted($, FRAME(PLANNER))
  expect(w.record('new-1')).toBe(undefined)
  planned(w, 'old-1', { state: 'closed' })
  const said = await told($, 'go on')
  expect(w.record('new-1')?.kind).toBe('planner')
  expect(w.record('new-1')?.branch).toBe(PBRANCH)
  expect(count(said, KNOWN)).toBe(1)
})

test("#644 M10: a refused line of another role before the planner's own still turns the take-back off", async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1', { state: 'busy', beat: NOW })
  w.other('mgr-1', { state: 'idle', beat: NOW })
  w.ids.now = 'new-1'
  await submitted($, FRAME(MANAGER))
  await submitted($, FRAME(PLANNER))
  expect(w.record('new-1')).toBe(undefined)
  planned(w, 'old-1', { state: 'closed' })
  expect(await told($, 'go on')).not.toContain(KNOWN)
  expect(w.record('new-1')).toBe(undefined)
  expect(w.record('old-1')?.state).toBe('closed')
})

test("#644 M11: a start line of another role that comes in while the records are read stops the take-back", async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.other('mgr-1', { state: 'idle', beat: NOW })
  w.ids.now = 'new-1'
  w.during.list = async () => {
    await submitted($, FRAME(MANAGER))
  }
  expect(await told($, 'Hello')).not.toContain(KNOWN)
  expect(w.record('new-1')?.kind).not.toBe('planner')
  expect(w.record('old-1')?.state).toBe('closed')
})

test("#644 M11: the planner's own line that comes in while the records are read leaves the take-back on", async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.ids.now = 'new-1'
  w.during.list = async () => {
    await submitted($, FRAME(PLANNER))
  }
  expect(await told($, 'Hello')).toContain(KNOWN)
  expect(w.record('new-1')?.kind).toBe('planner')
})

test('#644 M12: a read of a record that throws is tried again, and the chat takes its role at the same prompt', async ($, on) => {
  const w = world(on, undefined, {}, { [CHAT_VAR]: CHAT })
  planned(w, 'old-1')
  w.faults.once = 'sessions/old-1'
  w.ids.now = 'new-1'
  expect(await told($, 'Hello')).toContain(KNOWN)
  expect(w.record('new-1')?.kind).toBe('planner')
})

