import type { OwnerSeen } from '../types'

/**
 * The kinds of role session the mod tracks (#351, #354). A role is known by
 * its kind, its project and its state branch, never by a per-project name.
 */
export const KINDS = ['planner', 'manager', 'assistant'] as const

export type Kind = (typeof KINDS)[number]

/** How often a tracked session writes its heartbeat: no more often than this. */
export const HEARTBEAT_MS = 30000

/** A record is stale, and its session stopped, after this many missed heartbeats. */
export const MISSED_BEATS = 3

/** How long a session may sit idle after a turn before it prepares. */
export const IDLE_MS = 45 * 60 * 1000

/** The folders in the mod's own data folder, beside `drafts`. */
export const SESSIONS = 'sessions'
export const REQUESTS = 'requests'
export const START_LINES = 'start-lines'
/** A planner's note that its own clear is done (#563): `restarts/<id>.md`, and `<id>.sent` beside it. */
export const RESTARTS = 'restarts'

export type Trigger = 'idle'

/**
 * One tracked session's own record, `sessions/<id>.json`. That session writes
 * it, except that a later claim of the same role marks it `ended`.
 */
export type SessionRecord = {
  id: string
  /** The kind, as the pane draws it. */
  role: string
  /** The kind, the project (its queue file's path) and the state branch: the role's key. */
  kind?: Kind
  project?: string
  branch?: string
  name: string
  /**
   * `cleared` when a `/clear` ended this id, `ended` when a later claim of the
   * same role took it over; the pane leaves both out.
   */
  state: 'busy' | 'idle' | 'closed' | 'cleared' | 'ended'
  /** When the claim that ended it was made. */
  endedAt?: number
  /** When the last main-loop turn started and ended; 0 before the first. */
  turnStart: number
  turnEnd: number
  /**
   * When the last turn that was not a prep turn started. Only such a turn
   * re-arms the triggers: a prep turn that ends with no prompt (Esc, a
   * denied write, a question back) does not send the instruction again.
   */
  workStart: number
  /** The context tokens the last measurement gave. */
  tokens: number
  /** The last heartbeat. */
  beat: number
  /** The time of the newest prep request this session has taken. */
  ran: number
  /** When each trigger last sent the prep instruction. */
  sent: Partial<Record<Trigger, number>>
  /** The file time of a start line a claim moved here. */
  movedAt?: number
  /** The file time of the chat's own start line when its save was seen (#632). */
  savedAt?: number
  /**
   * The size the idle ask counts growth from: the tokens at the end of the save's
   * turn, or at a later measure before the next turn, and lowered by any measure
   * below it (a compaction). None when the size was not read at the save.
   */
  savedTokens?: number
  /**
   * The app's own id of this session's chat (`local_` and a UUID), from the
   * environment variable `CLAUDE_CODE_HOST_SESSION_ID`; a `/clear` keeps it (#643).
   * Set each time the mod makes or refreshes its own record, and absent when the
   * variable is unset or holds anything else, and in a session started from a
   * chat's shell (`CLAUDE_CODE_CHILD_SESSION` set or not readable, M8 of PR #654),
   * whose inherited id is that chat's. A cleared planner's chat finds its role
   * again by it (`chatRoleOf`, #644).
   */
  chat?: string
}

/** A saved chat is left alone by the idle ask until it has grown by this many tokens (#632). */
export const WAKE_GROWTH = 20000

/**
 * A prep request the pane writes, `requests/<id>.json`. Only the pane writes
 * it. End of Day writes its time alone, as 0.17.0 did; Prepare (0.18.0) adds
 * `why: 'prepare'`, a fixed key and never free text: the mod chooses the words.
 */
export type PrepRequest = { at: number; why?: 'prepare' }

/**
 * The context size at which a card is marked as due to prepare (session-rules,
 * "A role session's clear boundary"). A mark only: nothing is sent at this size
 * (#395), and when a prep is sent by itself does not change.
 */
