import { expect, mock, test } from 'claude-code/testing'
import type { Engine, On } from 'claude-code/testing'
import { WHY, chatRoleOf, instruction, isCrossed, kindOf, recordOf, startLineOf } from './sessions'
import type { SessionRecord } from './sessions'

const QUEUE_PATH = '.claude/memory/NEEDS-OWNER.md'
const QUEUE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) yes; (b) no
- Session: planner-2
`
const START = Date.UTC(2026, 10, 14, 9, 0, 0)
const MINUTE = 60000

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

type File = { text: string; mtime: number }

/** The engine beneath the mod: a file system with file times, a clock, a chat. */
function world(on: On) {
  const files = new Map<string, File>([[QUEUE_PATH, { text: QUEUE, mtime: START }]])
  const sent: string[] = []
  const toasts: string[] = []
  const copied: string[] = []
  const ids = { now: 'planner-1' }
  const faults = { records: false }
  mock.store(on)
  const time = mock.clock(on, { now: START })
  // The queue is asked for by its absolute path; every other file by its own.
  const slash = (path: string) => {
    const one = path.replaceAll('\\', '/')

    return one.endsWith(`/${QUEUE_PATH}`) ? QUEUE_PATH : one
  }
  const opened: string[] = []
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    if (slash(e.path).includes('/sessions/')) opened.push(slash(e.path).split('/').pop() ?? '')
    const one = files.get(slash(e.path))
    if (one === undefined) throw new Error('missing')

    return { value: one.text }
  })
  on('fs.write', ($$, e) => {
    if (faults.records && slash(e.path).includes('/sessions/'))
      throw new Error('the disk is full')
    files.set(slash(e.path), { text: e.text, mtime: time.now() })

    return { value: undefined }
  })
  on('fs.exists', ($$, e) => ({ value: files.has(slash(e.path)) }))
  on('fs.stat', ($$, e) => {
    const one = files.get(slash(e.path))
    if (one === undefined) throw new Error('ENOENT')

    return {
      value: { kind: 'file' as const, size: one.text.length, mtimeMs: one.mtime, isLink: false },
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
  on('turn.start', ($$, e) => ({ turnId: e.turnId }))
  on('turn.complete', () => ({ text: '' }))
  on('session.measure', ($$, e) => ({ changed: e.changed }))
  on('classic.SessionStart', () => ({}))
  on('classic.UserPromptSubmit', () => ({}))
  on('prompt.submit', ($$, e) => {
    if (e.text !== FIRST) sent.push(e.text)

    return { text: e.text }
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

  const find = (suffix: string) => [...files.keys()].find(path => path.endsWith(suffix))
  const record = (id: string) => {
    const path = find(`/sessions/${id}.json`)

    return path === undefined ? undefined : JSON.parse(files.get(path)?.text ?? '')
  }
  /** The mod's data folder, read off this session's own record. */
  const root = (id = 'planner-1') => {
    const path = find(`/sessions/${id}.json`) ?? ''

    return path.slice(0, -`/sessions/${id}.json`.length)
  }
  /** Another session's own record, as that session's mod would write it. */
  const other = (id: string, fields: Record<string, unknown>) =>
    files.set(`${root()}/sessions/${id}.json`, {
      text: JSON.stringify({
        id,
        role: 'central-builder-manager',
        name: id,
        state: 'idle',
        turnStart: 0,
        turnEnd: 0,
        tokens: 0,
        beat: time.now(),
        ran: 0,
        sent: {},
        ...fields,
      }),
      mtime: time.now(),
    })
  const lineOf = (id: string) => `${root()}/start-lines/${id}.md`

  return { files, sent, toasts, copied, time, ids, faults, find, record, root, other, lineOf, opened }
}

/** The owner's first prompt, no start line: an agent role claims at it. */
const FIRST = 'What is open today?'

const enroll = async (
  $: Engine,
  id = 'planner-1',
  agentType: string | null = 'central-planner',
  source: 'startup' | 'clear' = 'startup',
) => {
  await $.classic.SessionStart({
    source,
    session_id: id,
    ...(agentType === null ? {} : { agent_type: agentType }),
  })
  await $.prompt.submit({ text: FIRST, wait: false, origin: { kind: 'composer' } } as never)
}

const start = ($: Engine, turnId: string) => $.turn.start({ text: '', turnId })
const end = ($: Engine, turnId: string) =>
  $.turn.complete({ answer: '', durationMs: 1, isAborted: false, turnId, reason: 'answer' })
const measure = ($: Engine, tokens: number) =>
  $.session.measure({
    context: { tokens, window: 1000000 },
    rateLimits: [],
    changed: ['context'],
  })
/** A read from the pane's Refresh, where a prep may be submitted. */
const read = async ($: Engine) => {
  // `/owner` loads the queue, so the pane draws its Refresh button.
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'refresh' })
  await ui.unmount()
}

test('the instruction names the rule, the path and the reason, and no kind of boundary', () => {
  const text = instruction(WHY.idle(), '/data/start-lines/planner-1.md')

  expect(text).toBe(
    "owner-queue: prepare now (idle 45 minutes). Follow the session-rules skill, \"A role session's clear boundary\", in order. In its last step, write the start line, whole, to /data/start-lines/planner-1.md, with your file tool: replace the file, never append.",
  )
  for (const why of [WHY.idle(), WHY.request()]) {
    const one = instruction(why, '/data/start-lines/planner-1.md').toLowerCase()
    expect(one).not.toContain('reset prompt')
    expect(one).not.toContain('for a clear')
    expect(one).not.toContain('/clear')
    expect(one).not.toContain('compact')
    // The one "clear" is the quoted heading, character for character.
    expect(one.split('clear')).toHaveLength(2)
  }
})

test('rule 2: a text gives a kind only when it holds exactly one of the three words', () => {
  expect(kindOf('central-planner')).toBe('planner')
  expect(kindOf('tools-central-builder-manager')).toBe('manager')
  expect(kindOf('personal-assistant')).toBe('assistant')
  // No kind word.
  expect(kindOf('supabase-consultant')).toBe(undefined)
  expect(kindOf('stage-builder')).toBe(undefined)
  // Two kinds.
  expect(kindOf('planner-manager')).toBe(undefined)
  expect(kindOf('the planner asks the assistant')).toBe(undefined)
  // One kind, twice, is still one kind; a word that only holds a kind is not it.
  expect(kindOf('the planner, the planner')).toBe('planner')
  expect(kindOf('managers')).toBe(undefined)
})

const LINES = {
  toolsManager:
    '> Act as the builder manager of `benjamininja/skills-plugins-hooks-agents`. Call the owner Ben and yourself Claude.\n> Load the session-rules skill and follow the role\'s read list. State branch:\n> `state/tools-central-builder-manager`. Act on the state file\'s Next list.',
  toolsPlanner:
    'Act as the central-planner of `benjamininja/skills-plugins-hooks-agents`. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role\'s read list. State branch: `state/tools-central-planner`. Act on the state file\'s Next list.',
  assistant:
    'Act as the personal-assistant. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role\'s read list. State branch: `assistant/state` in root. Act on the state file\'s Next list.',
  consultant:
    'Act as the supabase-consultant. Call the owner Ben and yourself Claude. Load the session-rules skill. No state branch: the role keeps no state file.',
  dugoutPlanner:
    'Act as the planner of `benjamininja/Dugout-Standard-App`. Call the owner Ben and yourself Claude. Load the session-rules skill. State branch: `state/planner`. Act on the Next list.',
  dugoutManager:
    'Act as the builder manager of `benjamininja/Dugout-Standard-App`. Load the session-rules skill. State branch: `state/manager`. Act on the Next list.',
  dugoutDocs:
    'Act as the docs manager of `benjamininja/Dugout-Standard-App`. Load the session-rules skill. State branch: `state/docs-manager`. Act on the Next list.',
  // The dynasty lines as committed on its main, by the planner's ruling on #351.
  dynastyManager:
    "Act as the dff-builder-manager of benjamininja/Python-PowerBI-DynastyFantasyFootball. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: state/dff-builder-manager. Act on the state file's Next list.",
  dynastyEtlManager:
    "Act as the dff-etl-manager of benjamininja/Python-PowerBI-DynastyFantasyFootball, lane etl, role file .claude/agents/dff-builder-manager.md. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: state/dff-etl-manager. Act on the state file's Next list.",
  dynastyPlanner:
    "Act as the dff-planner of benjamininja/Python-PowerBI-DynastyFantasyFootball. Call the owner Ben and yourself Claude. Load the session-rules skill and follow the role's read list. State branch: state/dff-planner. Act on the state file's Next list.",
}

test('the committed start lines, the dynasty ones as on its main, give their kind and branch; the consultant gives no kind', () => {
  expect(startLineOf(LINES.toolsManager)).toEqual({ kind: 'manager', branch: 'state/tools-central-builder-manager' })
  expect(startLineOf(LINES.toolsPlanner)).toEqual({ kind: 'planner', branch: 'state/tools-central-planner' })
  expect(startLineOf(LINES.assistant)).toEqual({ kind: 'assistant', branch: 'assistant/state' })
  expect(startLineOf(LINES.consultant)?.kind).toBe(undefined)
  expect(startLineOf(LINES.dugoutPlanner)).toEqual({ kind: 'planner', branch: 'state/planner' })
  expect(startLineOf(LINES.dugoutManager)).toEqual({ kind: 'manager', branch: 'state/manager' })
  expect(startLineOf(LINES.dugoutDocs)).toEqual({ kind: 'manager', branch: 'state/docs-manager' })
  expect(startLineOf(LINES.dynastyManager)).toEqual({ kind: 'manager', branch: 'state/dff-builder-manager' })
  expect(startLineOf(LINES.dynastyEtlManager)).toEqual({ kind: 'manager', branch: 'state/dff-etl-manager' })
  expect(startLineOf(LINES.dynastyPlanner)).toEqual({ kind: 'planner', branch: 'state/dff-planner' })
})

test('a branch is read with code marks and without', () => {
  expect(startLineOf('Act as the planner of x. State branch: `state/planner`.')?.branch).toBe('state/planner')
  expect(startLineOf('Act as the planner of x. State branch: state/planner.')?.branch).toBe('state/planner')
})

test('a start line sent by another session in its frame is one; a message that quotes one is not', () => {
  const framed = `Another Claude session sent a message:\n<cross-session-message from="x">\n${LINES.toolsPlanner}\n</cross-session-message>`
  expect(startLineOf(framed)).toEqual({ kind: 'planner', branch: 'state/tools-central-planner' })
  const quoting = `Here is the start line I would use:\n\n${LINES.toolsPlanner}`
  expect(startLineOf(quoting)).toBe(undefined)
  expect(startLineOf(`Another Claude session sent a message:\n<cross-session-message from="x">\nPlease check this one: ${LINES.toolsPlanner}\n</cross-session-message>`)).toBe(undefined)
})

test('#443: heading and tag are each optional; a tag only mentioned further on frames nothing', () => {
  const want = { kind: 'planner', branch: 'state/tools-central-planner' }
  const tag = (text: string) => `<cross-session-message from="x">\n${text}\n</cross-session-message>`
  // The tag alone: the form the engine hands the mod before it adds the heading.
  expect(startLineOf(tag(LINES.toolsPlanner))).toEqual(want)
  // The two forms that matched before, and the bare text, still do.
  expect(startLineOf(LINES.toolsPlanner)).toEqual(want)
  expect(startLineOf(`Another Claude session sent a message:\n${tag(LINES.toolsPlanner)}`)).toEqual(want)
  expect(startLineOf(`Another Claude session sent a message:\n${LINES.toolsPlanner}`)).toEqual(want)
  // A text that only mentions the tag, or the heading, further on is no start line.
  expect(startLineOf(`Please use this one: ${tag(LINES.toolsPlanner)}`)).toBe(undefined)
  expect(startLineOf(`Here is the plan.\n${tag(LINES.toolsPlanner)}`)).toBe(undefined)
  expect(startLineOf(`Here is the plan.\nAnother Claude session sent a message:\n${tag(LINES.toolsPlanner)}`)).toBe(undefined)
})

test("#443: a start line behind the app's own leading blocks is one; behind other words, or inside a block, it is not", () => {
  const want = { kind: 'planner', branch: 'state/tools-central-planner' }
  const tag = (text: string) => `<cross-session-message from="x">\n${text}\n</cross-session-message>`
  const reminder = '<system-reminder>\nAs you answer the user\'s questions, you can use the following context.\n</system-reminder>'
  const view = '<artifact-view-context>\nThe user is viewing an artifact.\n</artifact-view-context>'
  // One block, two blocks of each kind, with only white space between.
  expect(startLineOf(`${reminder}\n${LINES.toolsPlanner}`)).toEqual(want)
  expect(startLineOf(`${view}\n\n${LINES.toolsPlanner}`)).toEqual(want)
  expect(startLineOf(`${reminder}\n\n  ${view}\r\n${reminder}\n${LINES.toolsPlanner}`)).toEqual(want)
  expect(startLineOf(`  \n${reminder}${LINES.toolsPlanner}`)).toEqual(want)
  // With the peer frame as it is: the tag alone, and the heading with the tag.
  expect(startLineOf(`${reminder}\n${tag(LINES.toolsPlanner)}`)).toEqual(want)
  expect(startLineOf(`${view}\nAnother Claude session sent a message:\n${tag(LINES.toolsPlanner)}`)).toEqual(want)
  // A quoted start line, as a role file keeps it.
  expect(startLineOf(`${reminder}\n${LINES.toolsManager}`)).toEqual({ kind: 'manager', branch: 'state/tools-central-builder-manager' })
  // Other words in front, even between two blocks: nothing is claimed.
  expect(startLineOf(`Please use this.\n${reminder}\n${LINES.toolsPlanner}`)).toBe(undefined)
  expect(startLineOf(`${reminder}\nPlease use this.\n${LINES.toolsPlanner}`)).toBe(undefined)
  expect(startLineOf(`${reminder}\nHere it is: ${tag(LINES.toolsPlanner)}`)).toBe(undefined)
  // A start line inside a block is part of the block; so is one behind an unclosed block.
  expect(startLineOf(`<system-reminder>\n${LINES.toolsPlanner}\n</system-reminder>`)).toBe(undefined)
  expect(startLineOf(`${reminder}\n<system-reminder>\n${LINES.toolsPlanner}`)).toBe(undefined)
  // A block of another name is other words.
  expect(startLineOf(`<other-block>\nx\n</other-block>\n${LINES.toolsPlanner}`)).toBe(undefined)
})

test('#455: the Prepare request asks for the prep for a clear, in words of its own', () => {
  const text = instruction(WHY.prepare(), '/data/start-lines/planner-1.md')

  expect(text).toContain('owner-queue: prepare now (')
  expect(text).toContain('for a clear')
  expect(text).not.toContain('End of Day')
  expect(text.toLowerCase()).not.toContain('compact')
  expect(text).toContain('/data/start-lines/planner-1.md')
})

test('a tracked role registers, and its id prints its start line path', async ($, on) => {
  const w = world(on)

  await enroll($)
  const one = w.record('planner-1')
  expect(one?.role).toBe('central-planner')
  expect(one?.state).toBe('idle')
  const named = await $.command.run({ command: 'owner', args: 'id' })
  expect(JSON.stringify(named)).toContain('Start line: ')
  expect(JSON.stringify(named)).toContain('/start-lines/planner-1.md')

  expect(one?.kind).toBe('planner')
})

test('an agent role with a kind word claims at its first prompt; one without, and a role a plugin names with no kind, claim nothing', async ($, on) => {
  const w = world(on)
  w.ids.now = 'manager-1'
  await enroll($, 'manager-1', 'tools:tools-central-builder-manager')
  expect(w.record('manager-1')?.kind).toBe('manager')
  expect(w.record('manager-1')?.role).toBe('tools-central-builder-manager')
  w.ids.now = 'consult-1'
  await enroll($, 'consult-1', 'tools:supabase-consultant')
  expect(w.record('consult-1')).toBe(undefined)
})

test('a role that is not tracked, no role, or a subagent writes no record', async ($, on) => {
  const w = world(on)

  await enroll($, 'builder-1', 'stage-builder')
  await enroll($, 'plain-1', null)
  await $.classic.SessionStart({
    source: 'startup',
    session_id: 'sub-1',
    agent_type: 'central-planner',
    agent_id: 'a1',
  })
  await start($, 't1')
  await end($, 't1')
  await measure($, 300000)

  expect(
    [...w.files].filter(([path]) => path.includes('/sessions/')).map(([, one]) => one.text),
  ).toEqual([])
  expect(w.sent).toHaveLength(0)
  const named = await $.command.run({ command: 'owner', args: 'id' })
  expect(JSON.stringify(named)).not.toContain('start-lines')
})

test('no context trigger: a session far past any limit is sent nothing (#395)', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  await measure($, 900000)
  await end($, 't1')
  await read($)
  expect(w.sent).toHaveLength(0)
})

test('a prep turn with no start line does not bring the idle trigger back (F1)', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  await end($, 't1')
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)

  // The prep turn writes nothing; 45 minutes later, nothing is sent again.
  // A second passes first, so the prep turn starts after the send: without
  // the fix, that start alone would re-arm the trigger.
  await w.time.advance(1000)
  await start($, 't2')
  await w.time.advance(1000)
  await end($, 't2')
  await w.time.advance(46 * MINUTE)
  await read($)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)

  // A turn of work brings it back, once, 45 minutes after that turn.
  await start($, 't3')
  await w.time.advance(1000)
  await end($, 't3')
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(2)
})

test('a resumed session takes no old request and no old idle time (F5)', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  await end($, 't1')
  // The session stops; End of Day writes a request it never takes.
  w.files.set(`${w.root()}/requests/planner-1.json`, {
    text: JSON.stringify({ at: w.time.now() }),
    mtime: w.time.now(),
  })
  await $.session.end({
    reason: 'prompt_input_exit',
    sessionId: 'planner-1',
    resume: { id: 'planner-1' },
  })
  await w.time.advance(3 * 60 * MINUTE)

  await $.classic.SessionStart({
    source: 'resume',
    session_id: 'planner-1',
    agent_type: 'central-planner',
  })
  await read($)
  expect(w.sent).toHaveLength(0)
  expect(w.record('planner-1')?.state).toBe('idle')
})

test('a record that cannot be written is said once (F7)', async ($, on) => {
  const w = world(on)
  w.faults.records = true
  await enroll($)
  await start($, 't1')
  await end($, 't1')

  const said = w.toasts.filter(one => one.includes('record could not be written'))
  expect(said).toHaveLength(1)
})

test('the idle trigger fires after 45 minutes, once, and a fresh start line stops it', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  await end($, 't1')

  await w.time.advance(44 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
  await w.time.advance(2 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('idle 45 minutes')
  await w.time.advance(50 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)

  // The prep turn writes the start line: idle again, nothing is sent a second time.
  await start($, 't2')
  await w.time.advance(1000)
  w.files.set(w.lineOf('planner-1'), { text: 'the start line', mtime: w.time.now() })
  await end($, 't2')
  await w.time.advance(50 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)
})

test('a prep request for a busy session runs only after its turn ends', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  w.files.set(`${w.root()}/requests/planner-1.json`, {
    text: JSON.stringify({ at: w.time.now() }),
    mtime: w.time.now(),
  })

  await read($)
  expect(w.sent).toHaveLength(0)
  await end($, 't1')
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('End of Day, asked by the owner')
  await read($)
  expect(w.sent).toHaveLength(1)
})

test('End of Day skips a fresh start line, asks a busy one, and flags a closed one', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('manager-1', { state: 'busy', turnStart: w.time.now() })
  w.other('consult-1', { role: 'supabase-consultant', turnStart: w.time.now() - MINUTE })
  w.files.set(w.lineOf('consult-1'), { text: 'consult start line', mtime: w.time.now() })
  w.other('dispatch-1', { role: 'tools-central-builder-manager', state: 'closed' })
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await w.time.advance(1000)
  await ui.press({ key: 'end-of-day' })

  expect(w.toasts).toContain('End of Day: asked 2; 1 had a fresh start line; 1 not running')
  expect(w.find('/requests/planner-1.json')).toBeDefined()
  expect(w.find('/requests/manager-1.json')).toBeDefined()
  expect(w.find('/requests/consult-1.json')).toBe(undefined)
  expect(w.find('/requests/dispatch-1.json')).toBe(undefined)
  // This session is idle: it takes its own request at once.
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('End of Day')
  // The cards are on the Start lines page (#455).
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /no start line, closed/ })).toBeDefined()
  expect(await ui.find({ text: /consult-1 \(supabase-consultant\): running, idle/ })).toBeDefined()
  await ui.unmount()
})

test('a stale heartbeat with no closed shows as stopped; closed shows as closed', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('manager-1', { beat: w.time.now() - 91000 })
  w.other('consult-1', { role: 'supabase-consultant', beat: w.time.now() - 60000 })
  w.other('tools-1', { role: 'tools-central-builder-manager', state: 'closed' })
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'page:lines' })

  expect(await ui.find({ text: /manager-1 \(central-builder-manager\): stopped/ })).toBeDefined()
  expect(await ui.find({ text: /tools-1 \(tools-central-builder-manager\): closed/ })).toBeDefined()
  expect(await ui.find({ text: /consult-1 \(supabase-consultant\): running, idle/ })).toBeDefined()
  await ui.unmount()

  // This session's own end: closed, not stopped.
  await $.session.end({
    reason: 'prompt_input_exit',
    sessionId: 'planner-1',
    resume: { id: 'planner-1' },
  })
  expect(w.record('planner-1')?.state).toBe('closed')
})

test('a start line is read whole, and Copy start line copies the newest text', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.files.set(w.lineOf('planner-1'), { text: 'first start line', mtime: w.time.now() })
  await w.time.advance(1000)
  w.files.set(w.lineOf('planner-1'), {
    text: 'Act as the central-planner. State branch: state/central-planner.',
    mtime: w.time.now(),
  })
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'page:lines' })

  expect(await ui.find({ text: /Start lines \(1\)/ })).toBeDefined()
  expect(await ui.find({ text: /Start line .*: fresh/ })).toBeDefined()
  expect(await ui.find({ type: 'Button', label: 'Copy start line' })).toBeDefined()
  await ui.press({ key: 'start-line:planner-1' })
  expect(w.copied).toEqual(['Act as the central-planner. State branch: state/central-planner.'])

  // A turn after it makes it stale.
  await w.time.advance(1000)
  await start($, 't1')
  await ui.press({ key: 'refresh' })
  expect(await ui.find({ text: /Start line .*: stale/ })).toBeDefined()
  await ui.unmount()
})

test('a claim moves the start line to the new id and marks it used; the earlier record is ended', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.files.set(w.lineOf('planner-1'), { text: 'the start line', mtime: w.time.now() })
  await read($)

  await $.session.end({ reason: 'clear', sessionId: 'planner-1', resume: { id: 'planner-1' } })
  expect(w.record('planner-1')?.state).toBe('cleared')
  await w.time.advance(1000)
  w.ids.now = 'planner-2'
  await enroll($, 'planner-2', 'central-planner', 'clear')
  await read($)

  expect(w.files.get(w.lineOf('planner-2'))?.text).toBe('the start line')
  expect(w.files.get(w.lineOf('planner-1'))?.text).toBe('')
  expect(w.record('planner-1')?.state).toBe('ended')
  expect(w.record('planner-2')?.kind).toBe('planner')
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Start line .*: used/ })).toBeDefined()
  expect(await ui.find({ key: 'start-line:planner-2' })).toBeDefined()
  expect(await ui.find({ key: 'start-line:planner-1' })).toBe(undefined)
  expect(await ui.findAll({ type: 'Text', text: /\(central-planner\)/ })).toHaveLength(1)
  await ui.unmount()
})

test('a clear with no note of the planner sends nothing into the chat, even after a prep; the owner types the start line', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await w.time.advance(1000)
  // The prep's last step writes the start line: fresh.
  w.files.set(w.lineOf('planner-1'), { text: 'Act as the central-planner. State branch: state/central-planner.', mtime: w.time.now() })
  await end($, 't1')

  await $.session.end({ reason: 'clear', sessionId: 'planner-1', resume: { id: 'planner-1' } })
  expect(w.sent).toHaveLength(0)
  // The next id still claims again by itself, in the same process.
  w.ids.now = 'planner-2'
  await start($, 't2')
  expect(w.record('planner-2')?.kind).toBe('planner')
  expect(w.sent).toHaveLength(0)
})

test('Submit to a closed tracked session says the item is held, and the pane lists it', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('planner-2', { role: 'central-planner', name: 'Tools planner', state: 'closed' })
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.press({ key: 'expand-all' })
  await ui.press({ key: 'pick:decision:Who merges:b' })
  await ui.press({ key: 'submit' })

  expect(w.toasts).toContain(
    'Held for Tools planner: it is closed; the item waits until it runs again',
  )
  expect(await ui.find({ text: /Held for sessions not running \(1\)/ })).toBeDefined()
  expect(await ui.find({ text: /Answer: .*Who merges/ })).toBeDefined()
  await ui.unmount()
})

// #512 item 2: the list of held items counts a comment that a new title would hide.
test('the held list of a session not running counts the comment on an entry given a new title, with the same words on a done entry', async ($, on) => {
  const w = world(on)
  const entry = (title: string) => `### [ ] ${title}\n- Session: planner-2\n`
  const queue = (second: string) => `# NEEDS-OWNER\n\n## Actions\n\n${entry('Fire the first')}\n${entry(second)}`
  w.files.set(QUEUE_PATH, { text: queue('Fire the second'), mtime: w.time.now() })
  await enroll($)
  w.other('planner-2', { role: 'central-planner', name: 'Tools planner', state: 'closed' })
  await read($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  for (const id of ['action:Fire the first', 'action:Fire the second']) {
    await ui.press({ key: `post:${id}` })
    await ui.input({ key: `text:${id}`, text: 'same words', kind: 'change' })
    await ui.press({ key: `send:${id}` })
  }
  await ui.press({ key: 'done:action:Fire the first' })
  await ui.press({ key: 'submit' })

  w.files.set(QUEUE_PATH, {
    text: (w.files.get(QUEUE_PATH)?.text ?? '').replace('Fire the second', 'Fire the 2nd'),
    mtime: w.time.now(),
  })
  await ui.press({ key: 'refresh' })
  expect(await ui.find({ text: /1 Note: .*Fire the 2nd/ })).toBeDefined()
  await ui.unmount()
})

