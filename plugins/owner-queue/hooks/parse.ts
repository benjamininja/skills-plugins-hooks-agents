import type {
  OwnerComments,
  OwnerItem,
  OwnerOption,
  OwnerPart,
  OwnerStaged,
} from '../types'

/**
 * The queue file's format:
 *
 *   ## Decisions            (any heading starting "Decision")
 *   ### [ ] Title           ("[x]" marks it done; a done item is not listed)
 *   - Ticket: #130
 *   - Context: why it is asked, with the evidence
 *   - Options: A; B
 *   - Options: (a) one; (b) two      (the keyed form, also read)
 *   - Recommended: A, because ...
 *   - Blocks: what waits behind it
 *   - Raised: 2026-10-11, session name
 *   - Answer: (a) one | pane, ...    (written by the pane alone)
 *   - Note: a comment | pane, ...    (written by the pane alone; any number)
 *
 *   ## Actions              (any heading starting "Action")
 *   ### [ ] Title
 *   - Steps: what to do by hand
 *   ...
 *
 * A line under a field that is not a new "- Label:" continues that field.
 * Text under a title before any field is its Context.
 */
const FENCE = '```'

export function parse(text: string): OwnerItem[] {
  const items: OwnerItem[] = []
  let kind: OwnerItem['kind'] | undefined
  let item: OwnerItem | undefined
  let isDone = false
  // The lines of a fenced block being read, or undefined outside one.
  let fence: string[] | undefined

  const close = () => {
    if (item && !isDone) items.push(item)
    item = undefined
    isDone = false
    fence = undefined
  }

  for (const raw of text.split(/\r?\n/)) {
    const line = raw.trimEnd()
    if (item && line.trim().startsWith(FENCE)) {
      if (fence === undefined) {
        fence = []
        continue
      }
      const indent = Math.min(
        ...fence
          .filter(one => one.trim() !== '')
          .map(one => one.length - one.trimStart().length),
      )
      const block = fence
        .map(one => one.slice(Number.isFinite(indent) ? indent : 0))
        .join('\n')
      fence = undefined
      if (block.trim() === '') continue
      item.blocks = [...(item.blocks ?? []), block]
      const mark = `(block ${item.blocks.length})`
      const held = item.fields[item.fields.length - 1]
      if (held) held.value = `${held.value} ${mark}`.trim()
      else item.fields.push({ label: 'Context', value: mark })
      continue
    }
    if (fence !== undefined) {
      fence.push(line)
      continue
    }
    const section = /^##\s+(.+)$/.exec(line)
    if (section) {
      close()
      const name = section[1].trim().toLowerCase()
      kind = name.startsWith('decision')
        ? 'decision'
        : name.startsWith('action')
          ? 'action'
          : undefined
      continue
    }
    const title = /^###\s+(?:\[( |x|X)\]\s*)?(.+)$/.exec(line)
    if (title) {
      close()
      if (kind) {
        item = { kind, title: title[2].trim(), fields: [] }
        isDone = (title[1] ?? ' ').toLowerCase() === 'x'
      }
      continue
    }
    if (!item) continue
    const body = line.trim()
    if (body === '') continue
    // A field's bullet stands at the start of its line; an indented one is text (#347).
    const field = /^[-*]\s+\**([A-Za-z][A-Za-z ]{0,24}?)\**:\**\s*(.*)$/.exec(line)
    if (field) {
      item.fields.push({ label: field[1].trim(), value: field[2].trim() })
      continue
    }
    const last = item.fields[item.fields.length - 1]
    if (last) last.value = `${last.value} ${body}`.trim()
    else item.fields.push({ label: 'Context', value: body })
  }
  close()

  return items
}

export function count(items: OwnerItem[], kind: OwnerItem['kind']): number {
  return items.filter(item => item.kind === kind).length
}

/** What still waits on the owner; an answered decision waits on a session. */
export function summary(items: OwnerItem[]): string | undefined {
  const answered = items.filter(
    item => item.kind === 'decision' && answerOf(item) !== undefined,
  ).length
  const decisions = count(items, 'decision') - answered
  const actions = count(items, 'action')
  if (decisions + actions + answered === 0) return undefined
  const plural = (n: number, word: string) => `${n} ${word}${n === 1 ? '' : 's'}`
  const tail = answered > 0 ? `, ${answered} answered` : ''

  return `Owner: ${plural(decisions, 'decision')}, ${plural(actions, 'action')}${tail}`
}