export const CONTEXT_DUE = 300000

/** The kind a text names: exactly one of the three words, whole. None, or two, is no kind. */
export function kindOf(text: string | undefined): Kind | undefined {
  const found = new Set(
    [...(text ?? '').toLowerCase().matchAll(/[a-z]+/g)]
      .map(one => one[0])
      .filter((word): word is Kind => (KINDS as readonly string[]).includes(word)),
  )

  return found.size === 1 ? [...found][0] : undefined
}

/**
 * The frame a message from another session arrives in, before its own text:
 * the heading and the `cross-session-message` tag, each optional (#443). The
 * engine hands the mod the tag without the heading, and adds the heading only
 * when it writes the transcript's row. Both are matched at the start only, so
 * a text that mentions the tag further on is not framed.
 */
const PEER =
  /^\s*(?:Another Claude session sent a message:\s*)?(?:<cross-session-message[^>]*>\s*)?/i

/**
 * A block of the app's own, from its opening tag to its closing tag: the note
 * on linked sessions (`system-reminder`) and the view note
 * (`artifact-view-context`). The app puts one or more in front of a first
 * prompt, and a start line behind them is still the first words the owner or
 * the sender wrote (#443). Only white space may stand between blocks.
 */
const APP_BLOCK =
  /^\s*<(system-reminder|artifact-view-context)(?:\s[^>]*)?>[\s\S]*?<\/\1\s*>/i

/**
 * The opening tag the app puts around a pasted text (#644), at the start: a start
 * line pasted as the first text is the first words the owner gave. With it, a
 * closing tag at the very end goes too, so it is never read into a branch (M5).
 */
const PASTE = /^\s*<pasted_content(?:\s[^>]*)?>\s*/i
const PASTE_END = /\s*<\/pasted_content\s*>\s*$/i

/** The text with its leading blocks of the app taken off, then a paste's opening tag, then the peer frame. */
function unframed(text: string): string {
  let body = text
  for (;;) {
    const next = body.replace(APP_BLOCK, '')
    if (next === body) break
    body = next
  }

  const pasted = body.replace(PASTE, '')
  if (pasted !== body) body = pasted.replace(PASTE_END, '')

  return body.replace(PEER, '')
}

/**
 * A role's start line, when the text is one: it begins `Act as the` (inside a
 * peer message's frame, or bare, behind any leading blocks of the app) and
 * holds `state branch`, in any letter case. A start line after any other words,
 * or inside a block, is none. The kind is read from the role's words, up to the
 * first ` of ` or full stop; the branch is the name after `state branch`, with
 * or without code marks.
 */
export function startLineOf(
  text: string,
): { kind: Kind | undefined; branch: string | undefined } | undefined {
  // A start line copied from a role file may keep its `> ` quote marks.
  const body = unframed(text).replace(/^[ \t]*>[ \t]?/gm, '').trimStart()
  const begun = /^act as the\s/i.exec(body)
  if (!begun || !/state branch/i.test(body)) return undefined
  const rest = body.slice(begun[0].length)
  const cut = /\sof\s|\./i.exec(rest)
  const words = cut ? rest.slice(0, cut.index) : rest
  const named = /state branch\s*:?\s*(`?)([^\s`]+)\1/i.exec(body)
  const branch = named?.[2].replace(/[.,;:]+$/, '')

  return { kind: kindOf(words), branch: branch || undefined }
}

/** A session id as a file name: anything but letters, digits, `_` and `-` becomes `-`. */
export function fileName(id: string): string {
  return id.replace(/[^A-Za-z0-9_-]/g, '-')
}

