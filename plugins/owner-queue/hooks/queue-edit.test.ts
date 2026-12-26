import { expect, test } from 'claude-code/testing'

import { parse } from './parse.ts'
import { add, prune, remove, run } from './queue-edit.ts'
import type { Io } from './queue-edit.ts'

const F = '```'

const FILE = `# NEEDS-OWNER

Intro.

## Decisions

### [ ] Open decision
- Ticket: #1
- Options: (a) one; (b) two
- Note: first words | pane, 2026-11-12 08:00, session s1

### [x] Ticked decision
- Context: done
- Answer: (a) one | pane, 2026-11-12 08:01, session s1

### [ ] Answered decision
- Options: (a) one; (b) two
- Answer: (b) two | pane, 2026-11-12 08:02, session s1

## Actions

### [ ] Open action
- Steps: do it

### [x] Done action
- Steps: done

### [x] Done action with a note
- Steps: done
- Note: still wanted | pane, 2026-11-12 08:03, session s1

### [x] Keep me action
- Steps: run
${F}
### [ ] inside a fence
${F}

### [x] Last action
- Steps: end

## Notes

Footer.
`

const SMALL = `## Decisions

### [ ] Old
- Context: x

## Actions

### [ ] A
- Steps: s
`

const BLOCK = `### [ ] New
- Context: y
- Session: s1
`

const paneLines = (text: string) =>
  text.split('\n').filter(line => /^- (?:Answer|Note):/.test(line))

const titles = (text: string) => parse(text).map(item => item.title)

const failure = (fn: () => unknown): string => {
  try {
    fn()
  } catch (error) {
    return error instanceof Error ? error.message : String(error)
  }

  return ''
}

test('add puts one open entry at the top of its section, as the old script did', () => {
  const done = add(SMALL, 'decision', BLOCK)

  expect(done.text).toBe(
    '## Decisions\n\n### [ ] New\n- Context: y\n- Session: s1\n\n### [ ] Old\n- Context: x\n\n' +
      '## Actions\n\n### [ ] A\n- Steps: s\n',
  )
  expect(done.line).toBe(3)
  expect(titles(done.text)).toEqual(['New', 'Old', 'A'])
  expect(parse(done.text)[0].kind).toBe('decision')
  expect(titles(add(SMALL, 'action', '### [ ] B\n- Steps: b\n- Session: s1').text)).toEqual([
    'Old',
    'B',
    'A',
  ])
})

test('add then remove gives the file back, byte for byte', () => {
  const added = add(FILE, 'action', BLOCK).text
  expect(added).not.toBe(FILE)
  expect(remove(added, 'New').text).toBe(FILE)
  const crlf = FILE.replaceAll('\n', '\r\n')
  expect(remove(add(crlf, 'decision', BLOCK).text, 'New').text).toBe(crlf)
})

test('add never changes an Answer or Note line, and keeps CRLF', () => {
  expect(paneLines(add(FILE, 'decision', BLOCK).text)).toEqual(paneLines(FILE))
  const crlf = add(SMALL.replaceAll('\n', '\r\n'), 'action', BLOCK).text
  expect(crlf.replaceAll('\r\n', '')).not.toContain('\n')
  expect(titles(crlf)).toEqual(['Old', 'New', 'A'])
})

test('add reaches a heading with no blank line after it, or none at all', () => {
  const tight = add('## Actions\n### [ ] A\n- Steps: s\n', 'action', BLOCK)
  expect(tight.text).toBe(
    '## Actions\n### [ ] New\n- Context: y\n- Session: s1\n\n### [ ] A\n- Steps: s\n',
  )
  expect(tight.line).toBe(2)
  expect(add('## Actions', 'action', BLOCK).text).toBe(
    '## Actions\n\n### [ ] New\n- Context: y\n- Session: s1',
  )
  expect(add('## Actions\n', 'action', BLOCK).text).toBe(
    '## Actions\n\n### [ ] New\n- Context: y\n- Session: s1\n',
  )
})