export function idOf(item: OwnerItem): string {
  return `${item.kind}:${item.title}`
}

/** A path with forward slashes and no trailing slash, to compare two by. */
export function slashed(path: string): string {
  return path.replaceAll('\\', '/').replace(/\/+$/, '')
}

/** True when two paths name the same file (case aside, as on Windows). */
export function sameFile(a: string, b: string): boolean {
  return slashed(a).toLowerCase() === slashed(b).toLowerCase()
}

/**
 * The name a queue's group is headed with: the repo folder of
 * `<repo>/.claude/memory/NEEDS-OWNER.md`, else the file's own folder, else
 * the file's name.
 */
export function labelOf(file: string): string {
  const parts = slashed(file).split('/').filter(part => part !== '')
  const at = parts.lastIndexOf('.claude')
  if (at > 0) return parts[at - 1]
  if (parts.length > 1) return parts[parts.length - 2]

  return parts[0] ?? 'this project'
}

/**
 * The `queues` setting as queue files with their names (#185). An item is a
 * path, or `name = path`: the first equals sign parts the two, and only when
 * what follows is an absolute path. A name is 1 to 24 letters, digits, spaces
 * or hyphens; any other name is dropped and the path still counts. A name
 * used twice, in any case, is dropped from both and `isClash` says so.
 */
export function queueSetting(value: unknown): {
  files: { file: string; name?: string }[]
  isClash: boolean
} {
  const list = typeof value === 'string' ? [value] : Array.isArray(value) ? value : []
  const absolute = /^([A-Za-z]:)?\//
  const files: { file: string; name?: string }[] = []
  for (const item of list) {
    if (typeof item !== 'string') continue
    const text = item.trim()
    // A whole path comes first: no allowed name starts like one, so an equals sign inside it is part of it.
    if (absolute.test(slashed(text))) {
      files.push({ file: slashed(text) })
      continue
    }
    const cut = text.indexOf('=')
    const rest = cut > 0 ? slashed(text.slice(cut + 1).trim()) : ''
    if (absolute.test(rest)) {
      const name = text.slice(0, cut).trim()
      files.push(/^[A-Za-z0-9 -]{1,24}$/.test(name) ? { file: rest, name } : { file: rest })
      continue
    }
    const file = slashed(text)
    if (absolute.test(file)) files.push({ file })
  }
  const counts = new Map<string, number>()
  for (const { name } of files)
    if (name !== undefined) counts.set(name.toLowerCase(), (counts.get(name.toLowerCase()) ?? 0) + 1)
  const isClash = [...counts.values()].some(count => count > 1)

  return {
    files: files.map(({ file, name }) =>
      name === undefined || (counts.get(name.toLowerCase()) ?? 0) > 1 ? { file } : { file, name },
    ),
    isClash,
  }
}

/**
 * One line of the problems log: when, the queue file, the entry's title and
 * the kind of problem. No field value of the entry is in it.
 */
export function problemLine(
  at: string,
  file: string,
  item: OwnerItem,
  kind: string,
): string {
  const one = (text: string) => text.replace(/\s+/g, ' ').replaceAll('|', '/').trim()

  return `${at} | ${one(file)} | ${one(item.title)} | ${kind}`
}

/** One line for a collapsed row: its ticket and what it blocks. */
export function hint(item: OwnerItem): string {
  const ticket = pick(item, 'ticket')
  const blocks = pick(item, 'blocks')

  return [ticket, blocks && `blocks: ${blocks}`].filter(Boolean).join(' | ')
}

const pick = (item: OwnerItem, label: string): string | undefined =>
  item.fields.find(field => field.label.toLowerCase() === label)?.value

