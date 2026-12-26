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
const FIRE = 'action:Fire the first login'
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
    beforeWrite: undefined as ((path: string) => void | Promise<void>) | undefined,
    /** Runs before each read answers, with the file and how many reads it has had. */
    onRead: undefined as ((path: string, n: number) => void) | undefined,
    failWith: undefined as string | undefined,
    /** The next this many prompt submits are refused. */
    failSend: 0,
    attempts: 0,
    isStoreFailing: false,
    /** Holds the next read of the pane at its status line until this settles. */
    gate: undefined as Promise<void> | undefined,
    reachedStatus: undefined as (() => void) | undefined,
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
  on('fs.write', async ($$, e) => {
    const k = key(e.path)
    // A session's own record is not a queue write: it is not counted.
    if (!files.has(k) || k.includes('/sessions/')) {
      files.set(k, e.text)

      return { value: undefined }
    }
    w.attempts++
    await w.beforeWrite?.(k)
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
  // The session records a claim reads, in the mod's own folder.
  on('fs.list', ($$, e) => {
    const dir = `${key(e.path ?? '')}/`
    const value = [...files.keys()]
      .filter(path => path.startsWith(dir) && !path.slice(dir.length).includes('/'))
      .map(path => ({ name: path.slice(dir.length), kind: 'file' as const, size: 1, mtimeMs: 0, isLink: false }))
    if (value.length === 0) throw new Error('ENOENT')

    return { value }
  })
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: w.ids.now }))
  on('session.end', ($$, e) => ({ sessionId: e.sessionId }))
  on('prompt.submit', ($$, e) => {
    if (w.failSend > 0) {
      w.failSend -= 1
      throw new Error('the prompt was refused')
    }
    sent.push(e.text)

    return { text: e.text }
  })
  on('ui.status', async () => {
    // The first status call after `gate` is set waits for it: a read held in the middle.
    const held = w.gate
    if (held !== undefined) {
      w.gate = undefined
      w.reachedStatus?.()
      await held
    }

    return { value: undefined }
  })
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

  await $.command.run({ command: 'owner', args: 'role manager state/manager' })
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
  expect(w.toasts).toContain("Re-keyed 2 entries to this session's id")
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

// F1 of the review of PR #415: what the owner does while Submit runs stands.

test('F1: a choice staged while Submit runs is still staged after it', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  await ui.press({ key: `row:${FIRE}` })

  // The owner marks the action done after Submit has taken its copy.
  w.beforeWrite = async () => {
    w.beforeWrite = undefined
    await ui.press({ key: `done:${FIRE}` })
  }
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(files.get(OWN)).toContain('### [ ] Fire the first login')
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  w.beforeWrite = undefined
  await ui.press({ key: 'submit' })
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
  expect(files.get(OWN)).toContain('### [x] Fire the first login')
})

test('F1: a refused Submit does not bring back a choice the owner changed meanwhile', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  // A command lands before every write; the first time, the owner takes (a).
  let isFirst = true
  w.beforeWrite = async path => {
    w.touch(path, `${files.get(path) ?? ''}\n`)
    if (isFirst) {
      isFirst = false
      await ui.press({ key: `row:${WHO}` })
      await ui.press({ key: `pick:${WHO}:a` })
    }
  }
  await ui.press({ key: 'submit' })
  expect(w.toasts).toContain(
    'Not written: the queue file changed while Submit ran. 1 staged item is kept: press Submit again',
  )

  w.beforeWrite = undefined
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (a) The builder | pane, ')
  expect(files.get(OWN)).not.toContain('- Answer: (b)')
})

test('F1: a refused Submit does not bring back a choice the owner cleared meanwhile', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  let isFirst = true
  w.beforeWrite = async path => {
    w.touch(path, `${files.get(path) ?? ''}\n`)
    if (isFirst) {
      isFirst = false
      await ui.press({ key: 'clear' })
    }
  }
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).not.toContain('- Answer:')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