test('add refuses a block that is not one plain open entry', () => {
  const bad = (block: string, kind: 'decision' | 'action' = 'decision') =>
    failure(() => add(SMALL, kind, block))

  expect(bad('### New\n- Context: y')).toContain('### [ ] Title')
  expect(bad('### [x] New\n- Context: y')).toContain('### [ ] Title')
  expect(bad('')).toContain('### [ ] Title')
  expect(bad('### [ ] New\n- Answer: (a) x | pane')).toContain('Answer or Note')
  expect(bad('### [ ] New\n- Note: said | pane')).toContain('Answer or Note')
  expect(bad('### [ ] New\n- Context: y\n## Actions')).toContain('exactly one entry')
  expect(bad('### [ ] New\n- Context: y\n\n### [ ] Two\n- Context: z')).toContain(
    'exactly one entry',
  )
  expect(bad(`### [ ] New\n- Steps: x\n${F}\ncode`)).toContain('does not close')
  expect(bad('### [ ] Old\n- Context: y')).toContain('already in')
  expect(failure(() => add('# nothing here\n', 'action', BLOCK))).toContain(
    'exactly one ## Actions',
  )
})

test('add allows a fenced block that holds heading-like lines', () => {
  const block = `### [ ] New\n- Steps: run\n- Session: s1\n${F}\n## Actions\n### [ ] x\n${F}`
  const done = add(SMALL, 'action', block)

  expect(titles(done.text)).toEqual(['Old', 'New', 'A'])
  expect(remove(done.text, 'New').text).toBe(SMALL)
})

test('#349: add refuses a block with no Session line, or an empty one, and writes nothing', () => {
  for (const block of [
    '### [ ] New\n- Context: y',
    '### [ ] New\n- Context: y\n- Session:',
    '### [ ] New\n- Context: y\n- Session:   ',
  ]) {
    expect(failure(() => add(SMALL, 'decision', block))).toContain('- Session: <id>')
    const m = memory({ 'q.md': SMALL, 'b.md': block })
    expect(run(['q.md', 'add', 'action', '--block-file', 'b.md'], m.io)).toBe(1)
    expect(m.out[0]).toContain('- Session: <id>')
    expect(m.writes).toEqual([])
    expect(m.files['q.md']).toBe(SMALL)
  }
  const done = add(SMALL, 'decision', '### [ ] New\n- Context: y\n- Session: abc-123')
  expect(titles(done.text)).toEqual(['New', 'Old', 'A'])
  expect(done.text).toContain('- Session: abc-123\n')
})

test('#374: add refuses a Session value that starts with the template placeholder', () => {
  const block = '### [ ] New\n- Context: y\n- Session: <id>'
  expect(failure(() => add(SMALL, 'decision', block))).toContain('placeholder "<id>"')
})

test('#374: a refused placeholder Session writes nothing', () => {
  const block = '### [ ] New\n- Context: y\n- Session: <id>'
  const m = memory({ 'q.md': SMALL, 'b.md': block })
  expect(run(['q.md', 'add', 'action', '--block-file', 'b.md'], m.io)).toBe(1)
  expect(m.out[0]).toContain('placeholder')
  expect(m.writes).toEqual([])
  expect(m.files['q.md']).toBe(SMALL)
})

const withOptions = (...lines: string[]) =>
  ['### [ ] New', '- Context: y', ...lines, '- Session: s1'].join('\n')

test('#392: add refuses an Options line the pane cannot read, and names the semicolon form', () => {
  const few = [
    // The full-stop form of the ticket, and the form of #293 (no semicolon).
    withOptions('- Options: (a) one. (b) two. (c) three.'),
    withOptions('- Options: (a) one (b) two'),
    withOptions('- Options: Accept A. Accept B.'),
    withOptions('- Options: (a) only one'),
    // Sub-bullets, with a key or a name, and an Options line with nothing in it.
    withOptions('- Options:', '  - (a) one', '  - (b) two'),
    withOptions('- Options:', '  - Option A: one', '  - Option B: two'),
    withOptions('- Options:'),
  ]
  for (const block of few) {
    const said = failure(() => add(SMALL, 'decision', block))
    expect(said).toContain('fewer than two options')
    expect(said).toContain('semicolons')
    expect(said).toContain('"(a) one; (b) two"')
    expect(said).toContain('a full stop or a sub-bullet does not separate options')
    expect(said.startsWith('refused')).toBe(false)
  }
  const twice = failure(() =>
    add(SMALL, 'decision', withOptions('- Options: (a) one; (a) two')),
  )
  expect(twice).toContain('uses a key twice')
  expect(twice).toContain('"(a) one; (b) two"')
})