/** An expanded row's context, as markdown; its answer and notes are drawn apart. */
export function detail(item: OwnerItem, without: string[] = []): string {
  const left = ['answer', 'note', ...without]
  const fields = item.fields.filter(
    field => !left.includes(field.label.toLowerCase()),
  )
  if (fields.length === 0) return '_No context was given._'
  const blocks = (item.blocks ?? []).map(
    (block, at) => `\nBlock ${at + 1}:\n${FENCE}\n${block}\n${FENCE}`,
  )

  return [
    fields.map(field => `- **${field.label}:** ${field.value}`).join('\n'),
    ...blocks,
  ].join('\n')
}

/** A short way to name the item in chat: its place, title and ticket. */
export function reference(item: OwnerItem, at?: number): string {
  const kind = item.kind === 'decision' ? 'Decision' : 'Action'
  const place = at === undefined ? '' : ` ${at + 1}`
  const ticket = pick(item, 'ticket')

  return `${kind}${place}: ${item.title}${ticket ? ` (${ticket})` : ''}`
}

/** The key of an answer the owner typed, not chosen from the options. */
export const OTHER = 'other'

/** How an answer was given: typed (`other`), or by an option's button. */
const how = (key: string) =>
  key === OTHER ? 'typed in' : 'given by a button in'

/**
 * The entry as a chat message names it: its kind and title, and its Ticket.
 * No other field, since an agent wrote them and the message is the owner's.
 */
const named = (item: OwnerItem): string[] => {
  const ticket = pick(item, 'ticket')

  return [
    `${item.kind === 'decision' ? 'Decision' : 'Action'}: ${item.title}`,
    ...(ticket ? [`Ticket: ${ticket}`] : []),
  ]
}

/** An answer's lines, without a header. */
const answered = (item: OwnerItem, chosen: OwnerOption, when?: string) =>
  [...named(item), `Answer: (${chosen.key}) ${chosen.text}`, ...timed(when)]

/** A comment's lines, without a header. */
const commented = (item: OwnerItem, text: string, when?: string) =>
  [...named(item), `Comment: ${text}`, ...timed(when)]

/** The chat message a pressed option sends: the entry and the choice. */
export function message(
  item: OwnerItem,
  chosen: OwnerOption,
  when?: string,
): string {
  return [
    `Owner's answer, ${how(chosen.key)} the owner-queue pane.`,
    ...answered(item, chosen, when),
    `It is recorded as the Answer line of this entry in NEEDS-OWNER.md.`,
  ].join('\n')
}

/** A key counts only at the start of the value or right after a `;`. */
const KEY = /(?:^|;)\s*\(([A-Za-z0-9])\)\s*/g

/**
 * Why an Options line is malformed: a key twice at option boundaries
 * (`twice`), or text that reads to fewer than two options (`few`).
 */
export type Fault = 'twice' | 'few'

/**
 * The choices of a decision and the fault of its Options line, if it has one.
 * A malformed line draws no options rather than a guess.
 */
function choices(item: OwnerItem): { all: OwnerOption[]; fault?: Fault } {
  const value = pick(item, 'options')
  if (!value) return { all: [] }
  const clean = (text: string) => text.trim().replace(/[;,.]+$/, '').trim()
  const atLeastTwo = (all: OwnerOption[]) =>
    all.length < 2 ? { all: [], fault: 'few' as const } : { all }

  const keyed = [...value.matchAll(KEY)]
  if (keyed.length > 0 && keyed[0].index === 0) {
    const keys = keyed.map(match => match[1].toLowerCase())
    if (new Set(keys).size !== keys.length) return { all: [], fault: 'twice' }

    return atLeastTwo(
      keyed
        .map((match, at) => ({
          key: match[1].toLowerCase(),
          text: clean(
            value.slice(
              (match.index ?? 0) + match[0].length,
              keyed[at + 1]?.index ?? value.length,
            ),
          ),
        }))
        .filter(option => option.text !== ''),
    )
  }

  return atLeastTwo(
    value
      .split(';')
      .map(clean)
      .filter(text => text !== '')
      .map((text, at) => ({ key: String.fromCharCode(97 + at), text })),
  )
}

/**
 * The choices of a decision, from its Options field. Written
 * `(a) one; (b) two`, the keys are the letters; written `One; Two`, the
 * keys are a, b, c by place. An `(a)` inside an option's text is text.
 */
