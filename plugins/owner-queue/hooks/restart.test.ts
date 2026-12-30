import { expect, mock, test } from 'claude-code/testing'
import type { Engine, On } from 'claude-code/testing'

// #563: the pane sends a cleared planner its own start line, on the planner's own note.

const QUEUE_PATH = '.claude/memory/NEEDS-OWNER.md'
const QUEUE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) yes; (b) no
- Session: planner-2
`
const START = Date.UTC(2026, 11, 27, 12, 0, 0)
const MINUTE = 60000
const PROJECT = 'C:/work/tools/.claude/memory/NEEDS-OWNER.md'
const BRANCH = 'state/tools-central-planner'
// A session id is a plain UUID; the app's own id of the chat, `local_` and a UUID, is another thing and survives a clear.
const PLANNER = '870fe17e-fc73-42cb-8487-dc52105460cd'
const NEW = 'a3f2e1d0-9b8c-4d7e-8f6a-5b4c3d2e1f0a'
const APP = 'local_1b6c9d0e-4f2a-4c3b-8d5e-7a9f0c1b2d3e'
const OTHER_APP = 'local_9e8d7c6b-5a49-4382-b1a0-0f1e2d3c4b5a'
const LINE =
  "Act as the central-planner of `benjamininja/skills-plugins-hooks-agents`. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: `state/tools-central-planner`. Act on the state file's Next list."
const MANAGER_LINE =
  "Act as the builder manager of `benjamininja/skills-plugins-hooks-agents`. Load the session-rules skill. State branch: `state/tools-central-builder-manager`. Act on the Next list."
const SENT = `${LINE}\n\nSent by the owner-queue pane for this planner's own restart. No reply to the sending chat is expected. A chat that already holds another role, or that has already started from this line, does nothing with it.`

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

type File = { text: string; mtime: number; version: number }
type Delivery = { isDelivered: true } | { isDelivered: false; reason: string }

/**
 * The mod's own data folders (`sessions`, `restarts`, `start-lines`, `requests`)
 * are kept under one fixed name, whatever folder the engine gives the plugin.
 */
const DATA = 'DATA'
const FOLDERS = /^.*\/(sessions|restarts|start-lines|requests)(\/|$)/