// ---- #455: the card names, the Start lines page, the due mark and Prepare ----

const TOOLS = 'C:/work/tools/.claude/memory/NEEDS-OWNER.md'
const TWO = { options: { queues: [TOOLS] } }
const two = (n: number) => String(n).padStart(2, '0')
/** A time as the pane draws it, to the minute, in this machine's zone. */
const minute = (ms: number) => {
  const at = new Date(ms)

  return `${at.getFullYear()}-${two(at.getMonth() + 1)}-${two(at.getDate())} ${two(at.getHours())}:${two(at.getMinutes())}`
}
const mount = ($: Engine) => $.ui.mount({ ...PANE, surface: 'terminal' })
/** A prompt as the settings event hears it, with the title the app gave, if it gave one. */
const prompt = ($: Engine, title?: string) =>
  $.classic.UserPromptSubmit({
    prompt: 'go on',
    ...(title === undefined ? {} : { session_title: title }),
  } as never)
/** The request file the pane wrote for a session, parsed. */
const request = (w: ReturnType<typeof world>, id: string) => {
  const one = w.files.get(`${w.root()}/requests/${id}.json`)

  return one === undefined ? undefined : JSON.parse(one.text)
}

test('#455: the pane opens on the queue; the cards are on the Start lines page, and the queue is not', async ($, on) => {
  const w = world(on)
  await enroll($)
  await read($)
  const ui = await mount($)

  expect(await ui.find({ key: 'row:decision:Who merges' })).toBeDefined()
  expect(await ui.find({ text: /\(central-planner\): running/ })).toBe(undefined)
  expect(await ui.find({ key: 'page:queue' })).toBeDefined()
  expect(await ui.find({ key: 'page:lines' })).toBeDefined()
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /\(central-planner\): running, idle/ })).toBeDefined()
  expect(await ui.find({ key: 'row:decision:Who merges' })).toBe(undefined)
  // The top row stays on both pages.
  expect(await ui.find({ key: 'refresh' })).toBeDefined()
  expect(await ui.find({ key: 'end-of-day' })).toBeDefined()
  await ui.press({ key: 'page:queue' })
  expect(await ui.find({ key: 'row:decision:Who merges' })).toBeDefined()
  expect(await ui.find({ text: /\(central-planner\): running/ })).toBe(undefined)
  await ui.unmount()
  expect(w.sent).toHaveLength(0)
})