test('#392: add still takes a readable Options line, no Options line, and any Action', () => {
  for (const block of [
    withOptions('- Options: (a) one; (b) two'),
    withOptions('- Options: One; Two'),
    withOptions('- Options: (a) one, as in (b); (b) two'),
    withOptions(),
  ])
    expect(titles(add(SMALL, 'decision', block).text)).toEqual(['New', 'Old', 'A'])
  // An Action has no options to read: its Options line is not checked.
  expect(
    titles(add(SMALL, 'action', withOptions('- Options: one. two.')).text),
  ).toEqual(['Old', 'New', 'A'])
})

test('#392: the command line prints the refusal once, and writes nothing', () => {
  const m = memory({
    'q.md': SMALL,
    'b.md': withOptions('- Options: (a) one. (b) two.'),
  })
  expect(run(['q.md', 'add', 'decision', '--block-file', 'b.md'], m.io)).toBe(1)
  expect(m.out).toHaveLength(1)
  expect(m.out[0].startsWith('refused: the "- Options:" line reads to fewer')).toBe(true)
  expect(m.out[0]).not.toContain('refused: refused')
  expect(m.writes).toEqual([])
  expect(m.files['q.md']).toBe(SMALL)
})

test('remove takes one entry and nothing around it', () => {
  const done = remove(FILE, 'Open action')

  expect(titles(done.text)).toEqual(['Open decision', 'Answered decision'])
  expect(done.text).not.toContain('Open action')
  expect(done.text).toContain('### [x] Done action\n')
  expect(done.line).toBe(22)
  expect(done.count).toBe(3)
  expect(paneLines(done.text)).toEqual(paneLines(FILE))
})

test('remove refuses an answered entry, names the flag, and takes it with --with-answers', () => {
  const why = failure(() => remove(FILE, 'Answered decision'))

  expect(why).toContain('"Answered decision" holds an Answer line')
  expect(why).toContain('--with-answers')
  expect(why).not.toContain('--with-notes')
  expect(failure(() => remove(FILE, 'Answered decision', true))).toContain('--with-answers')
  const done = remove(FILE, 'Answered decision', false, undefined, true)

  expect(done.text).not.toContain('Answered decision')
  expect(paneLines(done.text)).toEqual(
    paneLines(FILE).filter(line => !line.startsWith('- Answer: (b) two')),
  )
})

test('remove of an entry holding a Note and an Answer needs both flags', () => {
  const both =
    '## Decisions\n\n### [ ] Both\n- Options: (a) one\n- Answer: (a) one | pane\n- Note: more | pane\n'
  const why = failure(() => remove(both, 'Both'))

  expect(why).toContain('a Note line and an Answer line')
  expect(why).toContain('--with-notes and --with-answers')
  expect(failure(() => remove(both, 'Both', true))).toContain('holds an Answer line')
  expect(failure(() => remove(both, 'Both', false, undefined, true))).toContain(
    'holds a Note line',
  )
  expect(remove(both, 'Both', true, undefined, true).text).toBe('## Decisions\n')
})

test('remove refuses an entry that holds a Note, and keeps it unless flagged', () => {
  expect(failure(() => remove(FILE, 'Open decision'))).toContain('holds a Note')
  const flagged = remove(FILE, 'Open decision', true)

  expect(flagged.text).not.toContain('Open decision')
  expect(flagged.text).not.toContain('first words')
  expect(paneLines(flagged.text)).toHaveLength(paneLines(FILE).length - 1)
})

test('remove refuses a missing or repeated title', () => {
  expect(failure(() => remove(FILE, 'Nothing'))).toContain('no entry')
  expect(failure(() => remove(FILE, 'inside a fence'))).toContain('no entry')
  const twice = `${SMALL}\n### [ ] Old\n- Steps: again\n`
  expect(failure(() => remove(twice, 'Old'))).toContain('not unique')
})

test('remove of the last entry leaves a clean end, with or without a final break', () => {
  const two = '## Actions\n\n### [ ] A\n- Steps: a\n\n### [ ] B\n- Steps: b\n'

  expect(remove(two, 'B').text).toBe('## Actions\n\n### [ ] A\n- Steps: a\n')
  expect(remove(two.trimEnd(), 'B').text).toBe('## Actions\n\n### [ ] A\n- Steps: a')
  expect(remove(two, 'A').text).toBe('## Actions\n\n### [ ] B\n- Steps: b\n')
  expect(remove(two.replaceAll('\n', '\r\n'), 'B').text).toBe(
    '## Actions\r\n\r\n### [ ] A\r\n- Steps: a\r\n',
  )
})

