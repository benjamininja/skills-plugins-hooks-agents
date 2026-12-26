import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code/testing'

// #234: a comment reaches its session with the done mark, and a Note keeps its
// record when its entry gets a new title.

const FILE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-2

## Actions

### [ ] Fire the first login
- Ticket: #92
- Session: session-2

### [ ] Mine to do
- Session: session-1
`

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

const THEIRS = 'action:Fire the first login'
const MINE = 'action:Mine to do'
const ASKED = 'decision:Who merges'
const UNKNOWN = /The pane has no record of this line\. Check it before anyone takes it as the owner's words\./

type World = {
  file: string
  session: string
  sent: string[]
  fail: boolean
  time: { advance(ms: number): Promise<unknown> }
  /** The mod's store, as a map of JSON text. */
  stored: Map<string, string>
  /** After `skip` more reads of this key, the next read of it fails once. */
  failRead?: { key: string; skip: number }
}

function rig(on: On): World {
  const w = {
    file: FILE,
    session: 'session-1',
    sent: [],
    fail: false,
    stored: new Map<string, string>(),
  } as World
  on('store.get', ($$, e) => {
    if (e.key === w.failRead?.key) {
      if (w.failRead.skip > 0) w.failRead.skip -= 1
      else {
        w.failRead = undefined
        throw new Error('the store is gone')
      }
    }
    const one = w.stored.get(e.key)

    return { value: one === undefined ? undefined : JSON.parse(one) }
  })
  on('store.set', ($$, e) => {
    w.stored.set(e.key, JSON.stringify(e.value))

    return { value: undefined }
  })
  on('store.delete', ($$, e) => {
    w.stored.delete(e.key)

    return { value: undefined }
  })
  on('store.keys', () => ({ value: [...w.stored.keys()] }))
  w.time = mock.clock(on, { now: Date.UTC(2026, 9, 12, 12, 0, 0) })
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')

    return { value: w.file }
  })
  on('fs.write', ($$, e) => {
    w.file = e.text

    return { value: undefined }
  })
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: w.session }))
  on('prompt.submit', ($$, e) => {
    if (w.fail) {
      w.fail = false
      throw new Error('the send failed')
    }
    w.sent.push(e.text)

    return { text: e.text }
  })
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('ui.open', () => ({ value: { isPlaced: true } }))

  return w
}

type Ui = {
  press(one: { key: string }): Promise<unknown>
  input(one: { key: string; text: string; kind?: 'change' }): Promise<unknown>
}

async function type(ui: Ui, id: string, text: string) {
  await ui.press({ key: `post:${id}` })
  await ui.input({ key: `text:${id}`, text, kind: 'change' })
  await ui.press({ key: `send:${id}` })
}

const times = (all: string[], words: string) => all.join('\n').split(words).length - 1

test('a comment and a done mark submitted together are both said in the raising session, once each', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })
  expect(w.file).toContain('### [x] Fire the first login')
  expect(w.sent).toHaveLength(0)

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Marked done by the owner in the owner-queue pane')
  expect(w.sent[0]).toContain('Action: Fire the first login (#92), marked done')
  expect(w.sent[0]).toContain('Comment: which login?')
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(times(w.sent, 'which login?')).toBe(1)
  await ui.unmount()
})

test('a comment of an earlier Submit that the raising session had not read is said with the done mark', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await type(ui, THEIRS, 'first thought')
  await ui.press({ key: 'submit' })
  await type(ui, THEIRS, 'second thought')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: first thought')).toBe(1)
  expect(times(w.sent, 'Comment: second thought')).toBe(1)
  expect(times(w.sent, 'marked done')).toBe(1)
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: first thought')).toBe(1)
  expect(times(w.sent, 'Comment: second thought')).toBe(1)
  await ui.unmount()
})

test('a comment the raising session had read is not said again with the done mark', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await type(ui, THEIRS, 'first thought')
  await ui.press({ key: 'submit' })
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: first thought')).toBe(1)

  w.session = 'session-1'
  await ui.press({ key: 'refresh' })
  await type(ui, THEIRS, 'second thought')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: first thought')).toBe(1)
  expect(times(w.sent, 'Comment: second thought')).toBe(1)
  expect(times(w.sent, 'marked done')).toBe(1)
  await ui.unmount()
})

test('after a failed send from the raising session\'s own pane the comment and the done mark are said once', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await type(ui, MINE, 'note to self')
  await ui.press({ key: `done:${MINE}` })
  w.fail = true
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(0)

  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Comment: note to self')
  expect(w.sent[0]).toContain('Action: Mine to do, marked done')
  expect(times(w.sent, 'note to self')).toBe(1)
  await ui.unmount()
})

test('a send that works from the raising session\'s own pane says nothing more at the next read', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await type(ui, MINE, 'note to self')
  await ui.press({ key: `done:${MINE}` })
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(1)
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  await ui.unmount()
})

test('a done mark without a comment gives the text it always gave', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })

  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toMatch(
    /^Marked done by the owner in the owner-queue pane, carried to this session, which raised them:\n- Action: Fire the first login \(#92\), marked done \d{4}-\d\d-\d\d \d\d:\d\d:\d\d$/,
  )
  await ui.unmount()
})

// The review of PR #510: F1, the same words on two entries are two comments.

const SECOND = 'action:Fire the second login'
const TWO = `${FILE}
### [ ] Fire the second login
- Session: session-2
`

test('F1: the same words on two entries of one session are said for each, when one is marked done', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'same words')
  await type(ui, SECOND, 'same words')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.unmount()
})

test('F1: the same words on two entries marked done together are said for each', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'same words')
  await type(ui, SECOND, 'same words')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: `done:${SECOND}` })
  await ui.press({ key: 'submit' })

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.unmount()
})

// F2: an earlier comment is said when the raising session's own pane marks its entry done.

test('F2: an earlier unheard comment is said by the own pane\'s Submit that marks its entry done', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'earlier thought')
  await ui.press({ key: 'submit' })
  await ui.press({ key: `done:${THEIRS}` })

  w.session = 'session-2'
  await ui.press({ key: 'submit' })
  expect(times(w.sent, 'Comment: earlier thought')).toBe(1)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: earlier thought')).toBe(1)
  await ui.unmount()
})

test('F2: the same after a failed send', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'earlier thought')
  await ui.press({ key: 'submit' })
  await ui.press({ key: `done:${THEIRS}` })

  w.session = 'session-2'
  w.fail = true
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(0)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: earlier thought')).toBe(1)
  await ui.unmount()
})

// The review of PR #510, the second push: F4's words and the time of an earlier comment.

test('a comment a done mark carries says it is a comment and not an answer, and not that the entry stays open', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Comment: which login?')
  expect(w.sent[0]).toContain('It is a comment, not an answer.')
  expect(w.sent[0]).not.toContain('the entry stays open')
  await ui.unmount()
})

test('a comment on an entry that stays open keeps its words', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('It is a comment, not an answer: the entry stays open.')
  await ui.unmount()
})

test('an earlier comment said by the own pane\'s Submit carries its own time, not the time of that Submit', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'earlier thought')
  await ui.press({ key: 'submit' })
  const earlier = /pane, (\d{4}-\d\d-\d\d \d\d:\d\d)/.exec(w.file)?.[1] ?? ''
  expect(earlier).not.toBe('')
  await ui.press({ key: `done:${THEIRS}` })

  await w.time.advance(2 * 60 * 60 * 1000)
  w.session = 'session-2'
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Comment: earlier thought')
  expect(w.sent[0]).toContain(`Time: ${earlier}\n`)
  // The Submit's own time stays in the header, and is not the comment's.
  expect(w.sent[0]).toContain('Owner\'s Submit in the owner-queue pane, 2026-10-12 09:')
  expect(w.sent[0]).not.toContain('Time: 2026-10-12 09:')
  await ui.unmount()
})

const RETITLED = (file: string) =>
  file.replace('### [ ] Fire the first login', '### [ ] Fire the login')

test('a Note whose entry got a new title is not flagged and reaches the session the entry names', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })

  w.file = RETITLED(w.file)
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(0)
  expect(await ui.find({ text: /You said/ })).toBeDefined()
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Comment: which login?')
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  await ui.unmount()
})

test('a Note said under the old title is not said again under the new one', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)

  w.file = RETITLED(w.file)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(w.sent).toHaveLength(1)
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(0)
  await ui.unmount()
})

test('the same line under a title while the old entry is still open is flagged and not said', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })
  const line = /- Note: .*/.exec(w.file)?.[0] ?? ''
  expect(line).toContain('which login?')
  w.file = `${w.file}\n### [ ] Fire it again\n- Session: session-2\n${line}\n`

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(1)
  expect(times(w.sent, 'Comment: which login?')).toBe(1)
  await ui.unmount()
})