test('#455: a start with no title, then a prompt that carries one, gives the full name on the card', async ($, on) => {
  const w = world(on)
  await enroll($)
  expect(w.record('planner-1')?.name).toBe('planner')

  await prompt($, 'Tools planner')
  expect(w.record('planner-1')?.name).toBe('Tools planner')
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Tools planner \(central-planner\): running/ })).toBeDefined()
  await ui.unmount()
})

test('#455: a changed title at a later prompt changes the card; a prompt with no title keeps it; a session with no role gets no record', async ($, on) => {
  const w = world(on)
  await enroll($)
  await prompt($, 'Tools planner')
  await prompt($, 'Tools planner, lane two')
  expect(w.record('planner-1')?.name).toBe('Tools planner, lane two')
  await prompt($)
  expect(w.record('planner-1')?.name).toBe('Tools planner, lane two')
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Tools planner, lane two \(central-planner\)/ })).toBeDefined()
  expect(await ui.find({ text: /^Tools planner \(central-planner\)/ })).toBe(undefined)
  await ui.unmount()

  // A session that holds no role: a title at its prompt makes no record.
  w.ids.now = 'plain-1'
  await enroll($, 'plain-1', null)
  await prompt($, 'Some chat')
  expect(w.record('plain-1')).toBe(undefined)
})