export function options(item: OwnerItem): OwnerOption[] {
  return choices(item).all
}

/**
 * True when the Options line is malformed: it names one key twice at option
 * boundaries, or holds text that reads to fewer than two options.
 */
export function isMalformed(item: OwnerItem): boolean {
  return choices(item).fault !== undefined
}

/** Which fault makes the Options line malformed, if any. */
export function fault(item: OwnerItem): Fault | undefined {
  return choices(item).fault
}

/** The key of the option the Recommended field names, if it names one. */
export function recommended(item: OwnerItem): string | undefined {
  const value = pick(item, 'recommended')?.trim()
  if (!value) return undefined
  const all = options(item)
  const keyed = /^\(?([A-Za-z0-9])\)/.exec(value)?.[1].toLowerCase()
  if (keyed && all.some(option => option.key === keyed)) return keyed
  const lower = value.toLowerCase()

  return [...all]
    .sort((one, other) => other.text.length - one.text.length)
    .find(option => lower.startsWith(option.text.toLowerCase()))?.key
}

/** The decision's recorded answer, if it has one. */
export function answerOf(item: OwnerItem): string | undefined {
  return pick(item, 'answer')
}

const ANSWER = /^[-*]\s+\**Answer *\**:/i

/**
 * For each line, true when `parse()` reads it as the file's structure: false
 * for a fence line of an entry and for every line inside its fenced block.
 */
function outsideFences(lines: string[]): boolean[] {
  let kind: OwnerItem['kind'] | undefined
  let isInItem = false
  let isInFence = false

  return lines.map(raw => {
    const line = raw.replace(/\r$/, '').trimEnd()
    if (isInItem && line.trim().startsWith(FENCE)) {
      isInFence = !isInFence

      return false
    }
    if (isInFence) return false
    const section = /^##\s+(.+)$/.exec(line)
    if (section) {
      const name = section[1].trim().toLowerCase()
      kind = name.startsWith('decision')
        ? 'decision'
        : name.startsWith('action')
          ? 'action'
          : undefined
      isInItem = false
    } else if (/^###\s+(?:\[( |x|X)\]\s*)?(.+)$/.test(line)) {
      isInItem = kind !== undefined
    }

    return true
  })
}