test('a line with a stamp and no record is flagged, the stamp alone is no proof', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })
  // A hand-written line with the same stamp, under a new title.
  const line = /- Note: .*/.exec(w.file)?.[0] ?? ''
  const stamp = line.slice(line.lastIndexOf(' | pane, '))
  w.file = RETITLED(w.file).replace(line, `- Note: sneaky${stamp}`)

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(1)
  expect(times(w.sent, 'sneaky')).toBe(0)
  await ui.unmount()
})

test('an Answer line under a new title is still flagged', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await ui.press({ key: `pick:${ASKED}:b` })
  await ui.press({ key: 'submit' })
  expect(w.file).toContain('- Answer: (b) Two-key merge | pane')

  w.file = w.file.replace('### [ ] Who merges', '### [ ] Who merges it')
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(
    await ui.findAll({ type: 'Text', text: /Not written by the pane\. Check it before anyone acts on it\./ }),
  ).toHaveLength(1)
  await ui.unmount()
})

// The ruling on PR #510 (item 2 of #512): the same words on two entries, one of
// them marked done, the other given a new title before the session reads.

const SECOND_NOW = 'action:Fire the 2nd login'
const second = (file: string, title: string) =>
  file.replace('### [ ] Fire the second login', `### [ ] ${title}`)

