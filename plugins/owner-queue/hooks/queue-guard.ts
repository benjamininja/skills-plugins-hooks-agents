import type { EngineInterface } from 'claude-code'

/** How many times a write starts over from the newest text before it gives up. */
export const TRIES = 3

/** What one guarded write came to. */
export type Guarded<T> =
  | { kind: 'written'; result: T }
  /** `make` had nothing to write; the file was read and left as it was. */
  | { kind: 'unchanged'; result: T }
  /** The file could not be read. */
  | { kind: 'missing' }
  /** The file changed under all `TRIES` tries: nothing was written. */
  | { kind: 'busy' }
  /** The write itself rejected. It is not tried again: the file may be part written. */
  | { kind: 'failed'; why: string }

/** The message of anything thrown. */
export const why = (error: unknown): string =>
  error instanceof Error ? error.message : String(error)

/**
 * The one way the mod writes a queue file. It takes the file's version
 * (`$.fs.stat`), reads it, makes the new text from it with `make`, reads it
 * again and writes with `ifVersion` only if that text is the one `make` was
 * given. The engine lets such writes take turns across the sessions that share
 * its configuration directory, so a write that lands between the version and
 * the write is a miss, not an overwrite. A miss starts over from the newest
 * text, `TRIES` times in all. Where `stat` gives no version, the text compare
 * decides alone, as the queue command does.
 *
 * `make` is pure: it runs once for each try and may run again. A `text` of
 * undefined, or the text it was given, writes nothing.
 *
 * What stays open is a plain write by another process (the queue command)
 * between the engine's check and its write.
 */
export async function guarded<T>(
  $: EngineInterface,
  file: string,
  make: (text: string) => { text?: string; result: T },
  around: {
    /** Runs right before each call of `$.fs.write`, with what `make` gave. */
    before?: (result: T) => void
    /** Runs when that write was a miss and the next try starts over. */
    missed?: () => void
  } = {},
): Promise<Guarded<T>> {
  for (let tries = 0; tries < TRIES; tries++) {
    let version: number | undefined
    try {
      version = (await $.fs.stat(file)).version
    } catch {
      version = undefined
    }
    let text: string
    try {
      text = await $.fs.read(file)
    } catch {
      return { kind: 'missing' }
    }
    const made = make(text)
    if (made.text === undefined || made.text === text)
      return { kind: 'unchanged', result: made.result }
    let again: string | undefined
    try {
      again = await $.fs.read(file)
    } catch {
      again = undefined
    }
    if (again !== text) continue
    around.before?.(made.result)
    try {
      if (version === undefined) await $.fs.write(file, made.text)
      else {
        const done = await $.fs.write(file, made.text, { ifVersion: version })
        if (done?.isSet === false) {
          around.missed?.()
          continue
        }
      }
    } catch (error) {
      return { kind: 'failed', why: why(error) }
    }

    return { kind: 'written', result: made.result }
  }

  return { kind: 'busy' }
}
