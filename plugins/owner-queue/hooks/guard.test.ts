import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code/testing'

import { add, run } from './queue-edit.ts'
import type { Io } from './queue-edit.ts'

// #142: every write the mod makes to a queue file goes through one guarded
// write (queue-guard.ts), and the queue command keeps its own check.

const OWN = '.claude/memory/NEEDS-OWNER.md'
const DYN = 'C:/work/dynasty/.claude/memory/NEEDS-OWNER.md'

const OWN_FILE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-1

## Actions

### [ ] Fire the first login
- Session: session-1
`

const DYN_FILE = `# NEEDS-OWNER

## Decisions

### [ ] Their thing
- Options: (a) yes; (b) no
- Session: session-1
`

const BLOCK = '### [ ] Added by the command\n- Session: session-9\n- Steps: run it\n'

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

const ENDED = { reason: 'clear', sessionId: 'session-1', resume: { id: 'session-1' } } as const

const WHO = 'decision:Who merges'
const THEIRS = `${DYN}|decision:Their thing`

/** The engine beneath the mod: files with versions, a store, and the places a foreign write can land. */
function world(on: On, files: Map<string, string>) {
  const toasts: string[] = []
  const sent: string[] = []
  /** What was written, in order: `write:<file>` and `store:<key>`. */
  const log: string[] = []
  const store = new Map<string, unknown>()
  const versions = new Map<string, number>()
  const w = {
    toasts,
    sent,
    log,
    store,
    ids: { now: 'session-1' },
    /** A foreign write of the file at its current text, seen by the next read. */
    touch: (path: string, text: string) => {
      files.set(path, text)
      versions.set(path, (versions.get(path) ?? 1) + 1)
    },
    /** Runs before each write lands; it is where a foreign write beats ours. */
    beforeWrite: undefined as ((path: string) => void) | undefined,
    /** Runs before each read answers, with the file and how many reads it has had. */
    onRead: undefined as ((path: string, n: number) => void) | undefined,
    failWith: undefined as string | undefined,
    attempts: 0,
    isStoreFailing: false,
  }
  const reads = new Map<string, number>()
  const key = (path: string) => {
    const slashed = path.replaceAll('\\', '/')

    return !files.has(slashed) && slashed.endsWith(`/${OWN}`) ? OWN : slashed
  }
  mock.clock(on, { now: Date.UTC(2026, 11, 23, 12, 0, 0) })
  mock.env(on, { USERPROFILE: 'C:/home' })
  on('store.get', ($$, e) => ({ value: store.get(e.key) }))
  on('store.set', ($$, e) => {
    if (w.isStoreFailing) return { deny: 'the store is gone' }
    store.set(e.key, e.value)
    log.push(`store:${e.key}`)

    return { value: undefined }
  })
  on('store.delete', ($$, e) => {
    store.delete(e.key)

    return { value: undefined }
  })
  on('store.keys', () => ({ value: [...store.keys()] }))
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')
    const k = key(e.path)
    const text = files.get(k)
    if (text === undefined) throw new Error('missing')
    reads.set(k, (reads.get(k) ?? 0) + 1)
    w.onRead?.(k, reads.get(k) ?? 0)

    return { value: files.get(k) ?? text }
  })
  on('fs.stat', ($$, e) => {
    const k = key(e.path)
    const text = files.get(k)
    if (text === undefined) throw new Error('missing')

    return {
      value: {
        kind: 'file',
        size: text.length,
        mtimeMs: 0,
        isLink: false,
        version: versions.get(k) ?? 1,
      },
    }
  })
  on('fs.write', ($$, e) => {
    const k = key(e.path)
    if (!files.has(k)) {
      files.set(k, e.text)

      return { value: undefined }
    }
    w.attempts++
    w.beforeWrite?.(k)
    // A hook's `deny` makes the call reject; a throw would only skip the hook.
    if (w.failWith !== undefined) return { deny: w.failWith }
    const version = versions.get(k) ?? 1
    if (e.ifVersion !== undefined && e.ifVersion !== version)
      return { value: { isSet: false, version } }
    files.set(k, e.text)
    versions.set(k, version + 1)
    log.push(`write:${k}`)

    return {
      value: e.ifVersion === undefined ? undefined : { isSet: true, version: version + 1 },
    }
  })
  on('fs.exists', ($$, e) => ({ value: files.has(key(e.path)) }))
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: w.ids.now }))
  on('session.end', ($$, e) => ({ sessionId: e.sessionId }))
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

  return w
}

/** A command line over a map of files; `read` can run a hook. */
function memory(files: Record<string, string>, onRead?: (path: string, n: number) => void) {
  const out: string[] = []
  const reads: Record<string, number> = {}
  const io: Io = {
    read: path => {
      reads[path] = (reads[path] ?? 0) + 1
      onRead?.(path, reads[path])
      if (files[path] === undefined) throw new Error(`no file ${path}`)

      return files[path]
    },
    write: (path, text) => {
      files[path] = text
    },
    print: line => out.push(line),
  }

  return { files, out, io }
}

const withBlock = (title: string) =>
  `### [ ] ${title}\n- Session: session-9\n- Steps: run it\n`

