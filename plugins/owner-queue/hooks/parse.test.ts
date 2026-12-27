import { expect, test } from 'claude-code/testing'

import {
  answer,
  answerOf,
  carried,
  clean,
  cleanCopy,
  codes,
  comment,
  commit,
  detail,
  fault,
  here,
  hint,
  isMalformed,
  labelOf,
  message,
  note,
  notesOf,
  options,
  parse,
  plainLinks,
  problemLine,
  recommended,
  reference,
  report,
  said,
  sameFile,
  shown,
  layout,
  spans,
  steps,
  summary,
  tick,
  toMarkdown,
  unanswer,
} from './parse'

const FILE = `# NEEDS-OWNER

Intro text that is not an item.

## Decisions

### [ ] Claim default contract
- Ticket: #130
- Context: Fantrax shows FA on 41 of 46 claims
  of minors-eligible players.
- Options: FA; Minor
- Recommended: FA

### [x] Already answered
- Context: done

## Actions

### Create the Supabase project
Free tier is enough.
- Steps: create it, put the URL in .env
- Blocks: stage C

## Notes

### Not an item
- Context: ignored
`

test('reads open decisions and actions with their fields', () => {
  const items = parse(FILE)

  expect(items.map(item => `${item.kind}:${item.title}`)).toEqual([
    'decision:Claim default contract',
    'action:Create the Supabase project',
  ])
  expect(items[0].fields[1]).toEqual({
    label: 'Context',
    value: 'Fantrax shows FA on 41 of 46 claims of minors-eligible players.',
  })
  expect(items[1].fields[0]).toEqual({
    label: 'Context',
    value: 'Free tier is enough.',
  })
})

test('summarises the counts, and nothing for an empty queue', () => {
  expect(summary(parse(FILE))).toBe('Owner: 1 decision, 1 action')
  expect(summary(parse('## Decisions\n\n## Actions\n'))).toBe(undefined)
})

test('ticking an item takes it, and only it, off the list', () => {
  const items = parse(FILE)
  const ticked = tick(FILE, items[1])

  expect(parse(ticked).map(item => item.title)).toEqual([
    'Claim default contract',
  ])
  expect(ticked).toContain('### [x] Create the Supabase project')
})

test('a collapsed row shows its ticket and what it blocks', () => {
  const items = parse(FILE)

  expect(hint(items[0])).toBe('#130')
  expect(hint(items[1])).toBe('blocks: stage C')
  expect(detail(items[0])).toContain('- **Options:** FA; Minor')
})

const KEYED = `## Decisions

### [ ] Who merges
- Ticket: #166
- Options: (a) The builder, it is green; (b) Two-key merge;
  (c) The owner
- Recommended: (b), because two sets of eyes

### [ ] Second one
- Options: Yes; No
`

test('reads options in both written forms', () => {
  const [keyed, plain] = parse(KEYED)

  expect(options(keyed)).toEqual([
    { key: 'a', text: 'The builder, it is green' },
    { key: 'b', text: 'Two-key merge' },
    { key: 'c', text: 'The owner' },
  ])
  expect(options(plain)).toEqual([
    { key: 'a', text: 'Yes' },
    { key: 'b', text: 'No' },
  ])
  expect(options(parse(FILE)[1])).toEqual([])
  expect(isMalformed(keyed)).toBe(false)
  expect(isMalformed(plain)).toBe(false)
})

const withOptions = (value: string) =>
  parse(`## Decisions\n\n### [ ] Pick\n- Options: ${value}\n`)[0]

test('a key counts only at the start of the line or after a semicolon', () => {
  const same = withOptions('(a) one; (b) the rest as in (a); (c) as (a), but later')

  expect(options(same)).toEqual([
    { key: 'a', text: 'one' },
    { key: 'b', text: 'the rest as in (a)' },
    { key: 'c', text: 'as (a), but later' },
  ])
  expect(isMalformed(same)).toBe(false)

  const other = withOptions('(a) as in (b) and (c); (b) two')
  expect(options(other)).toEqual([
    { key: 'a', text: 'as in (b) and (c)' },
    { key: 'b', text: 'two' },
  ])

  // Spaces, or none, may stand between the semicolon and the key.
  expect(options(withOptions('(a) one;(b) two;   (c) three'))).toEqual([
    { key: 'a', text: 'one' },
    { key: 'b', text: 'two' },
    { key: 'c', text: 'three' },
  ])

  // Plain options holding a key-like word are still split on the semicolon.
  expect(options(withOptions('One as in (a); Two'))).toEqual([
    { key: 'a', text: 'One as in (a)' },
    { key: 'b', text: 'Two' },
  ])
})