/** The engine beneath the mod: a file system with file times and versions, a clock, a chat, a send. */
function world(on: On) {
  const files = new Map<string, File>([[QUEUE_PATH, { text: QUEUE, mtime: START, version: 1 }]])
  const sends: { to: unknown; text: string }[] = []
  const toasts: string[] = []
  const copied: string[] = []
  const ids = { now: 'observer-1' }
  const faults = { remove: false, removeNote: false, send: false }
  const answer: { value: Delivery } = { value: { isDelivered: true } }
  /** A test's own step, run right after a write has landed. */
  const after: { write?: (path: string) => void } = {}
  mock.store(on)
  const time = mock.clock(on, { now: START })
  mock.env(on, { USERPROFILE: 'C:/home' })
  const slash = (path: string) => {
    const one = path.replaceAll('\\', '/')

    return one.endsWith(`/${QUEUE_PATH}`) ? QUEUE_PATH : one.replace(FOLDERS, `${DATA}/$1$2`)
  }
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    const one = files.get(slash(e.path))
    if (one === undefined) throw new Error('missing')

    return { value: one.text }
  })
  on('fs.write', ($$, e) => {
    const key = slash(e.path)
    const was = files.get(key)
    if (e.ifVersion !== undefined) {
      const version = was?.version ?? 0
      if (e.ifVersion !== version) return { value: { isSet: false, version } }
      files.set(key, { text: e.text, mtime: time.now(), version: version + 1 })
      after.write?.(key)

      return { value: { isSet: true, version: version + 1 } }
    }
    files.set(key, { text: e.text, mtime: time.now(), version: (was?.version ?? 0) + 1 })

    return { value: undefined }
  })
  on('fs.remove', ($$, e) => {
    if (faults.remove || (faults.removeNote && e.path.endsWith('.md')))
      throw new Error('the file is held')
    files.delete(slash(e.path))

    return { value: undefined }
  })
  on('fs.exists', ($$, e) => ({ value: files.has(slash(e.path)) }))
  on('fs.stat', ($$, e) => {
    const one = files.get(slash(e.path))
    if (one === undefined) throw new Error('ENOENT')

    return {
      value: {
        kind: 'file' as const,
        size: one.text.length,
        mtimeMs: one.mtime,
        isLink: false,
        version: one.version,
      },
    }
  })
  on('fs.list', ($$, e) => {
    const dir = `${slash(e.path ?? '')}/`
    const value = [...files]
      .filter(([path]) => path.startsWith(dir) && !path.slice(dir.length).includes('/'))
      .map(([path, one]) => ({
        name: path.slice(dir.length),
        kind: 'file' as const,
        size: one.text.length,
        mtimeMs: one.mtime,
        isLink: false,
      }))
    if (value.length === 0) throw new Error('ENOENT')

    return { value }
  })
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: ids.now }))
  on('session.end', ($$, e) => ({ sessionId: e.sessionId }))
  on('session.start', ($$, e) => ({ cwd: e.cwd }))
  on('turn.start', ($$, e) => ({ turnId: e.turnId }))
  on('turn.complete', () => ({ text: '' }))
  on('session.measure', ($$, e) => ({ changed: e.changed }))
  on('classic.SessionStart', () => ({}))
  on('classic.UserPromptSubmit', () => ({}))
  on('prompt.submit', ($$, e) => ({ text: e.text }))
  on('session.send', ($$, e) => {
    sends.push({ to: e.to, text: e.text })
    if (faults.send) throw new Error('the send broke')

    return answer.value
  })
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', ($$, e) => {
    toasts.push(e.text)

    return { value: undefined }
  })
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.copy', ($$, e) => {
    copied.push(e.text)

    return { value: { isCopied: true } }
  })
  on('command.register', () => ({ value: undefined }))

  /** A file written as the engine would hold it, with a version of 1. */
  const put = (path: string, text: string, mtime = time.now()) =>
    files.set(path, { text, mtime, version: 1 })

  const made = { files, sends, toasts, copied, ids, faults, answer, after, time, put }
  current = made

  return made
}

type World = ReturnType<typeof world>

const EVERY_MS = 15000
/** The world of the running test, so a read can move its clock. */
let current: ReturnType<typeof world> | undefined
const started = new WeakSet<object>()

/**
 * One chat's reads: a pane Refresh, which sends nothing, and then the clock's
 * own read, 15 seconds on, which is the only read that may send (F1 of PR #568).
 * `/owner` loads the queue first, so the Refresh button is drawn.
 */
const read = async ($: Engine) => {
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'refresh' })
  await ui.unmount()
  if (!started.has($)) {
    started.add($)
    await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  }
  await current?.time.advance(EVERY_MS)
}

const record = (id: string, fields: Record<string, unknown> = {}) =>
  JSON.stringify({
    id,
    role: 'central-planner',
    kind: 'planner',
    project: PROJECT,
    branch: BRANCH,
    name: 'Tools planner',
    state: 'closed',
    turnStart: START,
    turnEnd: START + 3000,
    workStart: START,
    tokens: 310000,
    beat: START + 3000,
    ran: 0,
    sent: {},
    ...fields,
  })

type Plan = {
  /** The record's own fields, over a closed planner's. */
  record?: Record<string, unknown>
  /** The note's text; `null` for no note. */
  note?: string | null
  /** The start line's text; `null` for no file. */
  line?: string | null
  noteAt?: number
  lineAt?: number
}

/**
 * A planner whose chat was cleared: its record, its start line and its note, as
 * its own mod and its own prep left them. Its last turn started at START, the
 * start line was written a second after, the note two seconds after.
 */
function cleared(w: World, plan: Plan = {}) {
  w.put(`${DATA}/sessions/${PLANNER}.json`, record(PLANNER, plan.record), START + 3000)
  if (plan.line !== null)
    w.put(`${DATA}/start-lines/${PLANNER}.md`, plan.line ?? LINE, plan.lineAt ?? START + 1000)
  if (plan.note !== null)
    w.put(`${DATA}/restarts/${PLANNER}.md`, plan.note ?? APP, plan.noteAt ?? START + 2000)
}