test('remove reads a fence as the parser does', () => {
  const done = remove(FILE, 'Keep me action')

  expect(done.text).not.toContain('inside a fence')
  expect(done.text).toContain('### [x] Last action')
  expect(done.count).toBe(6)
})

test('prune takes ticked Actions, keeps the named, and holds the ones with a Note', () => {
  const done = prune(FILE, ['Keep me'])

  expect(done.removed).toEqual(['Done action', 'Last action'])
  expect(done.kept).toEqual(['Keep me action'])
  expect(done.held).toEqual([{ title: 'Done action with a note', line: 'Note' }])
  expect(done.text).toContain('### [x] Done action with a note')
  expect(done.text).toContain('### [x] Keep me action')
  expect(done.text).toContain('### [x] Ticked decision')
  expect(done.text).not.toContain('### [x] Last action')
  expect(done.text).toContain('## Notes\n\nFooter.\n')
  expect(paneLines(done.text)).toEqual(paneLines(FILE))
  expect(titles(done.text)).toEqual(titles(FILE))
})

test('prune with the flag takes the Notes of a ticked Action with it', () => {
  const done = prune(FILE, ['Keep me'], true)

  expect(done.removed).toEqual([
    'Done action',
    'Done action with a note',
    'Last action',
  ])
  expect(done.held).toEqual([])
  expect(done.text).not.toContain('still wanted')
  expect(done.text).toContain('first words')
})

test('prune holds a ticked Action with an Answer unless --with-answers, and names the line', () => {
  const file =
    '## Actions\n\n### [x] Answered\n- Steps: a\n- Answer: (a) go | pane\n\n### [x] Both\n- Steps: b\n- Answer: (a) go | pane\n- Note: n | pane\n\n### [x] Plain\n- Steps: c\n'
  const held = prune(file)

  expect(held.removed).toEqual(['Plain'])
  expect(held.held).toEqual([
    { title: 'Answered', line: 'Answer' },
    { title: 'Both', line: 'Note and Answer' },
  ])
  expect(held.text).toContain('- Answer: (a) go | pane')
  const notes = prune(file, [], true)

  expect(notes.held).toEqual([
    { title: 'Answered', line: 'Answer' },
    { title: 'Both', line: 'Answer' },
  ])
  const answers = prune(file, [], false, true)

  expect(answers.removed).toEqual(['Answered', 'Plain'])
  expect(answers.held).toEqual([{ title: 'Both', line: 'Note' }])
  const all = prune(file, [], true, true)

  expect(all.removed).toEqual(['Answered', 'Both', 'Plain'])
  expect(all.text).toBe('## Actions\n')
})

test('prune lays the file out as it was, and a file with nothing ticked is unchanged', () => {
  const small =
    '## Actions\n\n### [x] A\n- Steps: a\n\n### [ ] B\n- Steps: b\n\n### [x] C\n- Steps: c\n'

  expect(prune(small).text).toBe('## Actions\n\n### [ ] B\n- Steps: b\n')
  expect(prune(SMALL).text).toBe(SMALL)
  expect(prune(small.replaceAll('\n', '\r\n')).text).toBe(
    '## Actions\r\n\r\n### [ ] B\r\n- Steps: b\r\n',
  )
})

const lone = (text: string) => ({
  cr: (text.match(/\r(?!\n)/g) ?? []).length,
  lf: (text.match(/(?<!\r)\n/g) ?? []).length,
})

test('F1: a label with a space or marks around it is still an Answer or Note line', () => {
  for (const line of [
    '- Answer : (a) one',
    '- **Answer** : (a) one',
    '* Answer **: x',
    '- Note : said',
    '- **Note**: said',
  ])
    expect(failure(() => add(SMALL, 'decision', `### [ ] New\n${line}`))).toContain(
      'Answer or Note',
    )
  const spaced = SMALL.replace('- Context: x', '- Context: x\n- Note : by hand')
  expect(failure(() => remove(spaced, 'Old'))).toContain('holds a Note')
  const action = '## Actions\n\n### [x] A\n- Steps: a\n- **Note** : by hand\n'
  expect(prune(action).held).toEqual([{ title: 'A', line: 'Note' }])
  expect(prune(action).text).toBe(action)
})