test('#455: with no title the card shows the project and the state branch, never the bare kind', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('manager-1', {
    kind: 'manager',
    role: 'tools-central-builder-manager',
    name: 'manager',
    project: TOOLS,
    branch: 'state/tools-central-builder-manager',
  })
  w.other('planner-9', { kind: 'planner', role: 'central-planner', name: 'planner', project: TOOLS })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  expect(
    await ui.find({
      text: 'tools, state/tools-central-builder-manager (tools-central-builder-manager): running, idle',
    }),
  ).toBeDefined()
  // No state branch: the project and the role's own name.
  expect(await ui.find({ text: 'tools, central-planner (central-planner): running, idle' })).toBeDefined()
  expect(await ui.findAll({ type: 'Text', text: /^(manager|planner) \(/ })).toHaveLength(0)
  await ui.unmount()
})

test('#455: a card says the context in tokens and each time under its own label', async ($, on) => {
  const w = world(on)
  await enroll($)
  await w.time.advance(30 * MINUTE)
  const now = w.time.now()
  w.other('manager-1', {
    name: 'Tools manager',
    kind: 'manager',
    project: QUEUE_PATH,
    branch: 'state/tools-central-builder-manager',
    tokens: 123456,
    turnStart: now - 22 * MINUTE,
    turnEnd: now - 20 * MINUTE,
    beat: now - 20000,
  })
  // The start line was written before the last turn began: stale, at its own time.
  w.files.set(w.lineOf('manager-1'), { text: 'Act as the manager. State branch: state/m.', mtime: now - 25 * MINUTE })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  expect(await ui.find({ text: 'Context: 123,456 tokens' })).toBeDefined()
  expect(await ui.find({ text: `Last turn ended: ${minute(now - 20 * MINUTE)}` })).toBeDefined()
  expect(await ui.find({ text: `Last check-in: ${minute(now - 20000)}` })).toBeDefined()
  expect(await ui.find({ text: `Start line file written ${minute(now - 25 * MINUTE)}: stale` })).toBeDefined()
  expect(await ui.find({ key: 'start-line:manager-1' })).toBeDefined()
  await ui.unmount()
})

