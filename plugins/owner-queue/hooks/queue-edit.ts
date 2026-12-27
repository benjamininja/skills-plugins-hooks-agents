import { answerOf, fault, notesOf, options, parse, sessionOf } from './parse.ts'

export type Kind = 'decision' | 'action'

type Entry = {
  kind: Kind
  title: string
  isDone: boolean
  /** The title line, and one past the entry's last line (the next heading). */
  from: number
  to: number
}

const FENCE = '```'
const PANE_LINE = /^\s*[-*]\s+\**\s*(?:Answer|Note)\s*\**\s*:/i
const NOTE_LINE = /^\s*[-*]\s+\**\s*Note\s*\**\s*:/i
const ANSWER_LINE = /^\s*[-*]\s+\**\s*Answer\s*\**\s*:/i

const bare = (line: string) => line.replace(/\r$/, '')

export type HeldBy = 'Note' | 'Answer' | 'Note and Answer'

/** The lines of one entry that hold it, given which overrides were passed. */
const heldBy = (
  lines: string[],
  withNotes: boolean,
  withAnswers: boolean,
): HeldBy | undefined => {
  const hasNote = !withNotes && lines.some(line => NOTE_LINE.test(bare(line)))
  const hasAnswer = !withAnswers && lines.some(line => ANSWER_LINE.test(bare(line)))

  return hasNote && hasAnswer
    ? 'Note and Answer'
    : hasNote
      ? 'Note'
      : hasAnswer
        ? 'Answer'
        : undefined
}
const isPane = (line: string) => PANE_LINE.test(bare(line))
const count = (text: string, pattern: RegExp) => (text.match(pattern) ?? []).length

const kindOf = (name: string): Kind | undefined => {
  const lower = name.trim().toLowerCase()

  return lower.startsWith('decision')
    ? 'decision'
    : lower.startsWith('action')
      ? 'action'
      : undefined
}

/**
 * The entries and headings of a queue, read as parse() reads them: a `###` or
 * `##` line inside a fenced block ends nothing. `unclosed` is the line of a
 * fence that is never closed (parse() reads everything after it as inside it).
 */
function scan(lines: string[]): {
  entries: Entry[]
  sections: { kind: Kind; at: number }[]
  headings: number[]
  unclosed: number | undefined
} {
  const entries: Entry[] = []
  const sections: { kind: Kind; at: number }[] = []
  const headings: number[] = []
  let kind: Kind | undefined
  let open: Entry | undefined
  let isFenced = false
  let fenceAt = -1
  const close = (at: number) => {
    if (open) entries.push({ ...open, to: at })
    open = undefined
  }
  lines.forEach((raw, at) => {
    const line = bare(raw).trimEnd()
    if (open && line.trim().startsWith(FENCE)) {
      isFenced = !isFenced
      fenceAt = isFenced ? at : -1

      return
    }
    if (isFenced) return
    const section = /^##\s+(.+)$/.exec(line)
    if (section) {
      close(at)
      headings.push(at)
      kind = kindOf(section[1])
      if (kind) sections.push({ kind, at })

      return
    }
    const title = /^###\s+(?:\[( |x|X)\]\s*)?(.+)$/.exec(line)
    if (title) {
      close(at)
      if (kind)
        open = {
          kind,
          title: title[2].trim(),
          isDone: (title[1] ?? ' ').toLowerCase() === 'x',
          from: at,
          to: at,
        }
    }
  })
  close(lines.length)

  return { entries, sections, headings, unclosed: isFenced ? fenceAt : undefined }
}

/** scan() of a queue file; a queue with a fence that is never closed is refused. */
function scanFile(lines: string[]): ReturnType<typeof scan> {
  const found = scan(lines)
  if (found.unclosed !== undefined)
    throw new Error(
      `the code fence opened at line ${found.unclosed + 1} is never closed: close it by hand first`,
    )

  return found
}

/**
 * The lines left when each range is cut out. A cut that reaches the end of the
 * file also drops the blank lines before it. The file keeps a final line break
 * only if it had one: without one, the last line left has no line end at all.
 */
function cut(lines: string[], ranges: [number, number][]): string[] {
  const isCut = (at: number) => ranges.some(([from, to]) => at >= from && at < to)
  const left = lines.filter((_, at) => !isCut(at))
  if (!ranges.some(([, to]) => to >= lines.length)) return left
  while (left.length > 0 && left[left.length - 1].trim() === '') left.pop()
  if (lines[lines.length - 1] === '') left.push('')
  else if (left.length > 0) left[left.length - 1] = bare(left[left.length - 1])

  return left
}