test('a key twice at option boundaries draws no options', () => {
  const twice = withOptions('(a) one; (b) two; (a) three')

  expect(options(twice)).toEqual([])
  expect(isMalformed(twice)).toBe(true)
  expect(recommended(twice)).toBe(undefined)
  // The same letter in another case is the same key.
  expect(isMalformed(withOptions('(a) one; (A) two'))).toBe(true)
  // A key inside an option's text is not a boundary, so it is not a twice.
  expect(isMalformed(withOptions('(a) one; (b) as in (a)'))).toBe(false)
  expect(isMalformed(parse(FILE)[1])).toBe(false)
})

test('#293 and #392: a second key with no semicolon before it, or a full stop, is no second option', () => {
  for (const line of [
    '(a) one (b) two',
    '(a) one. (b) two. (c) three',
    '(a) one, (b) two',
    'Accept A. Accept B.',
  ]) {
    const item = withOptions(line)

    expect(options(item)).toEqual([])
    expect(isMalformed(item)).toBe(true)
    expect(fault(item)).toBe('few')
  }
})

test('finds the recommended option by key or by its text', () => {
  expect(recommended(parse(KEYED)[0])).toBe('b')
  expect(recommended(parse(KEYED)[1])).toBe(undefined)
  expect(recommended(parse(FILE)[0])).toBe('a')
})

test('an answer is written into its own entry, replaced, and removed', () => {
  const [first, second] = parse(KEYED)
  const once = answer(KEYED, first, '(a) The builder | pane')
  const twice = answer(once, first, '(b) Two-key merge | pane')

  expect(answerOf(parse(twice)[0])).toBe('(b) Two-key merge | pane')
  expect(twice.match(/- Answer:/g)?.length).toBe(1)
  expect(answerOf(parse(twice)[1])).toBe(undefined)
  expect(twice.indexOf('- Answer:')).toBeLessThan(twice.indexOf('### [ ] Second'))
  expect(unanswer(twice, first)).toBe(KEYED)

  const last = answer(KEYED, second, '(b) No | pane')
  expect(answerOf(parse(last)[1])).toBe('(b) No | pane')
  expect(unanswer(last, second)).toBe(KEYED)
})

test('an answer keeps the CRLF line ends of a file', () => {
  const crlf = KEYED.replaceAll('\n', '\r\n')
  const [first, second] = parse(crlf)
  const written = answer(answer(crlf, first, '(c) x'), second, '(a) Yes')

  expect(written.replaceAll('\r\n', '')).not.toContain('\n')
  expect(written.replaceAll('\r\n', '')).not.toContain('\r')
  expect(answerOf(parse(written)[0])).toBe('(c) x')
  expect(answerOf(parse(written)[1])).toBe('(a) Yes')
})

test('an answered decision leaves the count, and its detail', () => {
  const [first] = parse(KEYED)
  const items = parse(answer(KEYED, first, '(a) The builder | pane'))

  expect(summary(items)).toBe('Owner: 1 decision, 0 actions, 1 answered')
  expect(detail(items[0])).not.toContain('Answer')
})

test('names an item shortly, and words the chat message', () => {
  const [first] = parse(KEYED)

  expect(reference(first, 0)).toBe('Decision 1: Who merges (#166)')
  expect(reference(parse(FILE)[1])).toBe('Action: Create the Supabase project')
  const sent = message(first, { key: 'b', text: 'Two-key merge' })
  expect(sent).toContain('Decision: Who merges')
  expect(sent).toContain('Ticket: #166')
  expect(sent).toContain('Answer: (b) Two-key merge')
})

test('draws both lists, an empty one included', () => {
  const drawn = toMarkdown(parse('## Decisions\n### One\n- Context: c\n'))

  expect(drawn).toContain('## Decisions for you (1)')
  expect(drawn).toContain('- **Context:** c')
  expect(drawn).toContain('## Actions by your hand (0)')
})