/** A session of the same role that runs now: the one Ben started again. */
const running = (w: World) =>
  w.put(
    `${DATA}/sessions/${NEW}.json`,
    record(NEW, { state: 'idle', turnStart: 0, turnEnd: 0, tokens: 0, beat: w.time.now() }),
  )

const left = (w: World) => [...w.files.keys()].filter(path => path.includes('/restarts/'))
const SENT_FILE = `${DATA}/restarts/${PLANNER}.sent`

test('a note, a closed record and a fresh start line: the pane sends the line once, to the id in the note', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
  expect(w.files.has(SENT_FILE)).toBe(true)

  // No second send, at the next read or the one after.
  await read($)
  await w.time.advance(MINUTE)
  await read($)
  expect(w.sends).toHaveLength(1)
})

test('the timer of a chat that holds no role sends too', async ($, on) => {
  const w = world(on)
  cleared(w)
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  expect(w.sends).toHaveLength(0)

  await w.time.advance(2 * MINUTE)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a record left on busy with a heartbeat older than 90 seconds is as good: one send', async ($, on) => {
  const w = world(on)
  cleared(w, { record: { state: 'busy' } })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a record that says cleared is as good as a closed one', async ($, on) => {
  const w = world(on)
  cleared(w, { record: { state: 'cleared' } })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('two open chats: the one that creates the .sent file sends, the other does nothing', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  // Another chat's pane was first: its file is there.
  w.put(SENT_FILE, '')

  await read($)
  expect(w.sends).toHaveLength(0)
})

test('two reads at once in one chat send once', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await Promise.all([ui.press({ key: 'refresh' }), ui.press({ key: 'refresh' })])
  await ui.unmount()
  // A pane Refresh sends nothing: the clock's read does, once.
  await w.time.advance(EVERY_MS)
  expect(w.sends).toHaveLength(1)
})

test('the records are read once more right before the send: a role that started meanwhile gets nothing', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  // The new session claims the role while the pane creates its .sent file.
  w.after.write = path => {
    if (path === SENT_FILE) running(w)
  }

  await read($)
  expect(w.sends).toHaveLength(0)
})

// Each condition of the table, failed alone: nothing is sent and no .sent file is made.
type Fail = { name: string; plan?: Plan; wait?: number; after?: (w: World) => void }
const FAILS: Fail[] = [
  { name: 'no note', plan: { note: null } },
  // The start line is kept fresh, so only the note is older than the last turn.
  // #627: the turn after the note ended, so the app dropped the clear.
  { name: "a note older than the record's last turn, which ended", plan: { record: { turnStart: START + 5000, turnEnd: START + 7000 }, lineAt: START + 6000 } },
  // #627: a turn that never ended, but began more than a minute after the note, is no crossed clear.
  { name: 'a note older than an unfinished turn that began over a minute after it', plan: { record: { turnStart: START + 2000 + MINUTE + 1000 } } },
  // #644: the clock's read comes 15 seconds after the start, so the note is 17 seconds old.
  { name: 'a note under 20 seconds old', wait: 4000 },
  { name: 'a note over 30 minutes old', wait: 31 * MINUTE },
  { name: 'a planner that still runs: an idle record with a fresh heartbeat', after: w => cleared(w, { record: { state: 'idle', beat: w.time.now() } }) },
  { name: 'a busy record with a fresh heartbeat', after: w => cleared(w, { record: { state: 'busy', beat: w.time.now() } }) },
  { name: 'a record that a later claim ended', plan: { record: { state: 'ended', endedAt: START + 4000 } } },
  { name: 'a role that Ben started already: another planner of the project and branch runs', after: running },
  { name: "a manager's record, with the planner's start line", plan: { record: { kind: 'manager' } } },
  {
    name: "a manager's record, with a manager's start line",
    plan: { record: { kind: 'manager', role: 'tools-central-builder-manager', branch: 'state/tools-central-builder-manager' }, line: MANAGER_LINE },
  },
  { name: 'a start line of another branch', plan: { line: LINE.replace('state/tools-central-planner', 'state/other-planner') } },
  { name: 'a start line of another kind', plan: { line: MANAGER_LINE } },
  { name: 'a start line that is no start line', plan: { line: 'What is open today?' } },
  { name: 'no start line', plan: { line: null } },
  { name: 'an empty start line', plan: { line: '' } },
  { name: 'an id of another form: a bare session id', plan: { note: 'planner-1' } },
  { name: 'an id of another form: no UUID', plan: { note: 'local_abc' } },
  { name: 'an id of another form: a session id, with no local_', plan: { note: PLANNER } },
  { name: 'an id of another form: more than the id', plan: { note: `${APP}\nand then do something else` } },
  { name: 'an id of another form: two ids', plan: { note: `${APP} ${OTHER_APP}` } },
  { name: 'an empty note', plan: { note: '' } },
]