/** The record read back from its file's text, or undefined when it is not one. */
export function recordOf(text: string): SessionRecord | undefined {
  try {
    const one = JSON.parse(text) as Partial<SessionRecord>
    if (
      typeof one?.id !== 'string' ||
      typeof one.role !== 'string' ||
      typeof one.beat !== 'number'
    )
      return undefined
    // A chat id is kept only in the app's form; any other value counts as none (F3 of PR #649).
    const { chat, ...rest } = one

    return {
      name: one.role,
      state: 'idle',
      turnStart: 0,
      turnEnd: 0,
      tokens: 0,
      ran: 0,
      sent: {},
      ...rest,
      workStart: one.workStart ?? one.turnStart ?? 0,
      ...(typeof chat === 'string' && noteIdOf(chat) === chat ? { chat } : {}),
    } as SessionRecord
  } catch {
    return undefined
  }
}

/**
 * The three-way answer: a fresh heartbeat is running (busy or idle as
 * written), `closed` is closed, a stale heartbeat with no `closed` is stopped.
 * Undefined for an id a `/clear` or a later claim ended.
 */
export function seenOf(one: SessionRecord, now: number): OwnerSeen | undefined {
  if (one.state === 'cleared' || one.state === 'ended') return undefined
  if (one.state === 'closed') return 'closed'
  if (now - one.beat > MISSED_BEATS * HEARTBEAT_MS) return 'stopped'

  return one.state
}

/** Whether the session is not running: stopped or closed. */
export function isDown(seen: OwnerSeen | undefined): boolean {
  return seen === 'stopped' || seen === 'closed'
}

/**
 * A start line is fresh when its file time is at or after the session's
 * last `turn.start`. An empty or missing file is no start line.
 */
export function isFresh(
  prompt: { mtimeMs: number; size: number } | undefined,
  one: Pick<SessionRecord, 'turnStart'>,
): boolean {
  return prompt !== undefined && prompt.size > 0 && prompt.mtimeMs >= one.turnStart
}

/** A moved start line the session has not written over since the `/clear`. */
export function isUsed(
  prompt: { mtimeMs: number; size: number } | undefined,
  one: Pick<SessionRecord, 'movedAt'>,
): boolean {
  return (
    prompt !== undefined &&
    prompt.size > 0 &&
    one.movedAt !== undefined &&
    prompt.mtimeMs <= one.movedAt
  )
}

/**
 * A start line that answers a prep request and silences the due mark: fresh,
 * and not a moved one the session has not written over. A claim leaves a moved
 * line both fresh and used until that session's next turn (F1 of PR #470's
 * review), and a used line is no start line this session wrote. The idle
 * trigger keeps `isFresh` alone: when a prep is sent by itself is not changed.
 */
export function isFreshOwn(
  prompt: { mtimeMs: number; size: number } | undefined,
  one: Pick<SessionRecord, 'turnStart' | 'movedAt'>,
): boolean {
  return isFresh(prompt, one) && !isUsed(prompt, one)
}

/**
 * Each trigger sends once, until a new turn of work starts after it. The prep
 * turn the instruction itself started does not count (F1 of PR #197's review).
 */
export function isArmed(one: SessionRecord, trigger: Trigger): boolean {
  const at = one.sent[trigger]

  return at === undefined || one.workStart > at
}

/**
 * A chat that has saved and has grown by less than `WAKE_GROWTH` tokens since
 * (#632), at every size. Anything not read leaves it awake, as before: no number
 * at the save and a size not read now. A measure below the kept number lowers
 * it (register.tsx), so a compacted chat sleeps on from its new size.
 */
export function isSleeping(
  one: Pick<SessionRecord, 'tokens' | 'savedTokens'>,
): boolean {
  if (one.savedTokens === undefined || one.savedTokens <= 0) return false
  if (!(one.tokens > 0)) return false

  return one.tokens - one.savedTokens < WAKE_GROWTH
}

/** Whether the idle trigger is due: idle 45 minutes after a turn, armed, and not asleep. */
export function isIdleDue(
  one: SessionRecord,
  now: number,
  isPromptFresh: boolean,
): boolean {
  return (
    one.state === 'idle' &&
    one.turnEnd > 0 &&
    now - one.turnEnd >= IDLE_MS &&
    !isPromptFresh &&
    !isSleeping(one) &&
    isArmed(one, 'idle')
  )
}