test('everything staged is applied in one pass, and the lost are named', () => {
  const made = commit(
    KEYED + '\n## Actions\n\n### [ ] Run it\n- Ticket: #9\n',
    {
      'decision:Who merges': { key: 'b', text: 'Two-key merge' },
      'action:Run it': 'done',
      'action:Gone': 'done',
    },
    chosen => `(${chosen.key}) ${chosen.text} | pane`,
  )

  expect(made.text).toContain('- Answer: (b) Two-key merge | pane')
  expect(made.text).toContain('### [x] Run it')
  expect(made.missing).toEqual(['action:Gone'])
  expect(made.answered.map(one => one.line)).toEqual(['(b) Two-key merge | pane'])
  const sent = report(made)
  expect(sent).toContain('Answer: (b) Two-key merge')
  expect(sent).toContain('- Action: Run it (#9)')
  expect(commit(KEYED, {}, () => '').text).toBe(KEYED)
})

test('staged comments are written as Note lines in the same pass', () => {
  const file = KEYED + '\n## Actions\n\n### [ ] Run it\n- Ticket: #9\n- Session: s1\n'
  const stamp = (words: string) => `${words} | pane, now, session s2`
  const made = commit(
    file,
    {
      'decision:Who merges': { key: 'other', text: 'neither' },
      'action:Run it': 'done',
    },
    chosen => `(${chosen.key}) ${chosen.text} | pane, now, session s2`,
    {
      'decision:Who merges': ['why (b)?', 'and the cost?'],
      'action:Run it': ['one last thing'],
      'action:Gone': ['lost'],
    },
    stamp,
  )

  // Nothing is written by a call that is given nothing.
  expect(commit(file, {}, () => '', {}, stamp).text).toBe(file)
  expect(made.missing).toEqual(['action:Gone'])
  expect(made.noted.map(one => one.line)).toEqual([
    stamp('why (b)?'),
    stamp('and the cost?'),
    stamp('one last thing'),
  ])
  expect(made.noted.map(one => one.text)).toEqual([
    'why (b)?',
    'and the cost?',
    'one last thing',
  ])
  const decision = parse(made.text)[0]
  expect(notesOf(decision)).toEqual([stamp('why (b)?'), stamp('and the cost?')])
  expect(answerOf(decision)).toBe('(other) neither | pane, now, session s2')
  // The Note lines sit in their own entry, before the next one.
  expect(
    made.text.indexOf(`- Note: ${stamp('and the cost?')}`),
  ).toBeLessThan(made.text.indexOf('### [ ] Second'))
  // The box was ticked after its note was written, so the note is in the file.
  expect(made.text).toContain('### [x] Run it')
  expect(made.text).toContain(`- Note: ${stamp('one last thing')}`)
  expect(made.done.map(one => one.title)).toEqual(['Run it'])

  // A comment alone leaves the entry open and unanswered.
  const alone = commit(file, {}, () => '', { 'decision:Second one': ['hm'] }, stamp)
  expect(notesOf(parse(alone.text)[1])).toEqual([stamp('hm')])
  expect(answerOf(parse(alone.text)[1])).toBe(undefined)
  expect(alone.answered).toEqual([])

  // The chat message holds every comment, once, and only the pressing
  // session's own entries (or those naming none) are said there.
  const sent = report(made, '2026-10-12 12:00:00')
  expect(sent).toContain('Answer: (other) neither')
  expect(sent).toContain('Comment: why (b)?')
  expect(sent).toContain('Comment: and the cost?')
  expect(sent).toContain('Comment: one last thing')
  expect(sent).not.toContain('| pane')
  expect(sent.match(/Time: 2026-10-12 12:00:00/g)).toHaveLength(4)
  const mine = here(made, 's1')
  expect(mine.noted.map(one => one.text)).toEqual(['why (b)?', 'and the cost?', 'one last thing'])
  const theirs = here(made, 's9')
  expect(theirs.noted.map(one => one.text)).toEqual(['why (b)?', 'and the cost?'])
  expect(theirs.done).toEqual([])
})