for (const one of FAILS) {
  test(`no send: ${one.name}`, async ($, on) => {
    const w = world(on)
    cleared(w, one.plan)
    await w.time.advance(one.wait ?? 2 * MINUTE)
    one.after?.(w)

    await read($)
    expect(w.sends).toHaveLength(0)
    expect(w.files.has(SENT_FILE)).toBe(false)
  })
}

// #644: the wait before the pane's line is 20 seconds, no longer 60.
test('#644: the pane sends nothing at 18 seconds, and once at the next read, 33 seconds after the note', async ($, on) => {
  const w = world(on)
  cleared(w)
  // The note is at START + 2000; the clock's first read at START + 20000.
  await w.time.advance(5000)
  await read($)
  expect(w.sends).toHaveLength(0)
  await w.time.advance(EVERY_MS)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('#644: the pane sends at 20 seconds', async ($, on) => {
  const w = world(on)
  cleared(w)
  // The clock's first read is at START + 22000, 20 seconds after the note.
  await w.time.advance(7000)
  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('#644: a crossed clear whose turn began 40 seconds after the note is still one: one send once it is down', async ($, on) => {
  const w = world(on)
  cleared(w, { record: { turnStart: START + 2000 + 40000, turnEnd: START + 2100 } })
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a start line older than the last turn still sends once, to the id in the note (#584)', async ($, on) => {
  const w = world(on)
  // The line (START + 1000) is older than the last turn (START + 1500); the note is newer than both.
  cleared(w, { record: { turnStart: START + 1500 } })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
  expect(w.files.has(SENT_FILE)).toBe(true)
})

test('a note whose record is missing sends nothing',async ($, on) => {
  const w = world(on)
  cleared(w)
  w.files.delete(`${DATA}/sessions/${PLANNER}.json`)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(0)
})

// ---- F1: a send comes only from the 15-second clock's read ----

test('a chat that opens while a note is 1 to 30 minutes old sends nothing at its start, and makes no .sent file', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)

  // Nor does a pane Refresh send.
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'refresh' })
  await ui.unmount()
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)
})

test('no other chat open: the owner types the start line into the cleared chat, the role is claimed, and nothing is ever sent', async ($, on) => {
  const w = world(on)
  // The planner's project is the one this chat's claim names, so the claim ends its record.
  cleared(w, { record: { project: QUEUE_PATH } })
  await w.time.advance(2 * MINUTE)

  // The cleared chat runs the mod at its first message: its start, then the typed line.
  w.ids.now = NEW
  await $.session.start({ cwd: 'C:/work/tools', source: 'startup' })
  await $.prompt.submit({ text: LINE, wait: false, origin: { kind: 'composer' } } as never)
  const mine = w.files.get(`${DATA}/sessions/${NEW}.json`)
  expect(mine === undefined ? undefined : JSON.parse(mine.text).kind).toBe('planner')

  await w.time.advance(10 * MINUTE)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)
})

test("an open chat with no role still sends at its clock's read, once", async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  await $.session.start({ cwd: 'C:/work/here', source: 'startup' })
  expect(w.sends).toHaveLength(0)

  await w.time.advance(EVERY_MS)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
  await w.time.advance(5 * MINUTE)
  expect(w.sends).toHaveLength(1)
})

// ---- F2: a note of a role that runs again under the same id is tidied ----

test('a note older than the last turn of its own record, while that session runs again: the note and the .sent file are removed', async ($, on) => {
  const w = world(on)
  cleared(w)
  w.put(SENT_FILE, '')
  await w.time.advance(2 * MINUTE)
  // The old conversation is resumed under the same id: it runs, and its turn began after the note and
  // ended (#627: a turn that never ended may be a clear that a message crossed).
  cleared(w, { record: { state: 'idle', beat: w.time.now(), turnStart: START + 5000, turnEnd: START + 8000 }, lineAt: START + 6000 })
  expect(left(w)).toHaveLength(2)

  await read($)
  expect(left(w)).toHaveLength(0)
  expect(w.sends).toHaveLength(0)
})