test('#455: a value the record does not have is said to be unknown, never drawn as zero', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('new-1', { name: 'Fresh start', project: QUEUE_PATH, tokens: 0, turnEnd: 0 })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  expect(await ui.find({ text: 'Context: unknown' })).toBeDefined()
  expect(await ui.find({ text: 'Last turn ended: unknown' })).toBeDefined()
  expect(await ui.find({ text: /Context: 0/ })).toBe(undefined)
  expect(await ui.find({ text: /Last turn ended: 1970/ })).toBe(undefined)
  expect(await ui.find({ text: /Last check-in: unknown/ })).toBe(undefined)
  await ui.unmount()
})

test('#455: the cards are grouped by project, each group under its own heading', TWO, async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('tools-1', { name: 'Tools manager', kind: 'manager', project: TOOLS })
  w.other('legacy-1', { name: 'Legacy session' })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  const texts = (await ui.findAll({ type: 'Text' })).map(one => one.text)
  const at = (check: (text: string) => boolean) => texts.findIndex(check)
  const own = at(text => text === 'this project')
  const tools = at(text => text === 'tools')
  const none = at(text => text === 'Project not recorded')
  const ownCard = at(text => text.includes('(central-planner): running'))
  const toolsCard = at(text => text.startsWith('Tools manager ('))
  const legacyCard = at(text => text.startsWith('Legacy session ('))
  expect(own).toBeGreaterThanOrEqual(0)
  expect(own).toBeLessThan(ownCard)
  expect(ownCard).toBeLessThan(tools)
  expect(tools).toBeLessThan(toolsCard)
  expect(toolsCard).toBeLessThan(none)
  expect(none).toBeLessThan(legacyCard)
  await ui.unmount()
})

test(
  '#185: a card group is headed with the set name of its queue',
  { options: { queues: [`tl = ${TOOLS}`] } },
  async ($, on) => {
    const w = world(on)
    await enroll($)
    w.other('tools-1', { name: 'Tools manager', kind: 'manager', project: TOOLS })
    await read($)
    const ui = await mount($)
    await ui.press({ key: 'page:lines' })

    const texts = (await ui.findAll({ type: 'Text' })).map(one => one.text)
    expect(texts).toContain('tl')
    expect(texts).not.toContain('tools')
    await ui.unmount()
  },
)

test('#229: the project filter narrows the Start lines page, starts on All, and keeps its choice', TWO, async ($, on) => {
  const w = world(on)
  w.files.set(TOOLS, { text: QUEUE, mtime: START })
  await enroll($)
  w.other('tools-1', { name: 'Tools manager', kind: 'manager', project: TOOLS })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  const pick = await ui.find({ key: 'project' })
  expect(pick?.props.value).toBe('all')
  expect(await ui.find({ text: /Tools manager \(/ })).toBeDefined()
  expect(await ui.find({ text: /\(central-planner\): running/ })).toBeDefined()

  await ui.select({ key: 'project', value: TOOLS })
  expect(await ui.find({ text: /Tools manager \(/ })).toBeDefined()
  expect(await ui.find({ text: /\(central-planner\): running/ })).toBe(undefined)

  // Kept for the session: a new drawing of the pane starts where it was left.
  await ui.unmount()
  const again = await mount($)
  await again.press({ key: 'page:lines' })
  expect((await again.find({ key: 'project' }))?.props.value).toBe(TOOLS)
  await again.select({ key: 'project', value: QUEUE_PATH })
  expect(await again.find({ text: /Tools manager \(/ })).toBe(undefined)
  expect(await again.find({ text: /\(central-planner\): running/ })).toBeDefined()
  await again.select({ key: 'project', value: 'all' })
  expect(await again.find({ text: /Tools manager \(/ })).toBeDefined()
  expect(await again.find({ text: /\(central-planner\): running/ })).toBeDefined()
  await again.unmount()
})

test('#455: a running card is marked when it is due to prepare: 300,000 tokens or idle 45 minutes, with no fresh start line; the mark sends nothing', async ($, on) => {
  const w = world(on)
  await enroll($)
  const now = w.time.now()
  const idle = (id: string, fields: Record<string, unknown>) =>
    w.other(id, { name: id, project: QUEUE_PATH, state: 'idle', beat: now, turnEnd: now - MINUTE, ...fields })
  idle('big-1', { tokens: 300000 })
  idle('edge-1', { tokens: 299999 })
  idle('idle-1', { tokens: 1000, turnEnd: now - 46 * MINUTE })
  idle('short-1', { tokens: 1000, turnEnd: now - 44 * MINUTE })
  idle('busy-1', { tokens: 1000, state: 'busy', turnStart: now - 60 * MINUTE, turnEnd: now - 90 * MINUTE })
  idle('fresh-1', { tokens: 400000 })
  w.files.set(w.lineOf('fresh-1'), { text: 'fresh start line', mtime: now })
  idle('down-1', { tokens: 400000, state: 'closed' })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  expect(await ui.findAll({ type: 'Text', text: /Due to prepare: context/ })).toHaveLength(1)
  expect(await ui.findAll({ type: 'Text', text: /Due to prepare: idle/ })).toHaveLength(1)
  expect(await ui.find({ text: /Due to prepare: context 300,000 tokens or more/ })).toBeDefined()
  expect(await ui.find({ text: /Due to prepare: idle 45 minutes or more/ })).toBeDefined()
  await ui.unmount()
  // The mark sends nothing, and writes no request.
  expect(w.sent).toHaveLength(0)
  expect([...w.files.keys()].filter(path => path.includes('/requests/'))).toEqual([])
})

test('#455: the mark comes with the clock: only the heartbeat of the record changes', async ($, on) => {
  const w = world(on)
  await enroll($)
  const turnEnd = w.time.now() - 44 * MINUTE
  const beat = (at: number) =>
    w.other('idle-1', { name: 'idle-1', project: QUEUE_PATH, state: 'idle', tokens: 1000, turnEnd, beat: at })
  beat(w.time.now())
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Due to prepare/ })).toBe(undefined)

  await w.time.advance(2 * MINUTE)
  beat(w.time.now())
  await ui.press({ key: 'refresh' })
  expect(await ui.find({ text: /Due to prepare: idle 45 minutes or more/ })).toBeDefined()
  await ui.unmount()
})

test('#455: Prepare asks one session, with a reason of its own; a busy session takes it after its turn', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('manager-1', { name: 'Tools manager', project: QUEUE_PATH, state: 'busy', turnStart: w.time.now() })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ key: 'prepare:manager-1' })).toBeDefined()
  // Beside Copy start line when there is one; a card with none has Prepare too.
  expect(await ui.find({ key: 'start-line:manager-1' })).toBe(undefined)

  await w.time.advance(1000)
  await ui.press({ key: 'prepare:manager-1' })
  const asked = request(w, 'manager-1')
  expect(asked?.why).toBe('prepare')
  expect(typeof asked?.at).toBe('number')
  expect(request(w, 'planner-1')).toBe(undefined)
  expect(
    w.toasts.some(
      one =>
        one.includes('Tools manager') &&
        one.includes('prepare for a clear') &&
        one.includes('a busy session takes it after its turn'),
    ),
  ).toBe(true)
  expect(w.sent).toHaveLength(0)
  await ui.unmount()
})