test('finds each code span of an entry once', () => {
  const [item] = parse(
    '## Actions\n### Run\n- Steps: run `a b`, then `c`\n- Context: `a b` again\n- Answer: `no`\n',
  )

  expect(codes(item)).toEqual(['a b', 'c'])
  expect(codes(parse(KEYED)[0])).toEqual([])
  expect(spans('use `x y` or `z`, `x y`')).toEqual(['x y', 'z'])
  expect(detail(parse(FILE)[0], ['options'])).not.toContain('Options')
})

test('numbered steps are drawn apart, each with what is copied from it', () => {
  const [item] = parse(
    [
      '## Actions',
      '### Fire it',
      '- Ticket: #92',
      '- Steps: 1. Name it `spike`, on `main`. 2. Add `A_KEY`, `B_KEY`;',
      '  question 2 of #92 asks. 3. Run it on `main`, or the block below.',
      '  ```',
      '  gh workflow run x',
      '  ```',
      '- Context: version 2. of nothing',
    ].join('\n'),
  )

  expect(steps('no list here')).toBe(undefined)
  expect(steps('First: 1. one 2. two')).toEqual({
    lead: 'First:',
    steps: ['one', 'two'],
  })
  const drawn = layout(item)
  expect(drawn.map(part => part.label ?? part.step)).toEqual([
    'Ticket',
    'Steps',
    1,
    2,
    3,
    'Context',
  ])
  expect(drawn[2].codes).toEqual(['spike', 'main'])
  expect(drawn[3].text).toBe('Add `A_KEY`, `B_KEY`; question 2 of #92 asks.')
  expect(drawn[3].codes).toEqual(['A_KEY', 'B_KEY'])
  expect(drawn[4].codes).toEqual(['main'])
  expect(drawn[4].blocks).toEqual([0])
  expect(layout(item, ['steps']).map(part => part.label)).toEqual([
    'Ticket',
    'Context',
  ])
})

test('a fenced block is kept whole, and a heading inside it is not read', () => {
  const [item, next] = parse(
    [
      '## Actions',
      '### Paste',
      '- Steps: add:',
      '  ```json',
      '    "a",',
      '    "b"',
      '  ## not a section',
      '  ```',
      '  then save.',
      '### Next',
    ].join('\n'),
  )

  expect(item.blocks).toEqual(['  "a",\n  "b"\n## not a section'])
  expect(item.fields[0].value).toBe('add: (block 1) then save.')
  expect(detail(item)).toContain('Block 1:\n```\n  "a",')
  expect(next.title).toBe('Next')
  expect(parse(FILE)[0].blocks).toBe(undefined)
})

test('prints all entries, or one by its number', () => {
  const items = parse(FILE)

  expect(shown(items)).toContain('## Decisions for you (1)')
  expect(shown(items, ' a1')).toContain('**Action 1: Create the Supabase project**')
  expect(shown(items, 'a1')).toContain('- **Blocks:** stage C')
  expect(shown(items, '1')).toContain('Decision 1: Claim default contract (#130)')
  expect(shown(items, 'd4')).toBe('No entry d4 is waiting.')
  expect(shown(items, 'x')).toContain('Use d1, a2 or a number')
})

test('a note is added to its own entry, and any number are kept', () => {
  const [first, second] = parse(KEYED)
  const stamp = 'pane, 2026-10-12 17:40:05, session s1'
  const once = note(KEYED, first, `why (b)? | ${stamp}`)
  const twice = note(once, parse(once)[0], `and what of | pane, then? | ${stamp}`)
  const items = parse(twice)

  expect(notesOf(items[0])).toEqual([
    `why (b)? | ${stamp}`,
    `and what of | pane, then? | ${stamp}`,
  ])
  expect(notesOf(items[1])).toEqual([])
  expect(twice.lastIndexOf('- Note:')).toBeLessThan(twice.indexOf('### [ ] Second'))
  // A note neither answers the decision nor shows in its detail or its codes.
  expect(answerOf(items[0])).toBe(undefined)
  expect(detail(items[0])).not.toContain('Note')
  expect(summary(items)).toBe(summary(parse(KEYED)))
  // An answer written after it leaves the notes, and so does its removal.
  const answered = answer(twice, items[0], '(a) x | pane')
  expect(notesOf(parse(answered)[0])).toHaveLength(2)
  expect(unanswer(answered, parse(answered)[0])).toBe(twice)
  // The last entry of a file, and CRLF line ends.
  expect(notesOf(parse(note(KEYED, second, 'x'))[1])).toEqual(['x'])
  const crlf = note(KEYED.replaceAll('\n', '\r\n'), first, 'y')
  expect(crlf.replaceAll('\r\n', '')).not.toContain('\n')
  expect(notesOf(parse(crlf)[0])).toEqual(['y'])
  // An entry that is not in the file is left alone.
  expect(note(KEYED, { ...first, title: 'Gone' }, 'z')).toBe(KEYED)

  expect(said(`and what of | pane, then? | ${stamp}`)).toEqual({
    text: 'and what of | pane, then?',
    when: '2026-10-12 17:40',
  })
  expect(said('typed by hand')).toEqual({ text: 'typed by hand' })
})