test('two commands at once: the second finds the file changed, writes nothing, and succeeds when run again', () => {
  const files: Record<string, string> = { 'q.md': OWN_FILE, 'a.md': withBlock('From A'), 'b.md': withBlock('From B') }
  let isNested = false
  // B runs to its end inside A's second read, as a second process would.
  const m = memory(files, (path, n) => {
    if (path === 'q.md' && n === 2 && !isNested) {
      isNested = true
      expect(run(['q.md', 'add', 'action', '--block-file', 'b.md'], m.io)).toBe(0)
    }
  })

  expect(run(['q.md', 'add', 'action', '--block-file', 'a.md'], m.io)).toBe(1)
  expect(m.out.at(-1)).toContain('changed while it was being edited')
  expect(files['q.md']).toContain('From B')
  expect(files['q.md']).not.toContain('From A')

  expect(run(['q.md', 'add', 'action', '--block-file', 'a.md'], m.io)).toBe(0)
  expect(files['q.md']).toContain('From A')
  expect(files['q.md']).toContain('From B')
})

test('a command and a Submit: the command lands between the two reads, and both are kept', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  // The guard's second read of the file is the one after its first.
  w.onRead = (path, n) => {
    if (path === OWN && n === 2) {
      w.onRead = undefined
      w.touch(OWN, add(files.get(OWN) ?? '', 'action', BLOCK).text)
    }
  }
  await ui.press({ key: 'submit' })

  const text = files.get(OWN) ?? ''
  expect(text).toContain('Added by the command')
  expect(text).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(w.toasts).toContain('Submitted: 1')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('a command and a Submit: the command lands after both reads, and the write by version misses and starts over', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  w.beforeWrite = path => {
    w.beforeWrite = undefined
    w.touch(path, add(files.get(path) ?? '', 'action', BLOCK).text)
  }
  await ui.press({ key: 'submit' })

  const text = files.get(OWN) ?? ''
  expect(w.attempts).toBe(2)
  expect(text).toContain('Added by the command')
  expect(text).toContain('- Answer: (b) Two-key merge | pane, ')
  // The records of the answer were stored once, after the file landed.
  expect(w.log.filter(one => one.startsWith('store:delivered:'))).toHaveLength(1)
  expect(w.log.indexOf('write:' + OWN)).toBeLessThan(w.log.indexOf('store:delivered:session-1'))
})

test('a re-key and a Submit: a re-key that lands in the Submit keeps the new id', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  // Another session's copy of the mod re-keys session-1 to session-2 first.
  w.beforeWrite = path => {
    w.beforeWrite = undefined
    w.touch(path, (files.get(path) ?? '').replaceAll('- Session: session-1', '- Session: session-2'))
  }
  await ui.press({ key: 'submit' })

  const text = files.get(OWN) ?? ''
  expect(text).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(text.split('\n').filter(one => one.startsWith('- Session: session-1'))).toHaveLength(0)
  expect(text.split('\n').filter(one => one.startsWith('- Session: session-2'))).toHaveLength(2)
})

test('a re-key and a Submit: a Submit that lands in the re-key keeps its Answer line', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)

  await $.session.end(ENDED)
  w.ids.now = 'session-2'
  // The Submit of another pane lands after the re-key read, before its write.
  w.beforeWrite = path => {
    w.beforeWrite = undefined
    w.touch(
      path,
      (files.get(path) ?? '').replace(
        '- Session: session-1\n\n## Actions',
        '- Session: session-1\n- Answer: (b) Two-key merge | pane, 2026-12-23 12:00:00, session session-1\n\n## Actions',
      ),
    )
  }
  await $.command.run({ command: 'owner', args: '' })

  const text = files.get(OWN) ?? ''
  expect(w.attempts).toBe(2)
  expect(text).toContain('- Answer: (b) Two-key merge | pane, 2026-12-23 12:00:00, session session-1\n')
  expect(text.split('\n').filter(one => one.startsWith('- Session: session-1'))).toHaveLength(0)
  expect(w.toasts).toContain("Re-keyed 2 entries to this session's new id")
})