/** The first and one-past-last line of the open item's entry, title included. */
function span(lines: string[], item: OwnerItem): [number, number] | undefined {
  const isRead = outsideFences(lines)
  let kind: OwnerItem['kind'] | undefined
  let from = -1
  for (let at = 0; at < lines.length; at++) {
    if (!isRead[at]) continue
    const line = lines[at].replace(/\r$/, '')
    const section = /^##\s+(.+)$/.exec(line)
    const title = /^###\s+(?:\[ \]\s*)?(.+)$/.exec(line)
    if (from >= 0 && (section || /^###\s/.test(line))) return [from, at]
    if (section) {
      const name = section[1].trim().toLowerCase()
      kind = name.startsWith('decision')
        ? 'decision'
        : name.startsWith('action')
          ? 'action'
          : undefined
    } else if (title && kind === item.kind && title[1].trim() === item.title) {
      from = at
    }
  }

  return from >= 0 ? [from, lines.length] : undefined
}

/** The file without the item's Answer line. */
export function unanswer(text: string, item: OwnerItem): string {
  const lines = text.split('\n')
  const found = span(lines, item)
  if (!found) return text
  const [from, to] = found
  const isRead = outsideFences(lines)

  return lines
    .filter((line, at) => at <= from || at >= to || !isRead[at] || !ANSWER.test(line))
    .join('\n')
}

/** The file with `- Answer: <line>` as the last field of the item's entry. */
export function answer(text: string, item: OwnerItem, line: string): string {
  return append(unanswer(text, item), item, `- Answer: ${line}`) ?? text
}

/** The file with `- Note: <line>` added at the end of the item's entry. */
export function note(text: string, item: OwnerItem, line: string): string {
  return append(text, item, `- Note: ${line}`) ?? text
}

/** The file with `row` as the last line of the item's entry, if it is open. */
function append(text: string, item: OwnerItem, row: string): string | undefined {
  const lines = text.split('\n')
  const found = span(lines, item)
  if (!found) return undefined
  let last = found[1] - 1
  while (last > found[0] && lines[last].trim() === '') last--
  const isCrlf = lines[found[0]].endsWith('\r')
  // The file's last line has no line break after it; give it its own first.
  if (last === lines.length - 1 && isCrlf && !lines[last].endsWith('\r'))
    lines[last] = `${lines[last]}\r`
  const closed = last < lines.length - 1
  lines.splice(last + 1, 0, `${row}${isCrlf && closed ? '\r' : ''}`)

  return lines.join('\n')
}

/** Every Note of an entry, in the order written. */
export function notesOf(item: OwnerItem): string[] {
  return item.fields
    .filter(field => field.label.toLowerCase() === 'note')
    .map(field => field.value)
}

/**
 * Typed text made fit for one line of the file: line breaks and runs of
 * blanks become one blank, and a code fence, which would open a block, goes.
 */
export function clean(text: string): string {
  return text.replaceAll(FENCE, '').replace(/\s+/g, ' ').trim()
}

const PANE_MARK = ' | pane, '

/**
 * The line that says when the owner pressed or typed, so a message the
 * session's queue delivers a second time is plain to see.
 */
const timed = (when?: string) => (when ? [`Time: ${when}`] : [])

/** A Note as the pane wrote it: its text and when; else the whole value. */
export function said(value: string): { text: string; when?: string } {
  const cut = value.lastIndexOf(PANE_MARK)
  const when =
    cut < 0
      ? undefined
      : /^\d{4}-\d{2}-\d{2} \d{2}:\d{2}/.exec(
          value.slice(cut + PANE_MARK.length),
        )?.[0]

  return when ? { text: value.slice(0, cut), when } : { text: value }
}

/**
 * The chat message of a comment the owner typed in the pane: said in the
 * pressing session, or (`isCarried`) by the raising session to itself.
 */
export function comment(
  item: OwnerItem,
  text: string,
  isCarried = false,
  when?: string,
  /** Carried by a done mark: the entry does not stay open. */
  isDone = false,
): string {
  return [
    `Owner's comment, typed in the owner-queue pane${
      isCarried ? ' and carried to this session, which raised the entry' : ''
    }. It is a comment, not an answer${isDone ? '.' : ': the entry stays open.'}`,
    ...commented(item, text, when),
    `It is recorded as a Note line of this entry in NEEDS-OWNER.md, which no agent writes, edits or removes.`,
  ].join('\n')
}

/** The file with the item's box ticked, so it is no longer listed. */
export function tick(text: string, item: OwnerItem): string {
  let kind: OwnerItem['kind'] | undefined
  let isTicked = false
  const lines = text.split('\n')
  const isRead = outsideFences(lines)

  return lines
    .map((raw, at) => {
      if (!isRead[at]) return raw
      const line = raw.replace(/\r$/, '')
      const section = /^##\s+(.+)$/.exec(line)
      if (section) {
        const name = section[1].trim().toLowerCase()
        kind = name.startsWith('decision')
          ? 'decision'
          : name.startsWith('action')
            ? 'action'
            : undefined

        return raw
      }
      const title = /^###\s+(?:\[ \]\s*)?(.+)$/.exec(line)
      if (
        isTicked ||
        !title ||
        kind !== item.kind ||
        title[1].trim() !== item.title
      )
        return raw
      isTicked = true

      return `### [x] ${item.title}${raw.endsWith('\r') ? '\r' : ''}`
    })
    .join('\n')
}

/** The whole queue as markdown, for a text answer. */
export function toMarkdown(items: OwnerItem[]): string {
  const part = (kind: OwnerItem['kind'], heading: string, empty: string) => {
    // What waits is numbered as the pane numbers it; answered entries follow, unnumbered.
    const open = waiting(items, kind)
    const mine = [...open, ...items.filter(item => item.kind === kind && !open.includes(item))]
    const lines = [`## ${heading} (${mine.length})`, '']
    if (mine.length === 0) lines.push(`_${empty}_`, '')
    mine.forEach((item, at) => {
      lines.push(at < open.length ? `**${at + 1}. ${item.title}**` : `**${item.title}**`, '')
      for (const field of item.fields) {
        lines.push(`- **${field.label}:** ${field.value}`)
      }
      lines.push('')
    })

    return lines.join('\n')
  }

  return [
    part('decision', 'Decisions for you', 'Nothing to decide.'),
    part('action', 'Actions by your hand', 'Nothing to do by hand.'),
  ].join('\n')
}

/** Each `code` span of the item's fields, once, in the order written. */
export function codes(item: OwnerItem): string[] {
  return spans(
    item.fields
      .filter(field => !['answer', 'note'].includes(field.label.toLowerCase()))
      .map(field => field.value)
      .join('\n'),
  )
}

/** Each `code` span of a text, once, in the order written. */
export function spans(text: string): string[] {
  const found = [...text.matchAll(/`([^`]+)`/g)]
    .map(match => match[1].trim())
    .filter(code => code !== '')

  return [...new Set(found)]
}

/**
 * The numbered steps of a text written `1. one 2. two`: the words before
 * the first number, then each step. Undefined when it holds no such list.
 * Only numbers that count up from 1 are read as steps.
 */
export function steps(
  value: string,
): { lead: string; steps: string[] } | undefined {
  const marks: { at: number; end: number }[] = []
  for (const mark of value.matchAll(/(?:^|\s)(\d+)\.\s+/g))
    if (Number(mark[1]) === marks.length + 1)
      marks.push({ at: mark.index, end: mark.index + mark[0].length })
  if (marks.length < 2) return undefined

  return {
    lead: value.slice(0, marks[0].at).trim(),
    steps: marks.map((mark, n) =>
      value.slice(mark.end, marks[n + 1]?.at ?? value.length).trim(),
    ),
  }
}

/**
 * An entry's context as the pane draws it: each field, a numbered field one
 * part per step, each part with the code spans and blocks copied from it.
 */
export function layout(item: OwnerItem, without: string[] = []): OwnerPart[] {
  const left = ['answer', 'note', ...without]
  const part = (text: string): OwnerPart => ({
    text,
    codes: spans(text),
    blocks: [...text.matchAll(/\(block (\d+)\)/g)]
      .map(mark => Number(mark[1]) - 1)
      .filter(at => at >= 0 && at < (item.blocks ?? []).length),
  })

  return item.fields
    .filter(field => !left.includes(field.label.toLowerCase()))
    .flatMap(field => {
      const list = steps(field.value)
      if (!list) return [{ ...part(field.value), label: field.label }]

      return [
        { ...part(list.lead), label: field.label },
        ...list.steps.map((text, n) => ({ ...part(text), step: n + 1 })),
      ]
    })
}

/**
 * Text with each `[text](address)` written `text (address)`, so a link shows
 * where it leads. A code mark and a fenced block stay as written. A link
 * form this does not know is made no link at all, so none reaches `Markdown`
 * with an address the owner cannot see (#347).
 */
export function plainLinks(text: string): string {
  // Code marks and fences are set aside first; a backslash keeps the next
  // character from opening one.
  const MARK = '\u0001'
  const kept: string[] = []
  const source = text.replaceAll(MARK, '')
  let masked = ''
  for (let at = 0; at < source.length; ) {
    if (source[at] === '\\') {
      masked += source.slice(at, at + 2)
      at += 2
      continue
    }
    if (source[at] === '`') {
      let end = at
      while (source[end] === '`') end++
      const run = source.slice(at, end)
      // A code mark closes only on a run of exactly its own length.
      let close = -1
      for (let from = end; from < source.length; ) {
        const next = source.indexOf('`', from)
        if (next < 0) break
        let stop = next
        while (source[stop] === '`') stop++
        if (stop - next === run.length) {
          close = next
          break
        }
        from = stop
      }
      if (close >= 0) {
        masked += `${MARK}${kept.length}${MARK}`
        kept.push(source.slice(at, close + run.length))
        at = close + run.length
        continue
      }
      masked += run
      at = end
      continue
    }
    masked += source[at]
    at++
  }

  return masked
    .replace(
      /\[((?:[^[\]\n]|\[[^[\]\n]*\])*)\]\(([^)\n]*)\)/g,
      (_all, words: string, address: string) => `${words} (${address.trim()})`,
    )
    .replaceAll('](', '] (')
    .replace(/\u0001(\d+)\u0001/g, (_all, n: string) => kept[Number(n)])
}

