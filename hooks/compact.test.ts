import type { On } from 'claude-code'
import { type Engine, expect, mock, test } from 'claude-code/testing'

// Stands for the engine: context size, tool answers, compaction and prompts.
function engine(on: On, tokens: number, isRefused = false) {
  const seen = { tokens, compacted: 0, prompts: [] as string[], clock: mock.clock(on) }
  on('session.usage', () => ({ value: { startedAt: 0, context: { tokens: seen.tokens, window: 1_000_000 }, rateLimits: [], cost: { usd: 0 } } }))
  on('tool.call', (_, e) =>
    e.tool === 'Bash' && e.command.endsWith('; false') ? { result: {}, isError: true } : { result: {} })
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
