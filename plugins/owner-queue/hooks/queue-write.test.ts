import { expect, test } from 'claude-code/testing'

import { add, run, writeWhole } from './queue-edit.ts'
import type { Disk, Io } from './queue-edit.ts'

// #343, guard 3: the queue command never leaves half a file.

const FILE = `# NEEDS-OWNER

## Decisions

### [ ] Who merges
- Options: (a) The builder; (b) Two-key merge
- Session: session-1

## Actions

### [ ] Fire the first login
- Session: session-1
`

const BLOCK = '### [ ] Added by the command\n- Session: session-9\n- Steps: run it\n'
const PATH = 'queue/NEEDS-OWNER.md'

/** A disk of files, with a place to fail each of the three operations. */
function disk(files: Record<string, string>) {
  const fail = {
    write: undefined as string | undefined,
    /** The write puts this much of the text down, then fails. */
    isHalfWritten: false,
    rename: undefined as string | undefined,
    remove: undefined as string | undefined,
  }
  const ops: Disk = {
    write: (path, text) => {
      if (fail.write !== undefined) {
        if (fail.isHalfWritten) files[path] = text.slice(0, text.length / 2)
        throw new Error(fail.write)
      }
      files[path] = text
    },
    rename: (from, to) => {
      if (fail.rename !== undefined) throw new Error(fail.rename)
      files[to] = files[from]
      delete files[from]
    },
    remove: path => {
      if (fail.remove !== undefined) throw new Error(fail.remove)
      delete files[path]
    },
  }

  return { ops, fail }
}

/** The command over a disk: reads see the files, its one write is `writeWhole`. */
function command(files: Record<string, string>, d: ReturnType<typeof disk>) {
  const out: string[] = []
  const io: Io = {
    read: path => {
      if (files[path] === undefined) throw new Error(`no file ${path}`)

      return files[path]
    },
    write: (path, text) => writeWhole(path, text, d.ops, 'test'),
    print: line => out.push(line),
  }

  return { io, out }
}

const args = ['add', 'action', '--block-file', 'block.txt']

test('a write that works replaces the file whole and leaves no temporary file in the folder', () => {
  const files: Record<string, string> = { [PATH]: FILE, 'block.txt': BLOCK }
  const d = disk(files)
  const c = command(files, d)

  expect(run([PATH, ...args], c.io)).toBe(0)
  expect(files[PATH]).toBe(add(FILE, 'action', BLOCK).text)
  expect(Object.keys(files).sort()).toEqual(['block.txt', PATH])
})

test('the temporary file is made in the queue file\'s own folder', () => {
  const seen: string[] = []
  const files: Record<string, string> = { [PATH]: FILE }
  const d = disk(files)
  const ops: Disk = {
    ...d.ops,
    rename: (from, to) => {
      seen.push(from, to)
      d.ops.rename(from, to)
    },
  }

  writeWhole(PATH, 'new', ops, 'test')
  expect(seen[1]).toBe(PATH)
  expect(seen[0]).not.toBe(PATH)
  expect(seen[0].slice(0, seen[0].lastIndexOf('/'))).toBe('queue')
})

test('a rename that fails leaves the old file whole, removes the temporary file, and the command ends with an error that says so', () => {
  const files: Record<string, string> = { [PATH]: FILE, 'block.txt': BLOCK }
  const d = disk(files)
  const c = command(files, d)
  d.fail.rename = 'EPERM: the file is in use'

  expect(run([PATH, ...args], c.io)).toBe(1)
  expect(files[PATH]).toBe(FILE)
  expect(Object.keys(files).sort()).toEqual(['block.txt', PATH])
  expect(c.out.at(-1)).toContain('the queue file was not changed')
  expect(c.out.at(-1)).toContain('EPERM: the file is in use')
})

test('a write that fails half way leaves the old file whole and removes the half file', () => {
  const files: Record<string, string> = { [PATH]: FILE, 'block.txt': BLOCK }
  const d = disk(files)
  const c = command(files, d)
  d.fail.write = 'ENOSPC: no space left'
  d.fail.isHalfWritten = true

  expect(run([PATH, ...args], c.io)).toBe(1)
  expect(files[PATH]).toBe(FILE)
  expect(Object.keys(files).sort()).toEqual(['block.txt', PATH])
  expect(c.out.at(-1)).toContain('the queue file was not changed')
  expect(c.out.at(-1)).toContain('ENOSPC: no space left')
})

test('a temporary file that cannot be removed is named in the error, and the old file is still whole', () => {
  const files: Record<string, string> = { [PATH]: FILE, 'block.txt': BLOCK }
  const d = disk(files)
  const c = command(files, d)
  d.fail.rename = 'EPERM: the file is in use'
  d.fail.remove = 'EBUSY: locked'

  expect(run([PATH, ...args], c.io)).toBe(1)
  expect(files[PATH]).toBe(FILE)
  expect(c.out.at(-1)).toContain('the queue file was not changed')
  expect(c.out.at(-1)).toContain('could not be removed')
})