// Control characters but LF, CR and tab; zero-width and bidirectional ones (#347).
const HIDDEN =
  // eslint-disable-next-line no-control-regex
  /[\u0000-\u0008\u000b\u000c\u000e-\u001f\u007f-\u009f\u200b-\u200f\u202a-\u202e\u2060\u2066-\u2069\ufeff]/g

/** The text for the clipboard without hidden characters, and whether any went. */
export function cleanCopy(text: string): { text: string; isChanged: boolean } {
  const kept = text.replace(HIDDEN, '')

  return { text: kept, isChanged: kept !== text }
}

/** The items still waiting on the owner, as the pane numbers them. */
export function waiting(items: OwnerItem[], kind: OwnerItem['kind']): OwnerItem[] {
  return items.filter(
    item => item.kind === kind && answerOf(item) === undefined,
  )
}

/**
 * Entries as markdown for the transcript, where the mouse can select them.
 * `which` is empty for all, `d2` or `a1` for one, `2` for the second of each.
 */
export function shown(items: OwnerItem[], which = ''): string {
  const asked = /^([da])?\s*(\d+)$/.exec(which.trim().toLowerCase())
  if (!asked) return which.trim() === '' ? toMarkdown(items) : `No entry "${which.trim()}". Use d1, a2 or a number.`
  const at = Number(asked[2]) - 1
  const kinds: OwnerItem['kind'][] =
    asked[1] === 'd' ? ['decision'] : asked[1] === 'a' ? ['action'] : ['decision', 'action']
  const found = kinds.flatMap(kind => {
    const item = waiting(items, kind)[at]

    return item ? [`**${reference(item, at)}**\n\n${detail(item)}`] : []
  })

  return found.length > 0 ? found.join('\n\n') : `No entry ${which.trim()} is waiting.`
}