test('#455: Prepare on this idle session is taken at once, and the instruction says the prep is for a clear', async ($, on) => {
  const w = world(on)
  await enroll($)
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  await w.time.advance(1000)
  await ui.press({ key: 'prepare:planner-1' })

  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('prepare now')
  expect(w.sent[0]).toContain('for a clear')
  expect(w.sent[0]).not.toContain('End of Day')
  await ui.unmount()
})

test('#455: Prepare on this busy session waits for the end of its turn, then sends the instruction once', async ($, on) => {
  const w = world(on)
  await enroll($)
  await start($, 't1')
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  await w.time.advance(1000)
  await ui.press({ key: 'prepare:planner-1' })
  expect(w.sent).toHaveLength(0)

  await end($, 't1')
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('for a clear')
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  await ui.unmount()
})

test('#455: Prepare writes nothing for a fresh start line or a session that is not running, and the toast says why', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('consult-1', { name: 'Consult', project: QUEUE_PATH, turnStart: w.time.now() - MINUTE })
  w.files.set(w.lineOf('consult-1'), { text: 'consult start line', mtime: w.time.now() })
  w.other('dispatch-1', { name: 'Dispatch', project: QUEUE_PATH, state: 'closed' })
  w.other('stale-1', { name: 'Stale one', project: QUEUE_PATH, beat: w.time.now() - 91000 })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })

  await ui.press({ key: 'prepare:consult-1' })
  expect(request(w, 'consult-1')).toBe(undefined)
  expect(w.toasts.some(one => one.includes('Consult') && one.includes('fresh start line') && one.includes('nothing was sent'))).toBe(true)

  await ui.press({ key: 'prepare:dispatch-1' })
  await ui.press({ key: 'prepare:stale-1' })
  expect(request(w, 'dispatch-1')).toBe(undefined)
  expect(request(w, 'stale-1')).toBe(undefined)
  expect(w.toasts.some(one => one.includes('Dispatch') && one.includes('not running') && one.includes('nothing was sent'))).toBe(true)
  expect(w.toasts.some(one => one.includes('Stale one') && one.includes('not running') && one.includes('nothing was sent'))).toBe(true)
  expect(w.sent).toHaveLength(0)
  await ui.unmount()
})

test('#455: End of Day still writes only its time, and a request of that shape is still read as End of Day', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('manager-1', { name: 'Tools manager', project: QUEUE_PATH, state: 'busy', turnStart: w.time.now() })
  await read($)
  const ui = await mount($)
  await w.time.advance(1000)
  await ui.press({ key: 'end-of-day' })
  expect(Object.keys(request(w, 'manager-1') ?? {})).toEqual(['at'])
  // This session took its own request at once, with the End of Day words.
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('End of Day, asked by the owner')
  expect(w.sent[0]).not.toContain('for a clear')
  await ui.unmount()
})

// ---- F1 of the review of PR #470: a moved start line is used, and so not fresh ----

const MOVED = 'Act as the central-planner. State branch: state/central-planner.'

/**
 * An earlier session with a start line, then a session with no record that types
 * `/owner role planner` and takes it over. The moved line is used, and its file
 * time is still at or after the new record's `turnStart` of 0: before that
 * session's next turn, `isFresh` and `isUsed` are both true.
 */
const takeOver = async ($: Engine, w: ReturnType<typeof world>) => {
  await enroll($)
  w.files.set(w.lineOf('planner-1'), { text: MOVED, mtime: w.time.now() })
  await read($)
  await w.time.advance(1000)
  w.ids.now = 'hand-2'
  await $.command.run({ command: 'owner', args: 'role planner' })
  expect(w.files.get(w.lineOf('hand-2'))?.text).toBe(MOVED)
  expect(w.record('hand-2')?.movedAt).toBeDefined()
}

test('F1: Prepare after a claim that took over a start line writes the request, and the toast says asked', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Start line .*: used/ })).toBeDefined()

  await w.time.advance(1000)
  await ui.press({ key: 'prepare:hand-2' })
  expect(request(w, 'hand-2')?.why).toBe('prepare')
  expect(w.toasts.some(one => one.includes('Prepare: asked') && one.includes('prepare for a clear'))).toBe(true)
  expect(w.toasts.some(one => one.includes('fresh start line'))).toBe(false)
  await ui.unmount()
})

test('F1: tend takes the request after such a claim and sends the prep, never marks it answered with none', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await w.time.advance(1000)
  // The request as Prepare writes it, so this test stands on tend alone.
  const at = w.time.now()
  w.files.set(`${w.root()}/requests/hand-2.json`, {
    text: JSON.stringify({ at, why: 'prepare' }),
    mtime: at,
  })
  await read($)

  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('prepare now')
  expect(w.sent[0]).toContain('for a clear')
  expect(w.record('hand-2')?.ran).toBe(at)
  await read($)
  expect(w.sent).toHaveLength(1)
})

test('F1: End of Day counts such a session as asked, not as having a fresh start line, and the prep goes', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await read($)
  const ui = await mount($)
  await w.time.advance(1000)
  await ui.press({ key: 'end-of-day' })

  expect(w.toasts.some(one => one.startsWith('End of Day: asked 1; 0 had a fresh start line'))).toBe(true)
  expect(Object.keys(request(w, 'hand-2') ?? {})).toEqual(['at'])
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('End of Day, asked by the owner')
  await ui.unmount()
})

test('F1: the due mark shows for such a session once its own condition holds, and not before', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await measure($, 299999)
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Start line .*: used/ })).toBeDefined()
  expect(await ui.find({ text: /Due to prepare/ })).toBe(undefined)

  await measure($, 300000)
  await ui.press({ key: 'refresh' })
  expect(await ui.find({ text: /Due to prepare: context 300,000 tokens or more/ })).toBeDefined()
  await ui.unmount()
  expect(w.sent).toHaveLength(0)
})

test('F1: a start line the session writes itself after the claim is fresh again: no mark, Prepare sends nothing', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await measure($, 400000)
  await w.time.advance(1000)
  w.files.set(w.lineOf('hand-2'), { text: `${MOVED} Written again.`, mtime: w.time.now() })
  await read($)
  const ui = await mount($)
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /Start line .*: fresh/ })).toBeDefined()
  expect(await ui.find({ text: /Due to prepare/ })).toBe(undefined)

  await ui.press({ key: 'prepare:hand-2' })
  expect(request(w, 'hand-2')).toBe(undefined)
  expect(w.toasts.some(one => one.includes('fresh start line') && one.includes('nothing was sent'))).toBe(true)
  expect(w.sent).toHaveLength(0)
  await ui.unmount()
})