async function sameWords(ui: Ui) {
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'same words')
  await type(ui, SECOND, 'same words')
  await ui.press({ key: `done:${THEIRS}` })
  await ui.press({ key: 'submit' })
}

test('#512 item 2: the comment on the entry given a new title is said once, with the other marked done in the same Submit', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await sameWords(ui)

  w.file = second(w.file, 'Fire the 2nd login')
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.unmount()
})

test('#512 item 2: the same when the renamed entry is then marked done from another session\'s pane before the read', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await sameWords(ui)

  w.file = second(w.file, 'Fire the 2nd login')
  w.session = 'session-3'
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  await ui.press({ key: `done:${SECOND_NOW}` })
  await ui.press({ key: 'submit' })
  expect(w.file).toContain('### [x] Fire the 2nd login')

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  expect(times(w.sent, 'marked done')).toBe(2)
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.unmount()
})

test('#512 item 2: a comment said under the old title is not said again under the new one, with another entry done beside it', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await sameWords(ui)

  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  w.file = second(w.file, 'Fire the 2nd login')
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  await ui.unmount()
})

test('#512 item 2: a title that changes twice after the comment was said does not say it again', async ($, on) => {
  const w = rig(on)
  w.file = TWO
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await sameWords(ui)

  w.file = second(w.file, 'Fire the 2nd login')
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  w.file = w.file.replace('### [ ] Fire the 2nd login', '### [ ] Fire the third login')
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(times(w.sent, 'Comment: same words')).toBe(2)
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(0)
  await ui.unmount()
})

test('#512 item 2: a single entry whose title changes twice after its comment was said does not say it again', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, THEIRS, 'which login?')
  await ui.press({ key: 'submit' })
  w.session = 'session-2'
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)

  w.file = RETITLED(w.file)
  await ui.press({ key: 'refresh' })
  w.file = w.file.replace('### [ ] Fire the login', '### [ ] Fire the login again')
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'expand-all' })
  expect(w.sent).toHaveLength(1)
  expect(await ui.findAll({ type: 'Text', text: UNKNOWN })).toHaveLength(0)
  await ui.unmount()
})

// Item 3 of #512: a failed read of the own session's record is not written back as empty.

const OWN = `${FILE}
### [ ] Mine too
- Session: session-1
`

test('#512 item 3: a failed read of the own session\'s record leaves that record as it was', async ($, on) => {
  const w = rig(on)
  w.file = OWN
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, 'action:Mine too', 'first remark')
  await ui.press({ key: 'submit' })
  expect(times(w.sent, 'first remark')).toBe(1)
  const before = w.stored.get('noted:session-1') ?? ''
  expect(before).toContain('first remark')

  w.session = 'session-2'
  await type(ui, MINE, 'second remark')
  await ui.press({ key: 'submit' })
  w.session = 'session-1'
  await ui.press({ key: `done:${MINE}` })
  w.failRead = { key: 'noted:session-1', skip: 0 }
  await ui.press({ key: 'submit' })
  expect(w.failRead).toBeUndefined()
  expect(w.stored.get('noted:session-1')).toBe(before)

  expect(times(w.sent, 'Comment: second remark')).toBe(1)
  await ui.press({ key: 'refresh' })
  expect(times(w.sent, 'first remark')).toBe(1)
  expect(times(w.sent, 'second remark')).toBe(1)
  await ui.unmount()
})

test('the header of the own pane\'s message says that a comment\'s entry stays open unless it stands under Marked done', async ($, on) => {
  const w = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: 'expand-all' })
  await type(ui, MINE, 'note to self')
  await ui.press({ key: `done:${MINE}` })
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain(
    'it is not an answer, and its entry stays open unless it stands under Marked done below.',
  )
  expect(w.sent[0]).toContain('Marked done:\n- Action: Mine to do')
  await ui.unmount()
})