// F2 of the review of PR #415: what is kept after a refusal is really kept.

test('F2: a write that rejects after it cut the file short keeps the staged words through every read that follows', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  // The write cuts the file to its title, then rejects.
  w.beforeWrite = path => {
    w.touch(path, '# NEEDS-OWNER\n')
    w.failWith = 'the disk is full'
  }
  await ui.press({ key: 'submit' })

  expect(w.attempts).toBe(1)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
  expect(w.toasts.some(one => one.includes('1 staged item is kept'))).toBe(true)
  // The reads that come every 15 seconds are the Refresh button's read.
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'refresh' })
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  // The file is put back by hand: the words are still there to submit.
  w.beforeWrite = undefined
  w.failWith = undefined
  files.set(OWN, OWN_FILE)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('F2: the toast counts what is still staged, not what was staged', async ($, on) => {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  await ui.press({ key: `row:${FIRE}` })
  await ui.press({ key: `done:${FIRE}` })
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (2)')

  // Another pane answers the decision while Submit runs, and the file keeps changing.
  w.beforeWrite = path => {
    const text = files.get(path) ?? ''
    w.touch(
      path,
      `${text.includes('- Answer:') ? text : text.replace('- Session: session-1\n\n## Actions', '- Session: session-1\n- Answer: (a) The builder | pane, 2026-12-23 11:59:00, session session-7\n\n## Actions')}\n`,
    )
  }
  await ui.press({ key: 'submit' })

  expect(w.toasts).toContain(
    'Not written: the queue file changed while Submit ran. 1 staged item is kept: press Submit again',
  )
  expect(w.toasts.some(one => one.includes('2 staged items'))).toBe(false)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
})

/** A Submit whose write rejected after it cut the file short; the pane has read the short file. */
async function cutShortSubmit(
  $: Parameters<Parameters<typeof test>[1]>[0],
  on: On,
) {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  w.beforeWrite = path => {
    w.touch(path, '# NEEDS-OWNER\n')
    w.failWith = 'the disk is full'
  }
  await ui.press({ key: 'submit' })
  w.beforeWrite = undefined
  w.failWith = undefined

  return { files, w, ui }
}