test('a fresh note of a session that still runs is left alone', async ($, on) => {
  const w = world(on)
  cleared(w)
  w.put(SENT_FILE, '')
  await w.time.advance(2 * MINUTE)
  cleared(w, { record: { state: 'busy', beat: w.time.now() } })

  await read($)
  expect(left(w)).toHaveLength(2)
  expect(w.sends).toHaveLength(0)
})

// ---- F4: records that can't all be read whole: no send at that read ----

const CUT = `${DATA}/sessions/${NEW}.json`

test('one cut record beside a good note: nothing is sent and no .sent file is made, the card still comes, and the next read tries again', async ($, on) => {
  const w = world(on)
  cleared(w)
  w.put(CUT, '{"id": "a3f2e1d0", "ro')
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)

  await w.time.advance(4 * MINUTE)
  await read($)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)
  expect(await card($)).toBe(true)

  // The record is whole at the next read: the send comes then.
  w.files.delete(CUT)
  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a record cut at the second read, right before the send: nothing is sent, and the .sent file goes so that the next read tries again', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  w.after.write = path => {
    if (path === SENT_FILE) w.put(CUT, '{"id": "a3f2e1d0", "ro')
  }

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)

  w.after.write = undefined
  w.files.delete(CUT)
  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

// ---- the card: read from the files alone, in every pane ----

const CARD = /was cleared at .* and has not started again/
const card = async ($: Engine) => {
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  const found = await ui.find({ text: CARD })
  await ui.unmount()

  return found !== undefined
}

test('no card at 3 minutes; one at 6, with Copy start line, on both pages, in a pane that sent nothing', async ($, on) => {
  const w = world(on)
  cleared(w)
  w.put(SENT_FILE, '')
  await w.time.advance(3 * MINUTE)
  await read($)
  expect(await card($)).toBe(false)

  await w.time.advance(3 * MINUTE)
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  expect(await ui.find({ text: CARD })).toBeDefined()
  expect(await ui.find({ key: `restart-line:${PLANNER}` })).toBeDefined()
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: CARD })).toBeDefined()
  expect(w.sends).toHaveLength(0)
  await ui.unmount()
})

test("Copy start line puts the planner's start line on the clipboard", async ($, on) => {
  const w = world(on)
  cleared(w)
  w.put(SENT_FILE, '')
  await w.time.advance(6 * MINUTE)
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `restart-line:${PLANNER}` })

  expect(w.copied).toEqual([LINE])
  await ui.unmount()
})

test('isDelivered false, and no start after a send: the card comes, and nothing is sent a second time', async ($, on) => {
  const w = world(on)
  w.answer.value = { isDelivered: false, reason: 'nobody by that id' }
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(1)
  await w.time.advance(MINUTE)
  await read($)
  await w.time.advance(4 * MINUTE)
  await read($)
  expect(w.sends).toHaveLength(1)
  expect(await card($)).toBe(true)
})

test('a line that was delivered and that no chat took up gives the card too, and nothing is sent again', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sends).toHaveLength(1)

  await w.time.advance(5 * MINUTE)
  await read($)
  expect(await card($)).toBe(true)
  expect(w.sends).toHaveLength(1)
})

test('a planner that still runs gives no card, and neither does a note older than the last turn', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(6 * MINUTE)
  cleared(w, { record: { state: 'idle', beat: w.time.now() } })
  await read($)
  expect(await card($)).toBe(false)

  // #627: a turn after the note that ended; one that never ended is a crossed clear.
  cleared(w, { record: { turnStart: START + 5000, turnEnd: START + 7000 }, lineAt: START + 6000 })
  await read($)
  expect(await card($)).toBe(false)
})

test('the card is gone after 12 hours', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(13 * 60 * MINUTE)

  await read($)
  expect(await card($)).toBe(false)
})

