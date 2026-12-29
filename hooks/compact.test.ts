import type { On } from 'claude-code'
import { type Engine, expect, mock, test } from 'claude-code/testing'

// Stands for the engine: context size, tool answers, compaction and prompts.
function engine(on: On, tokens: number, isRefused = false) {
  const seen = { tokens, compacted: 0, prompts: [] as string[], clock: mock.clock(on) }
  on('session.usage', () => ({ value: { startedAt: 0, context: { tokens: seen.tokens, window: 1_000_000 }, rateLimits: [], cost: { usd: 0 } } }))
  on('tool.call', (_, e) =>
    // a comment `# context limit: N` stands for the limit in the ledger, which `ka.py ledger` prints
    // OPEN=1 stands for a ledger with unresolved findings; what follows in the line hides its exit code
    e.tool === 'Bash' && e.command.endsWith('; false')
      ? { result: {}, isError: true }
      : { result: { stdout: e.tool === 'Bash' && /ka\.py.* (final|schluss)( |$)/.test(e.command) && !e.command.includes('OPEN=1') ? 'findings: 2\nRUN CLOSED\n' : `findings: 2\n${/context limit: \d+/.exec(e.tool === 'Bash' ? e.command : '')?.[0] ?? ''}\n` } })
  on('turn.complete', (_, e) => ({ text: e.answer }))
  on('turn.start', (_, e) => ({ turnId: e.turnId }))
  on('ui.log', () => ({ value: undefined }))
  on('command.run', (_, e) => {
    if (isRefused) throw new Error('refused')
    expect(e.command).toBe('compact')
    seen.compacted += 1
    return { text: 'Compacted' }
  })
  on('prompt.submit', (_, e) => {
    seen.prompts.push(e.text)
    return { text: e.text }
  })
  return seen
}

const run = ($: Engine, command: string) => $.tool.call({ tool: 'Bash', command })
const start = ($: Engine) => $.turn.start({ text: 'hi', turnId: 't' })
const end = ($: Engine, reason: 'answer' | 'aborted' = 'answer') =>
  $.turn.complete({ answer: 'ok', durationMs: 1, isAborted: reason === 'aborted', turnId: 't', reason })
const MEASURE = 'python3 /x/scripts/ka.py context'
const LEDGER = 'python3 /x/scripts/ka.py ledger run.md'

test('stopped by the user: later work in the chat is no audit until the ledger is used again', async ($, on) => {
  const seen = engine(on, 50_000)
  await start($)
  await run($, LEDGER)
  await end($, 'aborted')
  seen.tokens = 160_000
  expect((await run($, 'npm test')).context).toBeUndefined()
  await end($)
  await seen.clock.advance(1000)
  expect(seen.compacted + seen.prompts.length).toBe(0)
  expect((await run($, LEDGER)).context?.length).toBe(1)
})

test('measuring after the final ledger does not switch the audit on again', async ($, on) => {
  const seen = engine(on, 50_000)
  await run($, LEDGER)
  await run($, `${LEDGER} final`)
  await run($, MEASURE)
  seen.tokens = 160_000
  expect((await run($, 'npm test')).context).toBeUndefined()
})