test('F2: a code fence that is never closed stops every command', () => {
  const stray = `## Actions\n\n### [x] A\n- Steps: a\n${F}\n\n### [ ] B\n- Steps: b\n\n## Decisions\n\n### [ ] D\n- Context: d\n`

  expect(failure(() => remove(stray, 'A'))).toContain('opened at line 5 is never closed')
  expect(failure(() => remove(stray, 'B', true))).toContain('never closed')
  expect(failure(() => prune(stray))).toContain('never closed')
  expect(failure(() => add(stray, 'decision', BLOCK))).toContain('never closed')
  const m = memory({ 'q.md': stray })
  expect(run(['q.md', 'prune'], m.io)).toBe(1)
  expect(m.writes).toEqual([])
})

test('F3: add to a CRLF file that ends on its heading keeps every line end', () => {
  const ended = add('## Actions\r\n', 'action', BLOCK).text
  const mid = add('## Decisions\r\n\r\n## Actions\r\n', 'action', BLOCK).text
  const open = add('## Decisions\r\n\r\n## Actions', 'action', BLOCK).text

  expect(ended).toBe('## Actions\r\n\r\n### [ ] New\r\n- Context: y\r\n- Session: s1\r\n')
  expect(mid).toBe(
    '## Decisions\r\n\r\n## Actions\r\n\r\n### [ ] New\r\n- Context: y\r\n- Session: s1\r\n',
  )
  expect(open).toBe(
    '## Decisions\r\n\r\n## Actions\r\n\r\n### [ ] New\r\n- Context: y\r\n- Session: s1',
  )
  for (const text of [ended, mid, open]) expect(lone(text)).toEqual({ cr: 0, lf: 0 })
  const pruned = prune('## Actions\r\n\r\n### [x] A\r\n- Steps: a\r\n').text
  expect(pruned).toBe('## Actions\r\n')
  expect(add(pruned, 'action', BLOCK).text).toBe(ended)
})

test('F4: removing the last entry of a CRLF file with no final line break leaves no stray CR', () => {
  const two = '## Actions\r\n\r\n### [ ] A\r\n- Steps: a\r\n\r\n### [ ] B\r\n- Steps: b'
  const left = '## Actions\r\n\r\n### [ ] A\r\n- Steps: a'

  expect(remove(two, 'B').text).toBe(left)
  expect(prune(two.replace('### [ ] B', '### [x] B')).text).toBe(left)
  expect(lone(left)).toEqual({ cr: 0, lf: 0 })
})

test('F5: a block with any "##" heading is refused, Decisions and Actions or not', () => {
  const bad = (block: string) => failure(() => add(SMALL, 'action', block))

  expect(bad('### [ ] New\n- Context: y\n## Notes')).toContain('exactly one entry')
  expect(bad('### [ ] New\n- Context: y\n## Decisions')).toContain('exactly one entry')
})

test('F6: add refuses a section that holds text ahead of its first entry', () => {
  const before = '## Actions\n\nSome intro.\n\n### [ ] A\n- Steps: s\n'
  const alone = '## Actions\n\nIntro only.\n'

  expect(failure(() => add(before, 'action', BLOCK))).toContain('between its heading')
  expect(failure(() => add(alone, 'action', BLOCK))).toContain('between its heading')
})

test('F7: a title used in both sections is removed by naming its kind', () => {
  const both =
    '## Decisions\n\n### [ ] Same\n- Context: x\n\n## Actions\n\n### [x] Same\n- Steps: a\n'

  expect(failure(() => remove(both, 'Same'))).toContain('--kind')
  expect(remove(both, 'Same', false, 'action').text).toBe(
    '## Decisions\n\n### [ ] Same\n- Context: x\n\n## Actions\n',
  )
  expect(remove(both, 'Same', false, 'decision').text).toBe(
    '## Decisions\n\n## Actions\n\n### [x] Same\n- Steps: a\n',
  )
})

test('F11: every entry the parser lists is found by title and kind, in LF and CRLF', () => {
  for (const text of [FILE, FILE.replaceAll('\n', '\r\n')])
    for (const item of parse(text))
      expect(remove(text, item.title, true, item.kind, true).count > 0).toBe(true)
})

const memory = (files: Record<string, string>) => {
  const out: string[] = []
  const writes: string[] = []
  const io: Io = {
    read: path => {
      if (!(path in files)) throw new Error(`no file ${path}`)

      return files[path]
    },
    write: (path, text) => {
      files[path] = text
      writes.push(path)
    },
    print: line => out.push(line),
  }

  return { io, out, writes, files }
}