export type Committed = {
  text: string
  answered: { item: OwnerItem; chosen: OwnerOption; line: string }[]
  /**
   * The comments written as Note lines: the typed text and the line written.
   * `when` is the time of a comment written by an earlier Submit; the report
   * says that one, not the time of its own Submit.
   */
  noted: { item: OwnerItem; text: string; line: string; when?: string }[]
  done: OwnerItem[]
  /** The ids staged whose entry is no longer open in the file. */
  missing: string[]
  /**
   * The ids whose staged option was not written: at Submit the entry is
   * malformed, no option of it has the staged key, or that option's text
   * changed.
   */
  changed: string[]
}

/**
 * True when a staged option still fits the entry as it stands: the entry is
 * not malformed and one of its options has the key and the text as pressed,
 * white space aside. A typed answer is not a press of an option and always
 * fits.
 */
export function fits(item: OwnerItem, chosen: OwnerOption): boolean {
  if (chosen.key === OTHER) return true
  const flat = (text: string) => text.replace(/\s+/g, ' ').trim()

  return (
    !isMalformed(item) &&
    options(item).some(
      one => one.key === chosen.key && flat(one.text) === flat(chosen.text),
    )
  )
}

/**
 * The file with everything staged applied in one pass: a Note line per staged
 * comment (`mark` words it), an Answer line per chosen option (`line` words
 * it) and a ticked box per item marked done. An entry's notes come first, so
 * a box ticked in the same pass still takes them.
 */