test('already compacted in the same turn: no second compaction, the run continues with a new floor', async ($, on) => {
  const seen = engine(on, 160_000)
  expect((await run($, LEDGER)).context?.length).toBe(1)
  seen.tokens = 140_000
  await run($, 'ls')
  await end($)
  await seen.clock.advance(1000)
  expect(seen.compacted).toBe(0)
  expect(seen.prompts.length).toBe(1)
  // floor 140,000: the next one is due at 160,000
  await run($, 'ls')
  seen.tokens = 159_000
  expect((await run($, 'ls')).context).toBeUndefined()
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('over the limit: one note, compaction after the turn, the run continues', async ($, on) => {
  const seen = engine(on, 160_000)
  expect((await run($, LEDGER)).context?.length).toBe(1)
  expect((await run($, 'ls')).context).toBeUndefined()
  await end($)
  await seen.clock.advance(1000)
  expect(seen.compacted).toBe(1)
  expect(seen.prompts.length).toBe(1)
  // 100,000 left after compaction: the next one is due at 150,000 again
  seen.tokens = 100_000
  await run($, 'ls')
  seen.tokens = 149_000
  expect((await run($, 'ls')).context).toBeUndefined()
  seen.tokens = 150_000
  expect((await run($, 'ls')).context?.length).toBe(1)
  await end($)
  await seen.clock.advance(1000)
  // 145,000 left: 150,000 would fire all the time, so 165,000
  seen.tokens = 145_000
  await run($, 'ls')
  seen.tokens = 164_000
  expect((await run($, 'ls')).context).toBeUndefined()
  seen.tokens = 165_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('a failed final ledger does not switch the audit on, and leaves a running one on', async ($, on) => {
  const seen = engine(on, 160_000)
  expect((await run($, `${LEDGER} final; false`)).context).toBeUndefined()
  expect((await run($, 'ls')).context).toBeUndefined()
  seen.tokens = 50_000
  await run($, LEDGER)
  await run($, `${LEDGER} final; false`)
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('script path in a variable: switched on and off all the same', async ($, on) => {
  const seen = engine(on, 160_000)
  expect((await run($, 'grep ledger /x/scripts/ka.py')).context).toBeUndefined()
  expect((await run($, 'K=/x/scripts/ka.py; python3 "$K" ledger run.md | head')).context?.length).toBe(1)
  await run($, 'K=/x/scripts/ka.py; python3 ${K} ledger run.md final')
  await end($)
  await seen.clock.advance(1000)
  expect(seen.compacted).toBe(0)
})

test('an entry that never started a turn (a spoken line) switches nothing off', async ($, on) => {
  const seen = engine(on, 50_000)
  await run($, LEDGER)
  await end($, 'aborted')
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('no audit, a finished audit or a small chat: nothing happens', async ($, on) => {
  const seen = engine(on, 900_000)
  expect((await run($, 'ls')).context).toBeUndefined()
  seen.tokens = 100_000
  expect((await run($, LEDGER)).context).toBeUndefined()
  await run($, 'python3 /x/scripts/ka.py laufbuch lauf.md schluss')
  seen.tokens = 900_000
  expect((await run($, 'ls')).context).toBeUndefined()
  await end($)
  await seen.clock.advance(1000)
  expect(seen.compacted).toBe(0)
})

test('stopped by the user: no compaction, no restart', async ($, on) => {
  const seen = engine(on, 160_000)
  await start($)
  await run($, LEDGER)
  await end($, 'aborted')
  await seen.clock.advance(1000)
  expect(seen.compacted + seen.prompts.length).toBe(0)
})

test('compaction fails: the run continues, says so, and gives up after two tries', async ($, on) => {
  const seen = engine(on, 160_000, true)
  for (let i = 0; i < 4; i += 1) {
    await run($, LEDGER)
    await end($)
    await seen.clock.advance(1000)
  }
  expect(seen.compacted).toBe(0)
  expect(seen.prompts.length).toBe(2)
  expect(seen.prompts[0]).toContain('did not run')
})

test('final hidden by a pipe or a later command: open findings leave the audit on, a closed run ends it', async ($, on) => {
  const seen = engine(on, 50_000)
  await run($, LEDGER)
  for (const command of [`OPEN=1 ${LEDGER} final | tail -5`, `OPEN=1 ${LEDGER} final; echo $?`]) await run($, command)
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
  await end($)
  await seen.clock.advance(1000)
  seen.tokens = 100_000
  await run($, `${LEDGER} final | tail -5`)
  seen.tokens = 160_000
  expect((await run($, 'ls')).context).toBeUndefined()
})

test('a failed final ledger behind a pipe does not switch the audit on', async ($, on) => {
  engine(on, 160_000)
  for (const command of [`${LEDGER} final 2>&1 | tail -5`, 'python3 /x/ka.py ledger $(echo run.md) final', 'python3 /x/ka.py ledger "$(ls run*.md)" "final"'])
    expect((await run($, `OPEN=1 ${command}`)).context).toBeUndefined()
})

test('the word final in another command ends nothing', async ($, on) => {
  const seen = engine(on, 50_000)
  await run($, LEDGER)
  await run($, `OPEN=1 ${LEDGER}; git commit -m "wave 2 final"`)
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('text about the script or a prepass alone is no audit', async ($, on) => {
  engine(on, 160_000)
  for (const command of [
    'grep -rn "ka.py ledger" README.md',
    'grep -rn "python3 ka.py ledger" README.md',
    "rg 'ka.py ledger' .",
    'python3 /x/ka.py prepass', // a look at the hot spots, no run yet
    'python3 /x/ka.py vorlauf',
    'git commit -m "ka.py ledger counts"',
    'echo ka.py ledger',
    "ls # don't run ka.py ledger yet",
    'git commit -m "$(cat <<\'EOF\'\nFix it\n\nka.py ledger run.md counts, `ka.py ledger` too\nEOF\n)"',
    'git commit -m "ka.py: \\`ka.py ledger\\` counts"',
  ]) expect((await run($, command)).context).toBeUndefined()
})

for (const command of [
  'cd /x && python3 "/my dir/ka.py" ledger "run 1.md"',
  'S=/x/scripts; nice -n 10 python3.12 -B "$S"/ka.py ledger run.md | head',
  'S="/x/scripts/ka.py"\npython3 $S laufbuch lauf.md 2>&1 | tail',
  './scripts/ka.py laufbuch lauf.md',
  'OUT=$(/usr/bin/python3 /my\\ dir/ka.py ledger run.md)',
  'python3 /x/ka.py ledger a.md final; python3 /x/ka.py ledger b.md; false',
  'S="/x"; K="$S"/ka.py; python3 "$K" ledger run.md',
  'K="$(dirname "$(pwd)")"/ka.py; python3 "$K" ledger run.md',
  '/usr/bin/env python3 /x/ka.py ledger run.md',
  'python3 -X utf8 /x/ka.py ledger run.md',
  'uv run python3 /x/ka.py ledger run.md',
  'nohup "/usr/bin/python3" /x/ka.py ledger run.md > out.txt &',
  'PY=python3; $PY /x/ka.py ledger run.md',
  'A=$(pwd) python3 /x/ka.py ledger run.md',
  'if ! python3 /x/ka.py ledger run.md; then echo open; fi',
  'echo "$(python3 /x/ka.py ledger run.md | tail -3)"',
  "# don't stop\npython3 /x/ka.py ledger run.md",
])
  test(`switched on by: ${command}`, async ($, on) => {
    engine(on, 160_000)
    expect((await run($, command)).context?.length).toBe(1)
  })

test('a new audit gets new tries after failed compactions', async ($, on) => {
  const seen = engine(on, 160_000, true)
  for (let i = 0; i < 2; i += 1) {
    await run($, LEDGER)
    await end($)
    await seen.clock.advance(1000)
  }
  expect((await run($, LEDGER)).context).toBeUndefined()
  await run($, `${LEDGER} final`)
  expect((await run($, LEDGER)).context?.length).toBe(1)
})

test('stopped by the user after failed compactions: the next audit gets new tries', async ($, on) => {
  const seen = engine(on, 160_000, true)
  for (let i = 0; i < 2; i += 1) {
    await run($, LEDGER)
    await end($)
    await seen.clock.advance(1000)
  }
  await start($)
  await end($, 'aborted')
  expect((await run($, LEDGER)).context?.length).toBe(1)
})

test('RUN CLOSED printed by another command ends nothing', async ($, on) => {
  const seen = engine(on, 50_000)
  await run($, LEDGER)
  await run($, 'grep "ka.py ledger run.md final" notes.md') // the engine above answers this with RUN CLOSED
  seen.tokens = 160_000
  expect((await run($, 'ls')).context?.length).toBe(1)
})

test('compacted from outside: the floor goes down with the chat', async ($, on) => {
  const seen = engine(on, 160_000)
  await run($, LEDGER)
  await end($)
  await seen.clock.advance(1000)
  for (const tokens of [145_000, 60_000, 151_000]) {
    seen.tokens = tokens
    const { context } = await run($, 'ls')
    expect(context?.length).toBe(tokens === 151_000 ? 1 : undefined)
  }
})

for (const limit of [200_000, 300_000, 500_000])
  test(`limit chosen in the ledger: ${limit}, also when a later call hides the line`, async ($, on) => {
    const seen = engine(on, limit - 1)
    expect((await run($, `${LEDGER} # context limit: ${limit}`)).context).toBeUndefined()
    expect((await run($, `${LEDGER} | head -1`)).context).toBeUndefined()
    seen.tokens = limit
    expect((await run($, 'ls')).context?.length).toBe(1)
    await end($)
    await seen.clock.advance(1000)
    expect(seen.compacted).toBe(1)
  })

test('the chosen limit ends with its run; other commands do not set it', async ($, on) => {
  const seen = engine(on, 160_000)
  await run($, `${LEDGER} # context limit: 500000`)
  await run($, `${LEDGER} final`)
  expect((await run($, LEDGER)).context?.length).toBe(1)
  await start($)
  await end($, 'aborted')
  await run($, `${LEDGER} # context limit: 500000`)
  await start($)
  await end($, 'aborted')
  await run($, 'ls # context limit: 500000')
  expect((await run($, LEDGER)).context?.length).toBe(1)
  expect(seen.compacted).toBe(0)
})