test('the role runs again: the card is gone, and the note and the .sent file are removed', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sends).toHaveLength(1)
  expect(left(w)).toHaveLength(2)
  await w.time.advance(4 * MINUTE)
  await read($)
  expect(await card($)).toBe(true)

  // The new session claims the role: the old record is ended, the new one runs.
  w.put(`${DATA}/sessions/${PLANNER}.json`, record(PLANNER, { state: 'ended', endedAt: w.time.now() }))
  running(w)
  await read($)
  expect(await card($)).toBe(false)
  expect(left(w)).toHaveLength(0)
  expect(w.sends).toHaveLength(1)
})

test('a removal that fails changes nothing: the files stay, and there is no card and no second send', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  await read($)
  await w.time.advance(4 * MINUTE)
  running(w)
  w.faults.remove = true

  await read($)
  expect(await card($)).toBe(false)
  expect(left(w)).toHaveLength(2)
  expect(w.sends).toHaveLength(1)
})

test('a note that cannot be removed keeps its .sent file: the marker never goes first, so no second send', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sends).toHaveLength(1)
  // The role runs again and goes down again, with the note too young to be old.
  running(w)
  w.faults.removeNote = true
  await read($)
  expect(left(w)).toHaveLength(2)

  w.put(`${DATA}/sessions/${NEW}.json`, record(NEW, { state: 'closed', beat: w.time.now() - 10 * MINUTE }))
  w.put(`${DATA}/sessions/${PLANNER}.json`, record(PLANNER, { state: 'closed' }), START + 3000)
  await read($)
  expect(w.sends).toHaveLength(1)
})

// ---- #627, part 2: a clear that a message crossed counts as a clear ----

/**
 * The shape of cases B, 3 and 4: the turn that wrote the note ended (START + 2100), a
 * message opened a turn half a second after the note (START + 2500), and that turn never
 * ended, so `turnEnd` is before `turnStart`.
 */
const CROSSED = { turnStart: START + 2500, turnEnd: START + 2100 }

test('a clear that a message crossed, with the record closed (cases B and 4): one send', async ($, on) => {
  const w = world(on)
  cleared(w, { record: CROSSED })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
  await read($)
  expect(w.sends).toHaveLength(1)
})

test('a clear that a message crossed, with the record cleared: one send', async ($, on) => {
  const w = world(on)
  cleared(w, { record: { ...CROSSED, state: 'cleared' } })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a clear that a message crossed, while the record still looks busy (case 3): the note stays and nothing is sent; once it is down, one send', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(MINUTE)
  // The crossed turn's record keeps beating for a while, as busy.
  cleared(w, { record: { ...CROSSED, state: 'busy', beat: w.time.now() } })

  await read($)
  expect(left(w)).toEqual([`${DATA}/restarts/${PLANNER}.md`])
  expect(w.sends).toHaveLength(0)

  // Its heartbeat stops: more than 90 seconds old, the record counts as stopped.
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sends).toEqual([{ to: APP, text: SENT }])
})

test('a clear that a message crossed, while the record looks idle: the note stays and nothing is sent', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  cleared(w, { record: { ...CROSSED, state: 'idle', beat: w.time.now() } })

  await read($)
  expect(left(w)).toEqual([`${DATA}/restarts/${PLANNER}.md`])
  expect(w.sends).toHaveLength(0)
})

test('a clear the app dropped: the turn after the note ended and the chat was closed later; no send and no card', async ($, on) => {
  const w = world(on)
  cleared(w, { record: { turnStart: START + 2500, turnEnd: START + 40000, beat: START + 40000 } })
  await w.time.advance(6 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)
  expect(await card($)).toBe(false)
})

// F1 of PR #634's review: a resume writes `turnEnd: 0` and keeps `turnStart`, so a
// dropped clear whose chat was resumed must not read as a crossed one.
const RESUMED = { turnStart: START + 2500, turnEnd: 0 }

test('a dropped clear whose chat was resumed and closed with no new turn (turnEnd 0): no send and no card', async ($, on) => {
  const w = world(on)
  cleared(w, { record: RESUMED })
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(w.files.has(SENT_FILE)).toBe(false)
  await w.time.advance(4 * MINUTE)
  await read($)
  expect(await card($)).toBe(false)
})