/**
 * Throws unless every Answer and Note line outside the cut ranges is as it was,
 * the open entries are as expected, and no line end of a CRLF file was broken.
 */
function guard(
  before: string[],
  after: string[],
  cuts: [number, number][],
  openChange: number,
) {
  const expected = before.filter(
    (line, at) =>
      isPane(line) && !cuts.some(([from, to]) => at >= from && at < to),
  )
  const found = after.filter(isPane)
  if (expected.length !== found.length || expected.some((l, i) => l !== found[i]))
    throw new Error('stopped: an Answer or Note line would change')
  const was = before.join('\n')
  const now = after.join('\n')
  if (parse(now).length !== parse(was).length + openChange)
    throw new Error('stopped: the open entries would not be as expected')
  if (
    count(now, /\r(?!\n)/g) > count(was, /\r(?!\n)/g) ||
    (was.includes('\r\n') && count(now, /(?<!\r)\n/g) > count(was, /(?<!\r)\n/g))
  )
    throw new Error('stopped: a line end of the file would be broken')
}

export type Added = { text: string; line: number }

/**
 * The file with one new open entry at the top of the kind's section. The entry
 * must name the session that acts on its answer in a `- Session:` line.
 */
export function add(text: string, kind: Kind, block: string): Added {
  const own = block.replaceAll('\r\n', '\n').replace(/^\n+|\s+$/g, '').split('\n')
  if (!/^###\s+\[ \]\s*\S/.test(own[0]))
    throw new Error('the block must start with "### [ ] Title"')
  if (own.some(line => isPane(line)))
    throw new Error('the block holds an Answer or Note line: only the pane writes those')
  if (own.filter(line => line.trim().startsWith(FENCE)).length % 2 !== 0)
    throw new Error('the block opens a code fence it does not close')
  let isFenced = false
  for (const line of own) {
    if (line.trim().startsWith(FENCE)) isFenced = !isFenced
    else if (!isFenced && /^##\s/.test(line))
      throw new Error('the block must be exactly one entry, with no "##" heading')
  }
  const heading = kind === 'decision' ? '## Decisions' : '## Actions'
  const check = scan([heading, ...own])
  const made = parse([heading, ...own].join('\n'))
  if (check.entries.length !== 1 || made.length !== 1)
    throw new Error('the block must be exactly one entry, with no "##" heading')
  if (answerOf(made[0]) !== undefined || notesOf(made[0]).length > 0)
    throw new Error('the block holds an Answer or Note line: only the pane writes those')

  const lines = text.split('\n')
  const now = scanFile(lines)
  const where = now.sections.filter(section => section.kind === kind)
  if (where.length !== 1)
    throw new Error(`the file needs exactly one ${heading} section, found ${where.length}`)
  if (now.entries.some(one => one.kind === kind && one.title === check.entries[0].title))
    throw new Error(`an entry titled "${check.entries[0].title}" is already in ${heading}`)

  const hasEnd = lines.length > 1 && lines[lines.length - 1] === ''
  if (hasEnd) lines.pop()
  const at = where[0].at
  const stop = now.headings.find(one => one > at) ?? lines.length
  const firstEntry = now.entries.find(one => one.from > at && one.from < stop)?.from ?? stop
  if (lines.slice(at + 1, firstEntry).some(line => line.trim() !== ''))
    throw new Error(
      `${heading} holds text between its heading and its first entry: move it by hand first`,
    )
  if (sessionOf(made[0]) === undefined)
    throw new Error(
      'the block needs a "- Session: <id>" line naming the session that acts on the answer (for a builder\'s park, the manager)',
    )
  if (sessionOf(made[0])?.startsWith('<'))
    throw new Error(
      'the "- Session:" line holds the template placeholder "<id>": put the id of the session that acts on the answer',
    )
  // The pane's own parser decides: an entry that has an Options field the pane
  // cannot read to two options would leave the owner no button (#392).
  const hasOptions = made[0].fields.some(field => field.label.toLowerCase() === 'options')
  if (kind === 'decision' && hasOptions && options(made[0]).length < 2)
    throw new Error(
      fault(made[0]) === 'twice'
        ? 'the "- Options:" line uses a key twice at an option boundary. Give each option its own key, separated with semicolons, as "(a) one; (b) two".'
        : 'the "- Options:" line reads to fewer than two options. Separate the options with semicolons, as "(a) one; (b) two" or "One; Two": a key such as (a) counts only at the start of the line or right after a semicolon, and a full stop or a sub-bullet does not separate options.',
    )

  const eol = lines[0]?.endsWith('\r') ? '\r' : ''
  const added = own.map(line => `${line}${eol}`)
  const next = lines[at + 1]
  let first: number
  let isLast = false
  if (next === undefined) {
    if (!hasEnd) lines[at] = `${lines[at]}${eol}`
    lines.splice(at + 1, 0, eol, ...added)
    first = at + 2
    isLast = true
  } else if (next.trim() === '') {
    isLast = at + 2 >= lines.length
    lines.splice(at + 2, 0, ...added, ...(isLast ? [] : [eol]))
    first = at + 2
  } else {
    lines.splice(at + 1, 0, ...added, eol)
    first = at + 1
  }
  if (isLast && !hasEnd) lines[lines.length - 1] = bare(lines[lines.length - 1])
  if (hasEnd) lines.push('')
  guard(text.split('\n'), lines, [], 1)

  return { text: lines.join('\n'), line: first + 1 }
}

export type Removed = { text: string; line: number; count: number }

/**
 * The file without the one entry of that title (of that kind, when `kind` is
 * given, for a title used in both sections). An entry that holds a Note line
 * is refused unless `withNotes`, and one that holds an Answer line unless
 * `withAnswers`: then those lines leave with it.
 */
export function remove(
  text: string,
  title: string,
  withNotes = false,
  kind?: Kind,
  withAnswers = false,
): Removed {
  const lines = text.split('\n')
  const found = scanFile(lines).entries.filter(
    one => one.title === title.trim() && (kind === undefined || one.kind === kind),
  )
  if (found.length === 0) throw new Error(`no entry is titled "${title}"`)
  if (found.length > 1)
    throw new Error(
      `the title "${title}" is not unique (${found.length} entries): name one with --kind decision or --kind action`,
    )
  const one = found[0]
  const range: [number, number] = [one.from, one.to]
  const held = heldBy(lines.slice(one.from, one.to), withNotes, withAnswers)
  if (held !== undefined) {
    const flags = [
      held !== 'Answer' ? '--with-notes' : '',
      held !== 'Note' ? '--with-answers' : '',
    ].filter(Boolean)
    throw new Error(
      `the entry "${one.title}" holds ${held === 'Note and Answer' ? 'a Note line and an Answer line' : `${held === 'Note' ? 'a Note' : 'an Answer'} line`}: raise it in the chat, or remove it with ${flags.join(' and ')}`,
    )
  }
  const left = cut(lines, [range])
  guard(lines, left, [range], one.isDone ? 0 : -1)

  return { text: left.join('\n'), line: one.from + 1, count: one.to - one.from }
}

export type Pruned = {
  text: string
  removed: string[]
  kept: string[]
  /** Ticked entries left in place, each with the line that holds it. */
  held: { title: string; line: HeldBy }[]
}

/**
 * The file without its ticked Actions, except those whose title holds one of
 * `keep`. A ticked Action that holds a Note line stays unless `withNotes`, and
 * one that holds an Answer line stays unless `withAnswers`.
 */
export function prune(
  text: string,
  keep: string[] = [],
  withNotes = false,
  withAnswers = false,
): Pruned {
  const lines = text.split('\n')
  const ticked = scanFile(lines).entries.filter(
    one => one.kind === 'action' && one.isDone,
  )
  const out: Pruned = { text, removed: [], kept: [], held: [] }
  const ranges: [number, number][] = []
  for (const one of ticked) {
    if (keep.some(word => word !== '' && one.title.includes(word))) {
      out.kept.push(one.title)
    } else {
      const held = heldBy(lines.slice(one.from, one.to), withNotes, withAnswers)
      if (held !== undefined) {
        out.held.push({ title: one.title, line: held })
      } else {
        ranges.push([one.from, one.to])
        out.removed.push(one.title)
      }
    }
  }
  const left = cut(lines, ranges)
  guard(lines, left, ranges, 0)
  out.text = left.join('\n')

  return out
}

/** The three file operations `writeWhole` makes; the command line passes `node:fs`'s. */
export type Disk = {
  write: (path: string, text: string) => void
  rename: (from: string, to: string) => void
  remove: (path: string) => void
}

const reason = (error: unknown) => (error instanceof Error ? error.message : String(error))

/**
 * Replaces the file at `path` whole: the text goes to a temporary file in the
 * same folder, which is then renamed over it. If the write or the rename
 * fails, the old file is as it was, the temporary file is removed, and the
 * error says the queue file was not changed.
 */
export function writeWhole(path: string, text: string, disk: Disk, id: string): void {
  const temp = `${path}.${id}.tmp`
  try {
    disk.write(temp, text)
    disk.rename(temp, path)
  } catch (error) {
    let left = ''
    try {
      disk.remove(temp)
    } catch {
      left = `; the temporary file ${temp} could not be removed`
    }
    throw new Error(`the queue file was not changed: ${reason(error)}${left}`)
  }
}

export type Io = {
  read: (path: string) => string
  write: (path: string, text: string) => void
  print: (line: string) => void
}

export const USAGE = [
  'usage: queue-cli.ts <queue file> <command>',
  '  add decision|action --block-file <file>   one new open entry, at the top of its section',
  '  remove --title <title> [--kind decision|action] [--with-notes] [--with-answers]',
  '                                            one entry; refuses one that holds a Note or Answer line',
  '  prune [--keep <text>]... [--with-notes] [--with-answers]',
  '                                            ticked Actions, keeping titles that hold <text>',
].join('\n')

type Flags = {
  values: Record<string, string[]>
  isNotes: boolean
  isAnswers: boolean
  rest: string[]
}

function flagsOf(args: string[], names: string[]): Flags {
  const out: Flags = { values: {}, isNotes: false, isAnswers: false, rest: [] }
  for (let at = 0; at < args.length; at++) {
    const arg = args[at]
    if (arg === '--with-notes') out.isNotes = true
    else if (arg === '--with-answers') out.isAnswers = true
    else if (names.includes(arg)) {
      const value = args[++at]
      if (value === undefined) throw new Error(`${arg} needs a value`)
      out.values[arg] = [...(out.values[arg] ?? []), value]
    } else if (arg.startsWith('--')) throw new Error(`unknown flag ${arg}`)
    else out.rest.push(arg)
  }

  return out
}

/** Runs one command on a queue file. Returns the exit code; writes only on success. */
export function run(argv: string[], io: Io): number {
  const [file, command, ...args] = argv
  try {
    if (!file || !command) throw new Error(USAGE)
    const text = io.read(file)
    const save = (next: string) => {
      if (io.read(file) !== text)
        throw new Error(
          'the file changed while it was being edited: nothing was written, run the command again',
        )
      io.write(file, next)
    }
    if (command === 'add') {
      const flags = flagsOf(args, ['--block-file'])
      const kind = flags.rest[0]
      const blockFile = flags.values['--block-file']?.[0]
      if ((kind !== 'decision' && kind !== 'action') || flags.rest.length !== 1 || !blockFile)
        throw new Error(USAGE)
      const done = add(text, kind, io.read(blockFile))
      save(done.text)
      io.print(`inserted at line ${done.line}`)
    } else if (command === 'remove') {
      const flags = flagsOf(args, ['--title', '--kind'])
      const title = flags.values['--title']?.[0]
      const kind = flags.values['--kind']?.[0]
      if (!title || flags.rest.length > 0) throw new Error(USAGE)
      if (kind !== undefined && kind !== 'decision' && kind !== 'action') throw new Error(USAGE)
      const done = remove(text, title, flags.isNotes, kind as Kind | undefined, flags.isAnswers)
      save(done.text)
      io.print(`removed ${done.count} lines at ${done.line}`)
    } else if (command === 'prune') {
      const flags = flagsOf(args, ['--keep'])
      if (flags.rest.length > 0) throw new Error(USAGE)
      const done = prune(text, flags.values['--keep'] ?? [], flags.isNotes, flags.isAnswers)
      if (done.text !== text) save(done.text)
      io.print(
        `removed ${done.removed.length} kept ${JSON.stringify(done.kept)} held ${JSON.stringify(done.held)}`,
      )
    } else throw new Error(USAGE)

    return 0
  } catch (error) {
    io.print(`refused: ${error instanceof Error ? error.message : String(error)}`)

    return 1
  }
}