test('F2: a second Submit with the file still cut keeps the words and says why', async ($, on) => {
  const { files, w, ui } = await cutShortSubmit($, on)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toBe('# NEEDS-OWNER\n')
  expect(w.toasts.some(one => one.startsWith('Submitted'))).toBe(false)
  expect(
    w.toasts.some(
      one => one.includes('1 staged item is kept, not written') && one.includes('not in the file'),
    ),
  ).toBe(true)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  files.set(OWN, OWN_FILE)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('F2: a second Submit with the file put back but not read yet keeps the words', async ($, on) => {
  const { files, w, ui } = await cutShortSubmit($, on)

  // The file is whole again, and the pane has not read it.
  files.set(OWN, OWN_FILE)
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toBe(OWN_FILE)
  expect(w.toasts.some(one => one.startsWith('Submitted'))).toBe(false)
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

// The last round of PR #415 (the planner's ruling on the re-check at 3e15b16):
// F1 a and b, F2 a and b, and the limit on what a kept choice may replace.

// The mod stamps in the machine's local time, from the mocked clock.
const two = (n: number) => String(n).padStart(2, '0')
const NOW = new Date(Date.UTC(2026, 11, 23, 12, 0, 0))
const LINE = `(b) Two-key merge | pane, ${NOW.getFullYear()}-${two(NOW.getMonth() + 1)}-${two(NOW.getDate())} ${two(NOW.getHours())}:${two(NOW.getMinutes())}:${two(NOW.getSeconds())}, session session-1`

/** The file as a write left it that died inside the Answer line it was making. */
const HALF = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-1
- Answer: ${LINE.slice(0, 40)}`

const FOREIGN_B =
  '- Answer: (b) Two-key merge | pane, 2026-12-23 11:59:00, session session-7'

/** The pane with one choice staged on the decision. */
async function staged($: Parameters<Parameters<typeof test>[1]>[0], on: On) {
  const files = new Map([[OWN, OWN_FILE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })

  return { files, w, ui }
}

test('F1 a: a choice changed on an entry this Submit answered is named in a toast that points to Change answer', async ($, on) => {
  const { files, w, ui } = await staged($, on)

  // The owner presses (a) on the same entry after Submit took its copy.
  w.beforeWrite = async () => {
    w.beforeWrite = undefined
    await ui.press({ key: `row:${WHO}` })
    await ui.press({ key: `pick:${WHO}:a` })
  }
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
  expect(
    w.toasts.some(
      one => one.includes('Who merges') && one.includes('not written') && one.includes('Change answer'),
    ),
  ).toBe(true)
})

test('F1 b: a comment added to an action this Submit ticked is named in a toast', async ($, on) => {
  const { files, w, ui } = await staged($, on)
  await ui.press({ key: `row:${FIRE}` })
  await ui.press({ key: `done:${FIRE}` })

  w.beforeWrite = async () => {
    w.beforeWrite = undefined
    // Marking it done closed the row: open it again to type.
    await ui.press({ key: `row:${FIRE}` })
    await ui.press({ key: `post:${FIRE}` })
    await ui.input({ key: `text:${FIRE}`, text: 'one more thing', kind: 'change' })
    await ui.press({ key: `send:${FIRE}` })
  }
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain('### [x] Fire the first login')
  expect(files.get(OWN)).not.toContain('one more thing')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
  expect(
    w.toasts.some(
      one => one.includes('Fire the first login') && one.includes('comment') && one.includes('not written'),
    ),
  ).toBe(true)
})

test('F2 a: a write that rejects after half its Answer line keeps the staged choice, and the next Submit writes the whole line over the half', async ($, on) => {
  const { files, w, ui } = await staged($, on)

  w.beforeWrite = path => {
    w.touch(path, HALF)
    w.failWith = 'the disk is full'
  }
  await ui.press({ key: 'submit' })
  w.beforeWrite = undefined
  w.failWith = undefined

  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
  expect(w.toasts.some(one => one.includes('1 staged item is kept'))).toBe(true)
  await ui.press({ key: 'refresh' })
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  await ui.press({ key: 'submit' })
  const lines = (files.get(OWN) ?? '').split('\n').filter(one => one.startsWith('- Answer:'))
  expect(lines).toHaveLength(1)
  expect(lines[0]).toMatch(/^- Answer: \(b\) Two-key merge \| pane, .*, session session-1$/)
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('F2 b: a read that took the whole file and ends after the failed write does not take the key out of the kept set', async ($, on) => {
  const { w, ui } = await staged($, on)

  // A read of the whole file stops at its status line ...
  let release!: () => void
  w.gate = new Promise<void>(done => {
    release = done
  })
  const reached = new Promise<void>(done => {
    w.reachedStatus = done
  })
  const slow = ui.press({ key: 'refresh' })
  await reached
  // ... the write cuts the file short and rejects, and the read ends as the next one begins.
  w.beforeWrite = path => {
    w.touch(path, '# NEEDS-OWNER\n')
    w.failWith = 'the disk is full'
    w.onRead = readPath => {
      if (readPath !== path) return
      w.onRead = undefined
      release()
    }
  }
  await ui.press({ key: 'submit' })
  await slow

  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
  expect(w.toasts.some(one => one.includes('1 staged item is kept'))).toBe(true)
})

test('F2 b: a read that takes the short file while the failed write is still running keeps the staged words', async ($, on) => {
  const { files, w, ui } = await staged($, on)

  w.beforeWrite = async path => {
    w.beforeWrite = undefined
    w.touch(path, '# NEEDS-OWNER\n')
    w.failWith = 'the disk is full'
    await ui.press({ key: 'refresh' })
  }
  await ui.press({ key: 'submit' })
  w.failWith = undefined

  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
  expect(w.toasts.some(one => one.includes('1 staged item is kept'))).toBe(true)

  files.set(OWN, OWN_FILE)
  await ui.press({ key: 'refresh' })
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
})

test('limit: an answer another pane gave after the failed write still stands after the next Submit, and a toast names the entry', async ($, on) => {
  const { files, w, ui } = await staged($, on)

  w.beforeWrite = path => {
    w.touch(path, HALF)
    w.failWith = 'the disk is full'
  }
  await ui.press({ key: 'submit' })
  w.beforeWrite = undefined
  w.failWith = undefined

  // Another pane answers the same option, with its own stamp and session.
  files.set(
    OWN,
    OWN_FILE.replace('- Session: session-1\n\n## Actions', `- Session: session-1\n${FOREIGN_B}\n\n## Actions`),
  )
  await ui.press({ key: 'refresh' })
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')
  w.toasts.length = 0
  w.attempts = 0

  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain(FOREIGN_B)
  expect(files.get(OWN)).not.toContain('session session-1\n')
  expect(w.attempts).toBe(0)
  expect(
    w.toasts.some(
      one => one.includes('Who merges') && one.includes('Change answer') && one.includes('not saved'),
    ),
  ).toBe(true)
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

// #343, guard 1: no write replaces an answer the pane has not shown.

const OTHER_A =
  '- Answer: (a) The builder | pane, 2026-12-23 11:30:00, session session-9'
const WITH_OTHER_A = (text: string) =>
  text.replace('- Session: session-1\n\n## Actions', `- Session: session-1\n${OTHER_A}\n\n## Actions`)

test('#343: an answer another pane gave before the write stands, a toast names the entry, and the other entries are written', async ($, on) => {
  const { files, w, ui } = await staged($, on)
  await ui.press({ key: `row:${FIRE}` })
  await ui.press({ key: `done:${FIRE}` })

  // The other pane's answer lands before the write, and a timed read then shows it.
  w.beforeWrite = async path => {
    w.beforeWrite = undefined
    w.touch(path, WITH_OTHER_A(files.get(path) ?? ''))
    await ui.press({ key: 'refresh' })
  }
  await ui.press({ key: 'submit' })

  const text = files.get(OWN) ?? ''
  expect(text).toContain(OTHER_A)
  expect(text).not.toContain('(b) Two-key merge | pane')
  expect(text).toContain('### [x] Fire the first login')
  expect(
    w.toasts.some(
      one =>
        one.includes('"Who merges"') &&
        one.includes('not saved') &&
        one.includes('another answer was given') &&
        one.includes('Change answer replaces it'),
    ),
  ).toBe(true)
  expect(w.toasts).toContain('Submitted: 1')
  expect(await ui.find({ key: 'submit' })).toBe(undefined)
})

test('#343: an answer another pane gave in the read before the write, which the pane had not yet shown, stands too', async ($, on) => {
  const { files, w, ui } = await staged($, on)

  // The answer lands, then the Submit writes, with no read of the pane between.
  w.touch(OWN, WITH_OTHER_A(files.get(OWN) ?? ''))
  await ui.press({ key: 'submit' })

  expect(files.get(OWN)).toContain(OTHER_A)
  expect(files.get(OWN)).not.toContain('(b) Two-key merge | pane')
  expect(w.toasts.some(one => one.includes('"Who merges"') && one.includes('not saved'))).toBe(true)
})

test('#343: Change answer removes the answer it showed and no other', async ($, on) => {
  const answered = OWN_FILE.replace(
    '- Session: session-1\n\n## Actions',
    '- Session: session-1\n- Answer: (b) Two-key merge | pane, 2026-12-23 11:00:00, session session-1\n\n## Actions',
  )
  const files = new Map([[OWN, answered]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })

  // Another pane replaces the answer before the write.
  w.beforeWrite = path => {
    w.beforeWrite = undefined
    w.touch(path, (files.get(path) ?? '').replace(/- Answer: .*\n/, `${OTHER_A}\n`))
  }
  await ui.press({ key: `reopen:${WHO}` })

  expect(files.get(OWN)).toContain(OTHER_A)
  expect(w.toasts.some(one => one.includes('Who merges') && one.includes('another answer'))).toBe(true)
  expect(w.toasts).not.toContain('Open again: Who merges')

  // The pane now shows the other answer: pressed again, it removes that one.
  await ui.press({ key: `reopen:${WHO}` })
  expect(files.get(OWN)).not.toContain('- Answer:')
  expect(w.toasts).toContain('Open again: Who merges')
})

// #343, guard 2: a failed send is tried again.

const THREE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-1

## Actions

### [ ] Fire the first login
- Session: session-1

### [ ] Tick me
- Session: session-1
`
const TICK = 'action:Tick me'

test('#343: a prompt submit that fails leaves the answer, the comment and the done mark undelivered, and the next read sends each once', async ($, on) => {
  const files = new Map([[OWN, THREE]])
  const w = world(on, files)
  w.ids.now = 'session-2'
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  await ui.press({ key: `row:${FIRE}` })
  await ui.press({ key: `post:${FIRE}` })
  await ui.input({ key: `text:${FIRE}`, text: 'check the login first' })
  await ui.press({ key: `row:${TICK}` })
  await ui.press({ key: `done:${TICK}` })
  await ui.press({ key: 'submit' })
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(files.get(OWN)).toContain('- Note: check the login first | pane, ')
  expect(w.sent).toHaveLength(0)

  // The session that raised them reads, and its prompt submit is refused.
  w.ids.now = 'session-1'
  w.failSend = 1
  await ui.press({ key: 'refresh' })
  for (let i = 0; i < 5; i++) await new Promise(done => setTimeout(done, 0))
  expect(w.sent).toHaveLength(0)

  // The next read sends all three, once.
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Who merges')
  expect(w.sent[0]).toContain('(b) Two-key merge')
  expect(w.sent[0]).toContain('check the login first')
  expect(w.sent[0]).toContain('Tick me')
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
})

test('#343 F1 of PR #491: a Submit whose own send fails leaves what it wrote undelivered, and the next read sends each once', async ($, on) => {
  const files = new Map([[OWN, THREE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  await ui.press({ key: `row:${FIRE}` })
  await ui.press({ key: `post:${FIRE}` })
  await ui.input({ key: `text:${FIRE}`, text: 'check the login first' })
  await ui.press({ key: `row:${TICK}` })
  await ui.press({ key: `done:${TICK}` })

  // The entries name this session: the Submit says them in its own chat, and
  // that send is refused.
  w.failSend = 1
  await ui.press({ key: 'submit' })
  for (let i = 0; i < 5; i++) await new Promise(done => setTimeout(done, 0))
  expect(files.get(OWN)).toContain('- Answer: (b) Two-key merge | pane, ')
  expect(w.sent).toHaveLength(0)

  // The next read says all three, once.
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
  expect(w.sent[0]).toContain('Who merges')
  expect(w.sent[0]).toContain('(b) Two-key merge')
  expect(w.sent[0]).toContain('check the login first')
  expect(w.sent[0]).toContain('Tick me')
  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
})

test('#343 F1 of PR #491: a Submit whose own send works is not said again by the next read', async ($, on) => {
  const files = new Map([[OWN, THREE]])
  const w = world(on, files)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })
  await ui.press({ key: `row:${WHO}` })
  await ui.press({ key: `pick:${WHO}:b` })
  await ui.press({ key: `row:${TICK}` })
  await ui.press({ key: `done:${TICK}` })
  await ui.press({ key: 'submit' })
  expect(w.sent).toHaveLength(1)

  await ui.press({ key: 'refresh' })
  expect(w.sent).toHaveLength(1)
})
