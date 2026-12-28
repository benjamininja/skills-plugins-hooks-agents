export type OwnerField = { label: string; value: string }

export type OwnerItem = {
  kind: 'decision' | 'action'
  title: string
  fields: OwnerField[]
  /** Each fenced block of the entry, whole: one chunk to copy and paste. */
  blocks?: string[]
  /** The queue file the entry was read from; set by the pane, not the parser. */
  queue?: string
}

/**
 * One stretch of an entry's text as the pane draws it: a field's own words,
 * or one numbered step of it (`step`), with what is copied from it.
 */
export type OwnerPart = {
  /** The field's label, on the part that opens the field. */
  label?: string
  /** The step's number, on a numbered step. */
  step?: number
  text: string
  /** Each `code` span of the text, once. */
  codes: string[]
  /** The places, in the entry's blocks, of the blocks the text names. */
  blocks: number[]
}

/** One choice of a decision: its key (`a`) and its text as written. */
export type OwnerOption = { key: string; text: string }

/** One queue the pane reads: the session's own project's, or a listed one. */
export type OwnerQueueFile = {
  /** The path read: absolute for a main checkout and for every listed queue. */
  file: string
  /** The name the group is headed with: the one set for the queue, else its folder's. */
  label: string
  /** False when the file is missing or could not be read. */
  hasFile: boolean
}

export type OwnerQueue = {
  /** False until the queue file has been read once in this session. */
  isLoaded: boolean
  /** False when no queue file, the session's own or a listed one, exists. */
  hasFile: boolean
  /** The entries of every queue read, each carrying its `queue`. */
  items: OwnerItem[]
  /** Every queue the pane reads, the session's own first. */
  queues?: OwnerQueueFile[]
  /** The file read: the main checkout's by absolute path when it was found. */
  file?: string
  /** The ids of answered decisions whose Answer line the pane did not write. */
  foreign?: string[]
  /** By item id, the Note lines of the entry that the pane did not write. */
  unpenned?: Record<string, string[]>
  /** False when the main checkout was not found and the session's copy is read. */
  isMain?: boolean
  /** By item id, the entries sent with Bring to chat and not yet answered. */
  brought?: Record<string, OwnerBrought>
}

/**
 * Where a Bring to chat request stands: `brought` once the session the
 * entry's `Session:` line names has picked it up, `away` until then,
 * `sent` once the planner has picked it up, `held` until then.
 */
export type OwnerBrought = 'brought' | 'away' | 'sent' | 'held'

/**
 * One Bring to chat request, in the store under `bring:<receiving session
 * id>` (or `bring:held`), keyed `<file>|<kind:title>`. It holds no absolute
 * path.
 */
export type OwnerBring = {
  kind: OwnerItem['kind']
  title: string
  /** When the owner pressed, as `YYYY-MM-DD HH:MM`. */
  time: string
  /**
   * The request's own mark: three characters of `a-z` and `0-9`, made at the
   * press and different from the mark of every request in the store. The final
   * question's header is the place, a space and this mark (`d1 k3f`): a
   * place is one that entries take in turn, a mark names one request. A
   * request stored before marks (0.16.0) has none.
   */
  mark?: string
  /** Sent to the session the entry's `Session:` line names, not to the planner. */
  isNamed?: boolean
  /** The entry's place (`d2`) the prompt named, once it was sent. */
  place?: string
  isSent?: boolean
  /** The entry's options as the prompt quoted them, once it was sent. */
  options?: OwnerOption[]
}

export type OwnerBrings = Record<string, OwnerBring>

/**
 * The mod's store, key `planners`: the session registered by
 * `/owner role planner` for each queue, under `<file>|planner`.
 */
export type OwnerPlanners = Record<string, { id: string; at: number }>

/**
 * What the owner has pressed and not yet submitted, by item id: the option
 * chosen for a decision, or `done` for an item marked done.
 */
export type OwnerStaged = Record<string, OwnerOption | 'done'>