/**
 * The prep instruction, naming the session-rules text and the exact file. It
 * names no kind of boundary: that choice is #262's.
 */
export function instruction(why: string, path: string): string {
  return [
    `owner-queue: prepare now (${why}).`,
    `Follow the session-rules skill, "A role session's clear boundary", in order.`,
    `In its last step, write the start line, whole, to ${path}, with your file tool: replace the file, never append.`,
  ].join(' ')
}

/** Why each trigger fired, as the instruction says it. */
export const WHY = {
  idle: () => `idle ${IDLE_MS / 60000} minutes`,
  request: () => 'End of Day, asked by the owner',
  // The prep for a clear: session-rules plans no compact, and one stays on the
  // owner's explicit ask.
  prepare: () => 'Prepare, asked by the owner from the Start lines page: the prep for a clear',
} as const

/** The reason a prep request carries: End of Day's words unless it says `prepare`. */
export function whyOf(asked: Partial<PrepRequest> | undefined): string {
  return asked?.why === 'prepare' ? WHY.prepare() : WHY.request()
}

/** A number with a comma between its thousands, whatever the machine's locale. */
export function thousands(n: number): string {
  return String(Math.round(n)).replace(/\B(?=(\d{3})+(?!\d))/g, ',')
}

/**
 * The name a card is drawn under. A title the app gave stays as it is. With no
 * title the record's name is still its kind, and the bare kind tells nothing:
 * the card shows the project and the state branch (the role's own name when it
 * names no branch), as #455 asks.
 */
export function cardName(
  one: Pick<SessionRecord, 'name' | 'kind' | 'role' | 'branch'>,
  project: string | undefined,
): string {
  const name = one.name.trim()
  if (name !== '' && name.toLowerCase() !== one.kind) return name

  return [project, one.branch ?? one.role].filter(Boolean).join(', ')
}

/**
 * Why a running session is due to prepare, or undefined: 300,000 tokens or
 * more, or idle for `IDLE_MS` after a turn, with no fresh start line. Worked
 * out at each read from the clock, so the card changes once, when it flips.
 * A mark only: `tend` decides when a prep is sent, and that is unchanged.
 */
export function dueOf(
  one: SessionRecord,
  now: number,
  isPromptFresh: boolean,
): 'context' | 'idle' | undefined {
  const seen = seenOf(one, now)
  if (seen === undefined || isDown(seen) || isPromptFresh) return undefined
  if (one.tokens >= CONTEXT_DUE) return 'context'
  if (
    one.state === 'idle' &&
    one.turnEnd > 0 &&
    now - one.turnEnd >= IDLE_MS &&
    !isSleeping(one)
  )
    return 'idle'

  return undefined
}

/**
 * A note is acted on from this age: the app needs a moment to empty the chat.
 * 20 seconds since #644: the line is a nudge for a chat to which nothing comes,
 * and any first message gives the chat its role by the app's id. The old record
 * must still be down.
 */
export const SEND_AFTER_MS = 20000

/** A turn that began less than this after the note, and never ended, is a crossed clear (#627). */
export const CROSSED_MS = 60000

/** A note older than this means nothing for a send. */
export const NOTE_MAX_MS = 30 * 60000

/** The red card comes when a note is older than this and the role still has no running session. */
export const CARD_AFTER_MS = 5 * 60000

/** The red card goes when a note is this old, whatever happened. */
export const CARD_UNTIL_MS = 12 * 60 * 60000