test('F1, guard: the idle trigger sends nothing new in that state; it works as it did', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  // A turn at the very time of the claim keeps the moved line at or after
  // `turnStart`: used and fresh, with a turn end 45 minutes old.
  await start($, 't1')
  await end($, 't1')
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
  await w.time.advance(50 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
  expect([...w.files.keys()].filter(path => path.includes('/requests/'))).toEqual([])
})

// ---- #632: a saved chat sleeps until it has grown by 20,000 tokens ----

/** A turn of work that ends with `tokens` measured, as the app does. */
const turn = async ($: Engine, w: ReturnType<typeof world>, id: string, tokens?: number) => {
  await start($, id)
  await w.time.advance(1000)
  if (tokens !== undefined) await measure($, tokens)
  await end($, id)
}

/** A turn that writes the chat's own start line: a save, at `tokens` when given. */
const saves = async ($: Engine, w: ReturnType<typeof world>, id: string, tokens?: number, id2 = 'planner-1') => {
  await start($, id)
  await w.time.advance(1000)
  if (tokens !== undefined) await measure($, tokens)
  w.files.set(w.lineOf(id2), { text: `the start line of ${id}`, mtime: w.time.now() })
  await end($, id)
}

/** The Start lines page's marks, as text, for the session that is open. */
const marks = async ($: Engine, w: ReturnType<typeof world>) => {
  // The clock moved without a heartbeat: the record is written as running, as the pane reads it.
  w.other('planner-1', { ...w.record('planner-1'), beat: w.time.now() })
  const ui = await mount($)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'page:lines' })
  const idle = (await ui.find({ text: /Due to prepare: idle/ })) !== undefined
  const context = (await ui.find({ text: /Due to prepare: context/ })) !== undefined
  await ui.unmount()

  return { idle, context }
}

test('#632: a saved chat that answered one message gets no idle ask and no mark', async ($, on) => {
  const w = world(on)
  await enroll($)
  await turn($, w, 't1', 100000)
  await saves($, w, 't2', 100000)
  expect(w.record('planner-1')?.savedTokens).toBe(100000)
  await w.time.advance(MINUTE)
  await turn($, w, 't3', 100800)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
  expect(await marks($, w)).toEqual({ idle: false, context: false })
  await w.time.advance(50 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
})

test('#632: a saved chat that grew by 20,000 tokens gets the idle ask and the mark; 19,999 does not', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 100000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 119999)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
  expect(await marks($, w)).toEqual({ idle: false, context: false })

  await turn($, w, 't3', 120000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(await marks($, w)).toEqual({ idle: true, context: false })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('idle 45 minutes')
})

test('#632: a chat that never saved gets the idle ask and the mark as today, with any size', async ($, on) => {
  const w = world(on)
  await enroll($)
  await turn($, w, 't1', 100000)
  await w.time.advance(46 * MINUTE)
  expect(w.record('planner-1')?.savedTokens).toBe(undefined)
  await read($)
  expect(await marks($, w)).toEqual({ idle: true, context: false })
  expect(w.sent).toHaveLength(1)
})

test('#632: a moved start line does not count as a save; the chat\'s own line does', async ($, on) => {
  const w = world(on)
  await takeOver($, w)
  await w.time.advance(1000)
  await turn($, w, 't1', 100000)
  expect(w.record('hand-2')?.savedAt).toBe(undefined)
  expect(w.record('hand-2')?.savedTokens).toBe(undefined)
  // The moved line is not fresh after a turn: the idle ask goes as today.
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)

  await w.time.advance(1000)
  await saves($, w, 't2', 100000, 'hand-2')
  expect(w.record('hand-2')?.savedTokens).toBe(100000)
})

test('#632: a new save sets the number again', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 100000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 150000)
  await w.time.advance(MINUTE)
  await saves($, w, 't3', 150000)
  expect(w.record('planner-1')?.savedTokens).toBe(150000)
  await w.time.advance(MINUTE)
  await turn($, w, 't4', 150500)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
})

test('#632: tokens that were not read at the save leave the chat asked as today',async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1')
  expect(w.record('planner-1')?.savedTokens).toBe(undefined)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 100800)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(1)
})

test('#632: a saved chat that was compacted and did nothing since is not asked', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 200000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 40000)
  expect(w.record('planner-1')?.savedTokens).toBe(40000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(await marks($, w)).toEqual({ idle: false, context: false })
  expect(w.sent).toHaveLength(0)
})

test('#632, F1: a saved chat that was compacted and worked on to 205,000 tokens is asked and marked', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 200000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 40000)
  await w.time.advance(MINUTE)
  await turn($, w, 't3', 205000)
  expect(w.record('planner-1')?.savedTokens).toBe(40000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(await marks($, w)).toEqual({ idle: true, context: false })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('idle 45 minutes')
})

test('#632, M1: a saved chat at 300,000 tokens or more is marked for its size and not asked for being idle', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 310000)
  expect(w.record('planner-1')?.savedTokens).toBe(310000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 311000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(await marks($, w)).toEqual({ idle: false, context: true })
  expect(w.sent).toHaveLength(0)
})

test('#632, M1: a saved chat at 300,000 tokens or more that grew by 20,000 is asked', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 310000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 330000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(await marks($, w)).toEqual({ idle: false, context: true })
  expect(w.sent).toHaveLength(1)
})

test('#632: a size measured after the save\'s turn ended, before the next turn, is the number the save held', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 100000)
  await w.time.advance(1000)
  await measure($, 130000)
  expect(w.record('planner-1')?.savedTokens).toBe(130000)
  await w.time.advance(MINUTE)
  await turn($, w, 't2', 140000)
  // A later turn's measure no longer changes it.
  expect(w.record('planner-1')?.savedTokens).toBe(130000)
  await w.time.advance(46 * MINUTE)
  await read($)
  expect(w.sent).toHaveLength(0)
})

test('#632: a chat that a clear started anew has no save', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 100000)
  expect(w.record('planner-1')?.savedTokens).toBe(100000)
  await $.session.end({ reason: 'clear', sessionId: 'planner-1' })
  w.ids.now = 'planner-2'
  await enroll($, 'planner-2', 'central-planner', 'clear')
  await turn($, w, 't2', 5000)
  const one = w.record('planner-2')
  expect(one).toBeDefined()
  expect(one?.savedAt).toBe(undefined)
  expect(one?.savedTokens).toBe(undefined)
})

test('#632: a save that no heartbeat or turn end saw is noted at the next turn\'s start', async ($, on) => {
  const w = world(on)
  await enroll($)
  await turn($, w, 't1', 100000)
  await w.time.advance(1000)
  w.files.set(w.lineOf('planner-1'), { text: 'the start line', mtime: w.time.now() })
  expect(w.record('planner-1')?.savedTokens).toBe(undefined)
  await w.time.advance(1000)
  await start($, 't2')
  expect(w.record('planner-1')?.savedTokens).toBe(100000)
})

test('#632, F1: a smaller size measured before the next turn (a compaction) lowers the saved number', async ($, on) => {
  const w = world(on)
  await enroll($)
  await saves($, w, 't1', 100000)
  await w.time.advance(1000)
  await measure($, 30000)
  expect(w.record('planner-1')?.savedTokens).toBe(30000)
})

/** A read that is neither the pane opening nor Refresh: `/owner show`. */
const plain = ($: Engine) => $.command.run({ command: 'owner', args: 'show' })
const times = (opened: string[], name: string) => opened.filter(one => one === name).length