test('a Submit that is refused three times writes nothing, keeps what was staged and stores no record; pressed again, it writes once', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  w.log.length = 0

  // A command lands before every write.
  w.beforeWrite = path => w.touch(path, `${files.get(path) ?? ''}\n`)
  await ui.press({ key: 'submit' })

  expect(w.attempts).toBe(3)
  expect(files.get(OWN)).not.toContain('- Answer:')
  expect(w.log).toEqual([])
  expect(w.sent).toHaveLength(0)
  expect(w.toasts).toContain(
    'Not written: the queue file changed while Submit ran. 1 staged item is kept: press Submit again',
  )
  expect(w.toasts.some(one => one.startsWith('Submitted'))).toBe(false)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  w.beforeWrite = undefined
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(w.log.filter(one => one === `write:${OWN}`)).toHaveLength(1)
  expect(w.log.filter(one => one === 'store:answers')).toHaveLength(1)
  expect(w.sent).toHaveLength(1)
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('a write that rejects is not tried again: nothing is cleared and the toast names the failure', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  w.log.length = 0

  w.failWith = 'the disk is gone'
  await ui.press({ key: 'submit' })

  expect(w.attempts).toBe(1)
  expect(files.get(OWN)).toBe(OWN_FILE)
  expect(w.log).toEqual([])
  expect(
    w.toasts.some(
      one =>
        one.includes('could not be written (') &&
        one.includes('the disk is gone') &&
        one.includes('1 staged item is kept'),
    ),
  ).toBe(true)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  w.failWith = undefined
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('a record that fails after the file is written still clears what was staged, and says so', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  w.isStoreFailing = true
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(
    w.toasts.some(
      one => one.includes("the pane's record of it failed (") && one.includes('the store is gone'),
    ),
  ).toBe(true)
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('Change answer on a file that keeps changing leaves the Answer line, and works when the file is quiet', async ($, on) => {
  const answered = OWN_FILE.replace(
    '- Session: session-1\n\n## Actions',
    '- Session: session-1\n- Answer: (b) Two-key merge | pane, 2026-12-23 11:00:00, session session-1\n\n## Actions',
  )
  const files = new Map([[OWN, answered]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })

  w.beforeWrite = path => w.touch(path, `${files.get(path) ?? ''}\n`)
  await ui.press({ key: `reopen:${WHO}` })

  expect(w.attempts).toBe(3)
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge')
  expect(w.toasts).toContain(
    'The queue file changed while it was being edited: press Change answer again',
  )

  w.beforeWrite = undefined
  await ui.press({ key: `reopen:${WHO}` })
  expect(files.get(OWN)).not.toContain('- Answer:')
  expect(w.toasts).toContain('Open again: Who merges')
})

test(
  'two queue files, one refused: the other is written and cleared, the refused one keeps its staged item',
  { options: { queues: [DYN] } },
  async ($, on) => {
    const files = new Map([
      [OWN, OWN_FILE],
      [DYN, DYN_FILE],
    ])
    const w = world(on, files)
    await $.command.run({ command: 'owner', args: '' })
    const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
    await ui.press({ key: `row:${WHO}` })
    await ui.press({ key: `pick:${WHO}:b` })
    await ui.press({ key: `row:${THEIRS}` })
    await ui.press({ key: `pick:${THEIRS}:b` })
    expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (2)')

    w.beforeWrite = path => {
      if (path === DYN) w.touch(path, `${files.get(path) ?? ''}\n`)
    }
    await ui.press({ key: 'submit' })

    expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
    expect(files.get(DYN)).not.toContain('- Answer:')
    expect(w.toasts).toContain('Submitted: 1')
    expect(w.toasts).toContain(
      'Not written: the queue file changed while Submit ran. 1 staged item is kept: press Submit again',
    )
    expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

    w.beforeWrite = undefined
    await ui.press({ key: 'submit' })
    expect(files.get(DYN)).toContain('- Answer: (b) no | pane, ')
    expect(await ui.find({ key: 'submit' })).toBe(undefined)
  },
)