/** The app's id of a chat: `local_` and a UUID, and nothing else. */
const APP_ID = /^local_[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i

/** The id a planner's note holds, or undefined when the note holds anything but one such id. */
export function noteIdOf(text: string): string | undefined {
  const one = text.trim()

  return APP_ID.test(one) ? one : undefined
}

/**
 * The line below the start line the pane sends; the one thing it adds. Nobody is
 * answered (#627). It holds no "state branch", and `startLineOf` takes the kind
 * from the start line's own first words, so the line above is read as it is.
 */
export const SENT_LINE =
  "Sent by the owner-queue pane for this planner's own restart. No reply to the sending chat is expected. A chat that already holds another role, or that has already started from this line, does nothing with it."

/** What the pane sends into a cleared planner's chat: its start line, word for word, and one line. */
export function restartText(startLine: string): string {
  return `${startLine.trimEnd()}\n\n${SENT_LINE}`
}

/** What a planner's note, read with its record and the files around it, comes to. */
export type Restart = {
  /** The chat's app id, as the note holds it: where the line is sent. */
  to: string
  /** When the note was written. */
  since: number
  /** The red card is drawn: the note is 5 minutes to 12 hours old, and the role has no running session. */
  isCard: boolean
  /** The pane may send now: 20 seconds to 30 minutes old (#644), and the planner's own start line is there (its age is not asked, #584). */
  isSend: boolean
  /** Why there is no send, when `isSend` is false (#627, F2 of PR #634). */
  noSend?: string
}

/**
 * Judges a planner's note (#563). The note's file is named for the session it
 * belongs to, so `record` is that session's. `isOtherRunning` says that another
 * record of the same kind, project and branch counts as running. `tidy` is the
 * role running again: the record was ended by a claim, another session of the
 * role runs, or this session runs again under its id with a turn that began
 * after the note (the old conversation resumed). Otherwise a note comes to a card, a send, both, or nothing.
 * Every condition is judged here, so a model's note alone sends nothing: its
 * id must be of one form, it must be as new as the last turn, the record must
 * be a planner's that is not running, and a start line must be there that is
 * this planner's own. Its age is not asked: a start line is a committed
 * constant, so only the note shows that a clear is meant (#584). The id in the note is the app's id of the chat.
 * It is checked for its form alone (ADR-0021, Revision 5, "What is accepted"): the
 * record's `chat` field (#643) is not asked, so a record written before that field
 * still gets its line.
 */
export function restartOf(args: RestartArgs): Restart | 'tidy' | undefined {
  const verdict = restartWhy(args)

  return typeof verdict === 'string' && verdict !== 'tidy' ? undefined : verdict
}

/** What `restartOf` reads. */
export type RestartArgs = {
  note: { text: string; mtimeMs: number }
  record: SessionRecord
  isOtherRunning: boolean
  line: { text: string; mtimeMs: number; size: number } | undefined
  now: number
}

/**
 * A clear that a message crossed (#627): the note is older than the last turn,
 * that turn began less than `CROSSED_MS` after the note, and it never ended
 * (`turnEnd` before `turnStart`). A turn that ended means the app dropped the clear.
 * `turnEnd` must be set: a resume writes it as 0 and keeps `turnStart`, so a 0
 * says nothing of that turn (F1 of PR #634). In the cases of the ticket the turn
 * that wrote the note had ended, so `turnEnd` was set.
 */
export function isCrossed(
  note: { mtimeMs: number },
  record: Pick<SessionRecord, 'turnStart' | 'turnEnd'>,
): boolean {
  return (
    record.turnStart > note.mtimeMs &&
    record.turnStart - note.mtimeMs < CROSSED_MS &&
    record.turnEnd > 0 &&
    record.turnEnd < record.turnStart
  )
}

/**
 * `restartOf`, with the condition that failed named in place of undefined (#627),
 * for the trace a send leaves in its marker. One judgement, so the two never part.
 */
export function restartWhy(args: RestartArgs): Restart | 'tidy' | `no, ${string}` {
  const { note, record, line, now } = args
  if (record.kind !== 'planner') return "no, the record is not a planner's"
  if (record.state === 'ended' || args.isOtherRunning) return 'tidy'
  const seen = seenOf(record, now)
  const isRunning = seen === 'busy' || seen === 'idle'
  if (!isFresh({ mtimeMs: note.mtimeMs, size: note.text.length }, record)) {
    // A clear that a message crossed: while the record still looks running the
    // note stays, neither tidied nor sent; once it is down the note counts (#627).
    if (isCrossed(note, record)) {
      if (isRunning) return 'no, the record still runs after a crossed clear'
    }
    // A message came after the note: the app dropped the clear, and a new turn began.
    // When that session runs now under the same id (the old conversation resumed), the
    // note is old and done with: it is tidied, so that its next own clear starts clean.
    // A fresh note of a session that runs is left alone: its clear has not come yet.
    else return isRunning ? 'tidy' : 'no, the note is older than the last turn'
  }
  const to = noteIdOf(note.text)
  if (to === undefined) return 'no, the note holds no app id alone'
  // A clear that did not happen leaves a running session. `cleared` is no running one.
  if (seen !== undefined && !isDown(seen)) return 'no, the record still runs'
  const age = now - note.mtimeMs
  const isCard = age > CARD_AFTER_MS && age < CARD_UNTIL_MS
  const read = line === undefined ? undefined : startLineOf(line.text)
  const isLine =
    line !== undefined &&
    line.text.trim() !== '' &&
    read?.kind === record.kind &&
    read.branch === record.branch
  const isSend = age >= SEND_AFTER_MS && age <= NOTE_MAX_MS && isLine
  const noSend = isLine
    ? 'the note is not 20 seconds to 30 minutes old'
    : "the planner's own start line is not there"
  if (!isCard && !isSend) return `no, ${noSend}`

  return { to, since: note.mtimeMs, isCard, isSend, ...(isSend ? {} : { noSend }) }
}

/**
 * The record a chat with no role takes its role back from (#644), by the app's
 * own id of the chat, which a clear keeps. Of this project's records with that
 * `chat`, the one with the newest heartbeat; it counts only when it is a
 * planner's, names a branch, is not `ended`, and is also the newest record of
 * that role (kind, project, branch) that no claim has ended, so a chat never
 * takes back a role that another chat has held since. Whether the role runs is
 * the claim's to judge, as for a sent start line.
 */
export function chatRoleOf(
  all: SessionRecord[],
  chat: string,
  isProject: (one: SessionRecord) => boolean,
): SessionRecord | undefined {
  const newest = (some: SessionRecord[]) =>
    some.reduce<SessionRecord | undefined>((best, one) => (best === undefined || one.beat > best.beat ? one : best), undefined)
  const mine = newest(all.filter(one => one.chat === chat && isProject(one)))
  if (mine === undefined || mine.kind !== 'planner' || mine.branch === undefined || mine.state === 'ended')
    return undefined
  const role = newest(
    all.filter(
      one => one.kind === mine.kind && one.branch === mine.branch && one.state !== 'ended' && isProject(one),
    ),
  )

  return role?.id === mine.id ? mine : undefined
}

/**
 * What a chat that took its role back by the app's id is told, once, beside its
 * role line (#644). A fixed text of the mod: no text from a file is in it.
 */
export const CHAT_KNOWN =
  "owner-queue: this chat is the planner's by the app's own id of the chat, and it was cleared. Load the session-rules skill, follow the role's read list, and act on the planner's start line as it is committed in the project's rules file or role file. If this chat's first message is the owner's own, answer it first; any other first message (another session's, a background task's notice, the app's own note) is something that came in, and is dealt with as such. If the owner wants another role in this chat, the owner clears the chat and gives that role's start line as the first text."

/** The word the pane draws for a session's state. */
export function wordOf(seen: OwnerSeen): string {
  return seen === 'busy' ? 'running, busy' : seen === 'idle' ? 'running, idle' : seen
}