test('the command line adds, removes and prunes, and prints what it did', () => {
  const m = memory({ 'q.md': SMALL, 'b.md': BLOCK })

  expect(run(['q.md', 'add', 'decision', '--block-file', 'b.md'], m.io)).toBe(0)
  expect(m.out).toEqual(['inserted at line 3'])
  expect(titles(m.files['q.md'])).toEqual(['New', 'Old', 'A'])
  expect(run(['q.md', 'remove', '--title', 'New'], m.io)).toBe(0)
  expect(m.files['q.md']).toBe(SMALL)
  expect(m.out[1]).toBe('removed 4 lines at 3')

  const n = memory({ 'q.md': FILE })
  expect(run(['q.md', 'prune', '--keep', 'Keep me', '--keep', 'x'], n.io)).toBe(0)
  expect(n.out[0]).toBe(
    'removed 2 kept ["Keep me action"] held [{"title":"Done action with a note","line":"Note"}]',
  )
  expect(n.writes).toEqual(['q.md'])
})

test('the command line takes --with-answers for remove and prune', () => {
  const m = memory({ 'q.md': FILE })

  expect(run(['q.md', 'remove', '--title', 'Answered decision'], m.io)).toBe(1)
  expect(m.out[0]).toContain('--with-answers')
  expect(m.writes).toEqual([])
  expect(
    run(['q.md', 'remove', '--title', 'Answered decision', '--with-answers'], m.io),
  ).toBe(0)
  expect(m.files['q.md']).not.toContain('Answered decision')

  const p = memory({
    'q.md': '## Actions\n\n### [x] A\n- Steps: a\n- Answer: (a) go | pane\n',
  })

  expect(run(['q.md', 'prune'], p.io)).toBe(0)
  expect(p.out[0]).toBe('removed 0 kept [] held [{"title":"A","line":"Answer"}]')
  expect(p.writes).toEqual([])
  expect(run(['q.md', 'prune', '--with-answers'], p.io)).toBe(0)
  expect(p.out[1]).toBe('removed 1 kept [] held []')
  expect(p.files['q.md']).not.toContain('Answer:')
})

test('the command line refuses without writing, and says why', () => {
  const m = memory({ 'q.md': FILE, 'b.md': '### [ ] X\n- Note: hi', 'ok.md': BLOCK })

  expect(run(['q.md', 'remove', '--title', 'Open decision'], m.io)).toBe(1)
  expect(m.out[0]).toContain('holds a Note line')
  expect(run(['q.md', 'add', 'action', '--block-file', 'b.md'], m.io)).toBe(1)
  expect(run(['q.md', 'add', 'action', '--block-file', 'ok.md', '--force'], m.io)).toBe(1)
  expect(run(['q.md', 'add', 'notes', '--block-file', 'ok.md'], m.io)).toBe(1)
  expect(run(['q.md', 'remove'], m.io)).toBe(1)
  expect(run(['q.md', 'sweep'], m.io)).toBe(1)
  expect(run(['q.md'], m.io)).toBe(1)
  expect(run(['missing.md', 'prune'], m.io)).toBe(1)
  expect(m.out[m.out.length - 1]).toContain('no file missing.md')
  expect(m.writes).toEqual([])
  expect(m.files['q.md']).toBe(FILE)
})

test('F7 and F8: the command line names a kind, and does not write over a file that changed', () => {
  const both =
    '## Decisions\n\n### [ ] Same\n- Context: x\n\n## Actions\n\n### [x] Same\n- Steps: a\n'
  const m = memory({ 'q.md': both })

  expect(run(['q.md', 'remove', '--title', 'Same'], m.io)).toBe(1)
  expect(run(['q.md', 'remove', '--title', 'Same', '--kind', 'both'], m.io)).toBe(1)
  expect(run(['q.md', 'remove', '--title', 'Same', '--kind', 'action'], m.io)).toBe(0)
  expect(m.files['q.md']).toBe('## Decisions\n\n### [ ] Same\n- Context: x\n\n## Actions\n')

  let reads = 0
  const out: string[] = []
  const writes: string[] = []
  const io: Io = {
    read: path => {
      if (path === 'q.md') return ++reads === 1 ? FILE : `${FILE}- Note: late\n`

      return BLOCK
    },
    write: path => writes.push(path),
    print: line => out.push(line),
  }

  expect(run(['q.md', 'add', 'action', '--block-file', 'b.md'], io)).toBe(1)
  expect(out[0]).toContain('changed while it was being edited')
  expect(writes).toEqual([])
})