test('#474: a record read as ended is not opened at the next read, and is opened again after 10 minutes', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('old-1', { state: 'ended' })
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(1)
  await plain($)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(1)
  await w.time.advance(9 * MINUTE)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(1)
  await w.time.advance(2 * MINUTE)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBeGreaterThan(1)
})

test('#474: a record read as cleared is opened again after the pane is opened, and after Refresh', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('old-1', { state: 'cleared' })
  await plain($)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(1)
  await $.command.run({ command: 'owner', args: '' })
  expect(times(w.opened, 'old-1.json')).toBe(2)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(3)
  await plain($)
  expect(times(w.opened, 'old-1.json')).toBe(3)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'refresh' })
  await ui.unmount()
  expect(times(w.opened, 'old-1.json')).toBe(4)
})

test('#474: a session resumed under an id read as ended is on its card after 10 minutes', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('back-1', { state: 'ended', name: 'back-1' })
  await plain($)
  await w.time.advance(5 * MINUTE)
  w.other('back-1', { state: 'idle', name: 'back-1' })
  await plain($)
  await w.time.advance(6 * MINUTE)
  w.other('back-1', { state: 'idle', name: 'back-1' })
  await plain($)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /back-1 \(central-builder-manager\): running, idle/ })).toBeDefined()
  await ui.unmount()
})

test('#474, F1: a listed record that becomes this session\'s own is opened again at the next read', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('back-1', { state: 'ended', name: 'back-1' })
  await plain($)
  await plain($)
  expect(times(w.opened, 'back-1.json')).toBe(1)
  // The owner goes back to that session with /resume; it is now this one.
  w.ids.now = 'back-1'
  w.other('back-1', { state: 'idle', name: 'back-1' })
  await plain($)
  expect(times(w.opened, 'back-1.json')).toBe(2)
})

test('#474: a stopped or closed record is read each time and keeps its card; this session and a bad record are never listed', async ($, on) => {
  const w = world(on)
  await enroll($)
  w.other('stop-1', { beat: w.time.now() - 91000 })
  w.other('shut-1', { state: 'closed' })
  w.files.set(`${w.root()}/sessions/bad-1.json`, { text: '{ not json', mtime: w.time.now() })
  await plain($)
  await plain($)
  expect(times(w.opened, 'stop-1.json')).toBe(2)
  expect(times(w.opened, 'shut-1.json')).toBe(2)
  expect(times(w.opened, 'bad-1.json')).toBe(2)
  expect(times(w.opened, 'planner-1.json')).toBeGreaterThanOrEqual(2)
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'page:lines' })
  expect(await ui.find({ text: /stop-1 \(central-builder-manager\): stopped/ })).toBeDefined()
  expect(await ui.find({ text: /shut-1 \(central-builder-manager\): closed/ })).toBeDefined()
  await ui.unmount()
})

// #644: which record a chat with no role takes its role back from.
const ME = 'local_0a1b2c3d-4e5f-4a6b-8c7d-9e0f1a2b3c4d'
const YOU = 'local_11111111-2222-4333-8444-555555555555'
const HERE = 'C:/work/tools/.claude/memory/NEEDS-OWNER.md'
const rec = (id: string, fields: Partial<SessionRecord> = {}): SessionRecord => ({
  id,
  role: 'central-planner',
  kind: 'planner',
  project: HERE,
  branch: 'state/tools-central-planner',
  name: id,
  state: 'closed',
  turnStart: 0,
  turnEnd: 0,
  workStart: 0,
  tokens: 0,
  beat: 1000,
  ran: 0,
  sent: {},
  chat: ME,
  ...fields,
})
const here = (one: SessionRecord) => one.project === HERE
const judged = (all: SessionRecord[]) => chatRoleOf(all, ME, here)?.id

test("#644: a chat takes back the planner's record it held, the newest of this chat in this project", () => {
  expect(judged([rec('a', { beat: 1000 }), rec('b', { beat: 2000 })])).toBe('b')
  // A record of another project in the same chat is not looked at.
  expect(judged([rec('a'), rec('x', { beat: 9000, kind: 'manager', project: 'C:/work/other/q.md' })])).toBe('a')
  // A cleared record is as good as a closed one; a busy one is judged by the claim.
  expect(judged([rec('a', { state: 'cleared' })])).toBe('a')
})

test('#644: no record for another chat, a newer one of another kind, an ended one, one with no branch, or a role whose newest record is another chat\'s', () => {
  expect(judged([rec('a', { chat: YOU })])).toBe(undefined)
  expect(judged([rec('a', { chat: undefined })])).toBe(undefined)
  expect(judged([rec('a', { beat: 1000 }), rec('m', { beat: 2000, kind: 'manager', role: 'manager' })])).toBe(undefined)
  expect(judged([rec('a', { beat: 1000 }), rec('s', { beat: 2000, kind: 'assistant' })])).toBe(undefined)
  expect(judged([rec('a', { state: 'ended' })])).toBe(undefined)
  expect(judged([rec('a', { branch: undefined })])).toBe(undefined)
  expect(judged([rec('a', { beat: 1000 }), rec('o', { beat: 2000, chat: YOU })])).toBe(undefined)
  // An ended record of the role does not count as its newest.
  expect(judged([rec('a', { beat: 1000 }), rec('o', { beat: 2000, chat: YOU, state: 'ended' })])).toBe('a')
  // Another branch of the planner kind is another role.
  expect(judged([rec('a', { beat: 1000 }), rec('o', { beat: 2000, chat: YOU, branch: 'state/other' })])).toBe('a')
  expect(judged([])).toBe(undefined)
})

test('#644 (F3 of PR #649): a record keeps chat only in the app\'s form', () => {
  const text = (chat: unknown) => JSON.stringify({ ...rec('a'), chat })
  expect(recordOf(text(ME))?.chat).toBe(ME)
  for (const chat of ['local_abc', `${ME} more`, 'planner-1', 42, null, ''])
    expect(recordOf(text(chat))).not.toHaveProperty('chat')
})

test('#644: a start line pasted inside a paste tag is one; a paste tag further on frames nothing', () => {
  const want = { kind: 'manager', branch: 'state/tools-central-builder-manager' }
  expect(startLineOf(`<pasted_content>\n${LINES.toolsManager}\n</pasted_content>`)).toEqual(want)
  expect(startLineOf(`  <pasted_content>${LINES.toolsManager}</pasted_content>`)).toEqual(want)
  expect(startLineOf(`<system-reminder>\nx\n</system-reminder>\n<pasted_content>\n${LINES.toolsManager}\n</pasted_content>`)).toEqual(want)
  expect(startLineOf(`Here: <pasted_content>\n${LINES.toolsManager}\n</pasted_content>`)).toBe(undefined)
  expect(startLineOf('<pasted_content>\nWhat is open today?\n</pasted_content>')).toBe(undefined)
})

test('#644 M5: the closing paste tag right after an unquoted branch is not read into the branch', () => {
  const line = 'Act as the planner of x. State branch: state/planner'
  expect(startLineOf(`<pasted_content>${line}</pasted_content>`)?.branch).toBe('state/planner')
  expect(startLineOf(`<pasted_content>\n${line}\n</pasted_content>\n`)?.branch).toBe('state/planner')
})

test('#644: a crossed clear is still judged by 60 seconds', () => {
  const note = { mtimeMs: 100000 }
  expect(isCrossed(note, { turnStart: 100000 + 40000, turnEnd: 99000 })).toBe(true)
  expect(isCrossed(note, { turnStart: 100000 + 59000, turnEnd: 99000 })).toBe(true)
  expect(isCrossed(note, { turnStart: 100000 + 61000, turnEnd: 99000 })).toBe(false)
})
