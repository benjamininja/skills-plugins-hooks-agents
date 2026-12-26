import { expect, mock, test } from 'claude-code/testing'
import type { On } from 'claude-code/testing'

const FILE = `# NEEDS-OWNER

## Decisions

### [ ] Good one
- Options: (a) One; (b) Two
- Recommended: (b), because

### [ ] No recommendation
- Options: (a) One; (b) Two

### [ ] Names nothing
- Options: (a) One; (b) Two
- Recommended: (z), because

### [ ] Held twice
- Options: (a) One; (b) Two; (a) Again
- Recommended: (b), because

### [ ] Answered
- Options: (a) One; (b) Two
- Recommended: (b), because
- Answer: (a) One | typed by a session

## Actions

### [ ] An action
- Steps: do it
`

const PANE = {
  plugin: 'owner-queue',
  component: 'Pane',
  requestId: 'owner-queue',
  props: {},
} as const

function rig(on: On) {
  const box = { file: FILE, sent: [] as string[] }
  mock.store(on)
  mock.clock(on, { now: Date.UTC(2026, 11, 26, 12, 0, 0) })
  on('fs.read', ($$, e) => {
    if (e.path.endsWith('.git')) throw new Error('a folder')

    return { value: box.file }
  })
  on('fs.write', ($$, e) => {
    box.file = e.text

    return { value: undefined }
  })
  on('process.run', () => ({
    value: { exitCode: 128, stdout: '', stderr: 'not a repository' },
  }))
  on('session.id', () => ({ value: 'session-1' }))
  on('prompt.submit', ($$, e) => {
    box.sent.push(e.text)

    return { text: e.text }
  })
  on('ui.status', () => ({ value: undefined }))
  on('ui.toast', () => ({ value: undefined }))
  on('ui.open', () => ({ value: { isPlaced: true } }))
  on('ui.log', () => ({ value: undefined }))

  return box
}

const GOOD = 'decision:Good one'

test('a closed Decision with a valid recommendation has the button', async ($, on) => {
  rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  expect((await ui.find({ key: `accept:${GOOD}` }))?.text).toBe(
    'Accept recommended (b)',
  )
  await ui.unmount()
})

test('no button without a valid recommendation, malformed, answered or an Action', async ($, on) => {
  rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  for (const id of [
    'decision:No recommendation',
    'decision:Names nothing',
    'decision:Held twice',
    'decision:Answered',
    'action:An action',
  ])
    expect(await ui.find({ key: `accept:${id}` })).toBe(undefined)
  await ui.unmount()
})

test('no button on an open row', async ($, on) => {
  rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.press({ key: `row:${GOOD}` })
  expect(await ui.find({ key: `accept:${GOOD}` })).toBe(undefined)
  await ui.unmount()
})

test('a press stages, writes nothing, and the button goes; Submit writes the option answer', async ($, on) => {
  const box = rig(on)
  await $.command.run({ command: 'owner', args: '' })
  const ui = await $.ui.mount({ ...PANE, surface: 'terminal' })

  await ui.press({ key: `accept:${GOOD}` })
  expect(box.file).toBe(FILE)
  expect(await ui.find({ key: `accept:${GOOD}` })).toBe(undefined)
  expect(await ui.find({ text: /Chosen, not submitted: \(b\) Two/ })).toBeDefined()
  expect((await ui.find({ key: 'submit' }))?.text).toBe('Submit (1)')

  await ui.press({ key: 'submit' })
  const viaAccept = box.file

  // The same entry through its own Choose button.
  box.file = FILE
  await ui.press({ key: 'refresh' })
  await ui.press({ key: `row:${GOOD}` })
  await ui.press({ key: `pick:${GOOD}:b` })
  await ui.press({ key: 'submit' })

  expect(viaAccept).toContain('- Answer: (b) Two | pane, 2026-12-26 ')
  expect(box.file).toBe(viaAccept)
  await ui.unmount()
})