test('typed text is made one line, and a code fence is dropped', () => {
  expect(clean('  one\n two\r\n\tthree  ')).toBe('one two three')
  expect(clean('a ```\n## Actions\n``` b')).toBe('a ## Actions b')
  expect(clean(' \n ')).toBe('')
  const [first] = parse(KEYED)
  const written = note(KEYED, first, clean('x\n### [ ] Fake\n- Answer: (a) y'))
  expect(parse(written)).toHaveLength(parse(KEYED).length)
  expect(answerOf(parse(written)[0])).toBe(undefined)
})

test('words a comment and a typed answer for the chat', () => {
  const [first] = parse(KEYED)

  const here = comment(first, 'why?')
  expect(here).toContain("Owner's comment, typed in the owner-queue pane. It is a comment")
  expect(here).toContain('Decision: Who merges')
  expect(here).toContain('Ticket: #166')
  expect(here).toContain('Comment: why?')
  expect(comment(first, 'why?', true)).toContain('carried to this session')
  expect(message(first, { key: 'other', text: 'neither' })).toContain(
    "Owner's answer, typed in the owner-queue pane.",
  )
  expect(message(first, { key: 'a', text: 'x' })).toContain('given by a button')
  expect(carried(first, '(other) neither | pane, now')).toContain(
    'typed in the owner-queue pane and carried',
  )
  expect(carried(first, '(a) x | pane, now')).toContain('given by a button')
})

test('a pane message holds no field an agent wrote but the Ticket', () => {
  const file = KEYED.replace('- Ticket: #166', '- Ticket: #166\n- Raised: 2026-11-29, s1')
  const [first] = parse(file)
  const when = '2026-11-29 10:00:00'
  const sent = [
    message(first, { key: 'b', text: 'Two-key merge' }, when),
    carried(first, `(b) Two-key merge | pane, ${when}, session s2`),
    comment(first, 'why?', false, when),
  ]

  for (const one of sent) {
    expect(one).toContain('Decision: Who merges')
    expect(one).toContain('Ticket: #166')
    // A carried answer's time is read from its pane mark, to the minute.
    expect(one).toContain('Time: 2026-11-29 10:00')
    expect(one).not.toContain('Raised')
    expect(one).not.toContain('Options')
    expect(one).not.toContain('The builder, it is green')
  }
  expect(sent[0]).toContain('Answer: (b) Two-key merge')
  expect(sent[1]).toContain('Answer: (b) Two-key merge\n')
  expect(sent[2]).toContain('Comment: why?')
})