export function commit(
  text: string,
  staged: OwnerStaged,
  line: (chosen: OwnerOption) => string,
  comments: OwnerComments = {},
  mark: (typed: string) => string = typed => typed,
): Committed {
  const out: Committed = {
    text,
    answered: [],
    noted: [],
    done: [],
    missing: [],
    changed: [],
  }
  const ids = [...new Set([...Object.keys(comments), ...Object.keys(staged)])]
  for (const id of ids) {
    const item = parse(out.text).find(one => idOf(one) === id)
    if (!item) {
      out.missing.push(id)
      continue
    }
    let isLost = false
    for (const typed of comments[id] ?? []) {
      const row = mark(typed)
      const next = note(out.text, item, row)
      if (next === out.text) {
        isLost = true
        continue
      }
      out.text = next
      out.noted.push({ item, text: typed, line: row })
    }
    const what = staged[id]
    if (what !== undefined && what !== 'done' && !fits(item, what))
      out.changed.push(id)
    else if (what !== undefined) {
      const next =
        what === 'done' ? tick(out.text, item) : answer(out.text, item, line(what))
      if (next === out.text) isLost = true
      else {
        out.text = next
        if (what === 'done') out.done.push(item)
        else out.answered.push({ item, chosen: what, line: line(what) })
      }
    }
    if (isLost) out.missing.push(id)
  }

  return out
}

/** The id of the session an entry's answer goes back to, if it names one. */
export function sessionOf(item: OwnerItem): string | undefined {
  return pick(item, 'session')?.trim().split(/\s+/)[0] || undefined
}

/**
 * The part of a Submit that is said in the pressing session's own chat: the
 * entries that name it, or name no session. The rest wait for their raiser.
 */
export function here(done: Committed, mine: string | undefined): Committed {
  const isHere = (item: OwnerItem) =>
    sessionOf(item) === undefined || sessionOf(item) === mine

  return {
    ...done,
    answered: done.answered.filter(one => isHere(one.item)),
    noted: done.noted.filter(one => isHere(one.item)),
    done: done.done.filter(isHere),
  }
}

/**
 * The chat message the raising session gives itself when one of its entries
 * was answered in another session's pane. `given` is the Answer line.
 */
export function carried(item: OwnerItem, given: string): string {
  // The pane's own mark is the last; the answer's text may hold one too.
  const cut = given.lastIndexOf(' | pane')

  return [
    `Owner's answer, ${how(
      given.startsWith(`(${OTHER})`) ? OTHER : '',
    )} the owner-queue pane and carried to this session, which raised the entry.`,
    ...named(item),
    `Answer: ${cut < 0 ? given : given.slice(0, cut)}`,
    ...timed(said(given).when),
    `It is recorded as the Answer line of this entry in NEEDS-OWNER.md.`,
  ].join('\n')
}

/**
 * What a done mark leaves for the raising session: the entry and when it was
 * marked done, then each Note line of it that session has not heard, in the
 * words of a carried comment. With no such line it is the plain mark.
 */
export function doneLine(item: OwnerItem, stamp: string, unheard: string[] = []): string {
  return [
    `${reference(item)}, marked done ${stamp}`,
    ...unheard.map(line => {
      const { text, when } = said(line)

      return comment(item, text, true, when, true)
    }),
  ].join('\n')
}

/** The same, for entries of the raising session that were marked done. */
export function carriedDone(names: string[]): string {
  return [
    'Marked done by the owner in the owner-queue pane, carried to this session, which raised them:',
    ...names.map(name => `- ${name.replaceAll('\n', '\n  ')}`),
  ].join('\n')
}

/**
 * The one chat message a Submit sends: one header, then every answer, every
 * comment, every item marked done.
 */
export function report(done: Committed, when?: string): string {
  return [
    `Owner's Submit in the owner-queue pane${when ? `, ${when}` : ''}. ` +
      'An answer is recorded as the Answer line of its entry in NEEDS-OWNER.md. ' +
      'A comment is recorded as a Note line, which no agent writes, edits or removes; ' +
      'it is not an answer, and its entry stays open unless it stands under Marked done below.',
    ...done.answered.map(({ item, chosen }) =>
      answered(item, chosen, when).join('\n'),
    ),
    ...done.noted.map(({ item, text, when: earlier }) =>
      commented(item, text, earlier ?? when).join('\n'),
    ),
    ...(done.done.length > 0
      ? [
          [
            'Marked done:',
            ...done.done.map(item => `- ${reference(item)}`),
          ].join('\n'),
        ]
      : []),
  ].join('\n\n')
}