test('a dropped clear whose chat was resumed and runs (turnEnd 0): the note is tidied', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  cleared(w, { record: { ...RESUMED, state: 'idle', beat: w.time.now() } })

  await read($)
  expect(left(w)).toHaveLength(0)
  expect(w.sends).toHaveLength(0)
})

// ---- #627, part 3: each send leaves a trace in its marker ----

test('F2: a second judgement that gives a card but no send names why: the start line is gone', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(6 * MINUTE)
  w.after.write = path => {
    if (path === SENT_FILE) w.files.delete(`${DATA}/start-lines/${PLANNER}.md`)
  }

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(marker(w)).toMatch(/^observer-1 \S+ judged again: no, the planner's own start line is not there$/m)
})

test('F3: a second read that is not whole, with a marker that cannot be removed, leaves a trace', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  w.after.write = path => {
    if (path === SENT_FILE) {
      w.put(CUT, '{"id": "a3f2e1d0", "ro')
      w.faults.remove = true
    }
  }

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(marker(w)).toMatch(/^observer-1 \S+ judged again: no, the records could not be read whole, and the marker could not be taken back$/m)
})

const marker = (w: World) => w.files.get(SENT_FILE)?.text ?? ''

test('a send that went: the marker names the sending session, the time and "sent", and holds no start line', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(1)
  expect(marker(w)).toMatch(/^observer-1 \d{4}-\d\d-\d\dT[\d:.]+Z sent$/m)
  expect(marker(w)).not.toContain('Act as the')
})

test('a send judged again and no: the marker names the condition that failed', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  w.after.write = path => {
    if (path === SENT_FILE) running(w)
  }

  await read($)
  expect(w.sends).toHaveLength(0)
  expect(marker(w)).toMatch(/^observer-1 \S+ judged again: no, the role runs again$/m)
})

test('a send that session.send refused: the marker gives its reason', async ($, on) => {
  const w = world(on)
  w.answer.value = { isDelivered: false, reason: 'nobody by that id' }
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(marker(w)).toMatch(/^observer-1 \S+ refused: nobody by that id$/m)
})

test('a send that broke: the marker gives the fault', async ($, on) => {
  const w = world(on)
  w.faults.send = true
  cleared(w)
  await w.time.advance(2 * MINUTE)

  await read($)
  expect(w.sends).toHaveLength(1)
  // The engine words the fault of a hook that throws in its own way.
  expect(marker(w)).toMatch(/^observer-1 \S+ fault: \S.*$/m)
  // The fault costs no second send.
  await read($)
  expect(w.sends).toHaveLength(1)
})

test('a marker removed while the send runs is not made again by its trace', async ($, on) => {
  const w = world(on)
  cleared(w)
  await w.time.advance(2 * MINUTE)
  w.after.write = path => {
    if (path === SENT_FILE) w.files.delete(SENT_FILE)
  }

  await read($)
  expect(w.sends).toHaveLength(1)
  expect(w.files.has(SENT_FILE)).toBe(false)
})

// ---- the planner's own line ----

const told = async ($: Engine) =>
  (
    ((await $.classic.UserPromptSubmit({ prompt: 'go on', source: 'system' } as never)).additionalContext ??
      []) as string[]
  ).join('\n')

const enroll = async ($: Engine, id: string, agent: string) => {
  await $.classic.SessionStart({ source: 'startup', session_id: id, agent_type: agent })
  await $.prompt.submit({ text: 'What is open today?', wait: false, origin: { kind: 'composer' } } as never)
}

test('a planner is told where to write its note, and when', async ($, on) => {
  const w = world(on)
  w.ids.now = PLANNER
  await enroll($, PLANNER, 'central-planner')

  const planner = await told($)
  expect(planner).toContain('holds the planner role')
  expect(planner).toContain(`/restarts/${PLANNER}.md`)
  expect(planner).toContain('after the app has said yes to its clear')
  expect(planner).toContain("holding the app's own id of this chat")
  expect(planner).toContain('and nothing else')
})

test('a manager is not told of the note', async ($, on) => {
  const w = world(on)
  w.ids.now = 'manager-1'
  await enroll($, 'manager-1', 'tools-central-builder-manager')

  const manager = await told($)
  expect(manager).toContain('holds the manager role')
  expect(manager).not.toContain('/restarts/')
})