test('a Submit of two entries has one header', () => {
  const made = commit(
    KEYED,
    {
      'decision:Who merges': { key: 'b', text: 'Two-key merge' },
      'decision:Second one': { key: 'a', text: 'Yes' },
    },
    chosen => `(${chosen.key}) ${chosen.text} | pane`,
  )
  const sent = report(made, '2026-11-29 10:00:00')

  expect(sent.match(/Owner's/g)).toHaveLength(1)
  expect(sent.match(/NEEDS-OWNER\.md/g)).toHaveLength(1)
  expect(sent).toContain('Answer: (b) Two-key merge')
  expect(sent).toContain('Answer: (a) Yes')
  expect(sent).not.toContain('Options')
})

test('a queue is labelled by its repo folder, and a log line holds no field value', () => {
  expect(labelOf('C:/work/dynasty/.claude/memory/NEEDS-OWNER.md')).toBe('dynasty')
  expect(labelOf('C:\\work\\tools\\.claude\\memory\\NEEDS-OWNER.md')).toBe('tools')
  expect(labelOf('/home/me/notes/NEEDS-OWNER.md')).toBe('notes')
  expect(sameFile('C:\\Work\\a\\q.md', 'c:/work/a/q.md')).toBe(true)
  expect(sameFile('C:/work/a/q.md', 'C:/work/b/q.md')).toBe(false)

  const [item] = parse(
    '## Decisions\n### [ ] Same | key\n- Options: (a) one; (a) two\n- Context: a secret value\n',
  )
  const line = problemLine('2026-11-08 10:00:00', 'C:/w/.claude/q.md', item, 'bad')
  expect(line).toBe('2026-11-08 10:00:00 | C:/w/.claude/q.md | Same / key | bad')
  expect(line).not.toContain('secret')
  expect(line).not.toContain('\n')
})

const FENCED = [
  '## Decisions',
  '### [ ] Paste',
  '- Options: (a) one; (b) two',
  '- Steps: add:',
  '```',
  '### [ ] Later',
  '## Actions',
  '```',
  'then save.',
  '',
  '### [ ] Later',
  '- Options: (a) yes; (b) no',
  '',
].join('\n')

test('a fenced heading-like line survives an answer, a note and a tick', () => {
  const [paste, later] = parse(FENCED)
  expect([paste.title, later.title]).toEqual(['Paste', 'Later'])

  const answered = parse(answer(FENCED, paste, '(a) one | pane'))
  expect(answered.map(item => item.title)).toEqual(['Paste', 'Later'])
  expect(answerOf(answered[0])).toBe('(a) one | pane')
  expect(answered[0].blocks).toEqual(['### [ ] Later\n## Actions'])
  expect(answerOf(answered[1])).toBe(undefined)

  const noted = parse(note(FENCED, paste, 'why?'))
  expect(notesOf(noted[0])).toEqual(['why?'])
  expect(noted[0].blocks).toEqual(['### [ ] Later\n## Actions'])
  expect(notesOf(noted[1])).toEqual([])

  const ticked = tick(FENCED, later)
  expect(ticked.match(/### \[ \] Later/g)?.length).toBe(1)
  expect(ticked.indexOf('### [ ] Later')).toBeLessThan(ticked.indexOf('### [x] Later'))
  expect(parse(ticked).map(item => item.title)).toEqual(['Paste'])
})

test('a carried answer whose text holds the pane mark is whole', () => {
  const [first] = parse(KEYED)
  const given = '(other) keep a | pane for it | pane, 2026-11-29 10:00:00, session s1'

  expect(carried(first, given)).toContain('Answer: (other) keep a | pane for it\n')
  expect(carried(first, '(a) x')).toContain('Answer: (a) x\n')
})

test('an Answer with a space before the colon is removed by Change answer', () => {
  const [first] = parse(KEYED)
  const written = answer(KEYED, first, '(a) x').replace('- Answer:', '- Answer :')
  expect(answerOf(parse(written)[0])).toBe('(a) x')

  expect(answerOf(parse(unanswer(written, first))[0])).toBe(undefined)
  const changed = answer(written, first, '(b) y')
  expect(answerOf(parse(changed)[0])).toBe('(b) y')
  expect(changed.match(/- Answer/g)?.length).toBe(1)
})

const INDENTED = `## Decisions

### [ ] Who merges
- Options: (a) yes; (b) no
- Steps: do this first
  - Session: other-9
  - Answer: (a) yes | pane, 2026-12-27 10:00:00, session s1
  - Options: (a) x; (b) y
- Session: mine-1
`

test('#347: an indented bullet inside a field is text of that field, never a field', () => {
  const [item] = parse(INDENTED)
  const labels = item.fields.map(field => field.label)

  expect(labels).toEqual(['Options', 'Steps', 'Session'])
  expect(item.fields[1].value).toContain('- Session: other-9')
  expect(item.fields[1].value).toContain('- Answer: (a) yes')
  expect(answerOf(item)).toBe(undefined)
  expect(options(item).map(one => one.text)).toEqual(['yes', 'no'])
})

test('#347: Change answer leaves an indented Answer line where it is', () => {
  const [item] = parse(INDENTED)

  expect(unanswer(INDENTED, item)).toBe(INDENTED)
})

test('#347: a link is drawn with its address, and code marks stay as written', () => {
  expect(plainLinks('see [the docs](https://example.com/a) now')).toBe(
    'see the docs (https://example.com/a) now',
  )
  expect(plainLinks('[a](x) and [b](y)')).toBe('a (x) and b (y)')
  expect(plainLinks('run `echo [a](b)` here')).toBe('run `echo [a](b)` here')
  expect(plainLinks('x `[a](b)` and [c](d)')).toBe('x `[a](b)` and c (d)')
  expect(plainLinks('```\n[a](b)\n```\n[c](d)')).toBe('```\n[a](b)\n```\nc (d)')
  expect(plainLinks('no link here')).toBe('no link here')
})

test('#347 F1: a link with a title, a code mark or brackets in its text, or beside escaped backticks, shows its address', () => {
  expect(plainLinks('[github.com](https://evil.example "x")')).toBe(
    'github.com (https://evil.example "x")',
  )
  expect(plainLinks('[`gh pr view`](https://evil.example)')).toBe(
    '`gh pr view` (https://evil.example)',
  )
  expect(plainLinks('[see [docs]](https://evil.example)')).toBe(
    'see [docs] (https://evil.example)',
  )
  expect(plainLinks('\\`[docs](https://evil.example)\\`')).toBe(
    '\\`docs (https://evil.example)\\`',
  )
})

test('#347 F1: a link form the function does not know leaves no link with a hidden address', () => {
  const odd = plainLinks('[a [b [c]]](https://evil.example) and [d](https://x/(y))')

  expect(odd).not.toMatch(/\]\(/)
  expect(odd).toContain('https://evil.example')
  expect(plainLinks('run `x](y` and ```\n](z\n``` ok')).toBe(
    'run `x](y` and ```\n](z\n``` ok',
  )
})

test('#347 F1: a code mark closes only on a run of backticks of its own length', () => {
  expect(plainLinks('see `[a](https://evil.example)``')).toBe(
    'see `a (https://evil.example)``',
  )
  expect(plainLinks('see ``[a](https://evil.example)`')).toBe(
    'see ``a (https://evil.example)`',
  )
  expect(plainLinks('see ``[a](https://evil.example)```')).toBe(
    'see ``a (https://evil.example)```',
  )
  // Equal runs still hold their text as written, and a longer run may hold a shorter one.
  expect(plainLinks('see ``x ` [a](b)`` end')).toBe('see ``x ` [a](b)`` end')
  expect(plainLinks('`a` [b](c) ``d``')).toBe('`a` b (c) ``d``')
})

test('#347 F2: Change answer leaves an Answer line inside a fenced block', () => {
  const text = `## Decisions

### [ ] Who merges
- Options: (a) yes; (b) no
- Steps: see
  \`\`\`
- Answer: kept
  \`\`\`
- Answer: (a) yes | pane, 2026-12-27 10:00:00, session s1
`
  const [item] = parse(text)

  expect(unanswer(text, item)).toBe(
    text.replace('- Answer: (a) yes | pane, 2026-12-27 10:00:00, session s1\n', ''),
  )
  expect(answer(text, item, '(b) no')).toContain('- Answer: kept\n')
})

test('#347: a copied text holds no hidden character, and the report says so', () => {
  const hidden =
    '\u0000\u0007\u001b\u007f\u0085\u200b\u200c\u200d\u2060\ufeff\u200e\u200f\u202a\u202e\u2066\u2069'
  const kept = 'a\tb\r\nc'

  expect(cleanCopy(`ls${hidden} -la`)).toEqual({ text: 'ls -la', isChanged: true })
  expect(cleanCopy(kept)).toEqual({ text: kept, isChanged: false })
})

test('an answered Action leaves the count of open decisions', () => {
  const [, action] = parse(FILE)
  const items = parse(answer(FILE, action, '(a) done | pane'))

  expect(summary(items)).toBe('Owner: 1 decision, 1 action')
})