/**
 * The comments the owner has typed and not yet submitted, by item id, in the
 * order typed. An entry may hold several, beside a chosen option or a done
 * mark. Each becomes a Note line on Submit, and not before.
 */
export type OwnerComments = Record<string, string[]>

/**
 * The mod's own store (`$.store`), key `answers`: the Answer line the pane
 * wrote for each decision, under `<file>|<kind:title>`. No session writes it.
 */
export type OwnerAnswers = Record<string, string>

/**
 * The mod's own store, key `notes`: the Note lines the pane wrote for each
 * entry, under `<file>|<kind:title>`. Key `noted:<session>` holds, in the
 * same shape, the ones already said in that session's chat.
 */
export type OwnerNotes = Record<string, string[]>

/** A tracked session's state, as the pane draws it. */
export type OwnerSeen = 'busy' | 'idle' | 'stopped' | 'closed'

/** One tracked session, as the Start lines section draws it. */
export type OwnerSession = {
  id: string
  role: string
  /** The title the app gave, or with none the project and the state branch. */
  name: string
  seen: OwnerSeen
  /** The queue file of the session's project; none when the record names none. */
  project?: string
  /** The project's name as its group is headed with. */
  group?: string
  /** The context in tokens; left out when the record has none (not zero). */
  tokens?: number
  /** When the last turn ended, as `YYYY-MM-DD HH:MM`; left out before the first. */
  turnEnd?: string
  /**
   * The last check-in (the heartbeat), to the minute, so the roster changes at
   * most once a minute for each session and not at every read. Several sessions
   * give several redraws a minute.
   */
  checkIn: string
  /** Why it is due to prepare, worked out at the read; a mark only, nothing is sent. */
  due?: 'context' | 'idle'
  /** The start line's file, when it holds text. */
  prompt?: {
    path: string
    /** Its file time, as `YYYY-MM-DD HH:MM`. */
    at: string
    /** Its file time is at or after the last turn start. A used line is fresh too until the next turn. */
    isFresh: boolean
    /** Moved here by a claim and not written over since: no start line this session wrote. */
    isUsed: boolean
  }
}

/** What waits on a session that is not running: answers, Notes and done marks. */
export type OwnerHeld = {
  id: string
  name: string
  seen: OwnerSeen
  lines: string[]
}

/**
 * A planner that cleared its own chat on its own note (#563) and has not
 * started again: the red card, with Copy start line. Read from the files alone.
 */
export type OwnerRestart = {
  /** The note's file name without its ending; the session id, as a file name. */
  id: string
  /** The card's name for the planner, as a session card draws it. */
  name: string
  /** The role's own name, as the card draws it in brackets. */
  role: string
  /** When the note was written, as `YYYY-MM-DD HH:MM`: since when the chat is empty. */
  since: string
}

/** The tracked sessions, what is held for those not running, and any restart that did not take. */
export type OwnerRoster = {
  sessions: OwnerSession[]
  held: OwnerHeld[]
  /** Left out when there is none. */
  restarts?: OwnerRestart[]
}

declare module 'claude-code' {
  interface PluginState {
    'owner-queue': {
      /** The tracked sessions, read from the `sessions` folder at each read. */
      roster: OwnerRoster
      queue: OwnerQueue
      /** The ids (`kind:title`) of the items drawn expanded. */
      open: string[]
      /** True while the pane is on screen; the band's button flips it. */
      shown: boolean
      /** When the queue file was last read, as `HH:MM:SS`. */
      readAt: string
      /** Pressed, not yet submitted; nothing is written before Submit. */
      staged: OwnerStaged
      /** Typed comments, not yet submitted; nothing is written before Submit. */
      comments: OwnerComments
      /** The ids of the items whose comment box is open. */
      writing: string[]
      /** Counts the key presses in a comment box, to redraw what was typed. */
      strokes: number
      /** The project filter: `all`, or a queue file's path. Starts on `all`. */
      filter: string
      /** The page drawn: the queue, or the Start lines. Starts on the queue. */
      page: 'queue' | 'lines'
    }
  }
}
