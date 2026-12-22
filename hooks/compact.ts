import type { Register } from 'claude-code'

// 150,000 tokens. Unlike in `ka.py context`, the floor counts as 0 before the first compaction, so the
// limit is 150,000 in a chat that is already long, too. ROOM only prevents an endless loop when the
// chat is still near the limit right after a compaction.
const LIMIT = 150_000
const ROOM = 20_000
const MAX_FAILURES = 2

// Only what a running audit calls: `context` is also used after the final ledger.
// The path may sit in a variable: K=…/ka.py; python3 "$K" ledger run.md
const AUDIT = /ka\.py(?:[^]*\$\{?\w+\}?)?["']?\s+(prepass|vorlauf|ledger|laufbuch)\b/
const FINISHED = /ka\.py(?:[^]*\$\{?\w+\}?)?["']?\s+(ledger|laufbuch)\b.*\s(final|schluss)\b/

const NOTE =
  'full-audit: the context limit is reached and automatic compaction is ready. ' +
  'Bring the run ledger up to date now (state line: phase, wave, next step, running agents), ' +
  'then end your turn with one short line. The chat is compacted and continues by itself; do not ask the user.'
const KEEP =
  'An audit is running. Keep: path of the run ledger and the profile, level and additions the user chose, ' +
  'phase, wave, next step, running agents, open questions to the user. Findings are in the ledger; do not repeat them.'
const CONTINUE =
  'full-audit: automatic message, not an answer from the user. ' +
  'Read the run ledger and continue at its state line. ' +
  'If a question to the user is still open or only running agents are left to wait for, just end the turn.'

export const register: Register = on => {
  let isAudit = false
  let isDue = false
  let floor: number | undefined = 0 // undefined: just compacted, the next reading is the floor
  let failures = 0
  let hasStarted = false // a turn of the main chat is running
  const isOver = (tokens: number) => tokens >= Math.max(LIMIT, (floor ?? 0) + ROOM)

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (e.agentId !== undefined || ran.deny !== undefined) return ran
    if (e.tool === 'Bash') {
      if (FINISHED.test(e.command)) {
        // Failed: findings are open or another command in the line failed. That starts no audit and ends none.
        if (!ran.isError) isAudit = isDue = false
      } else if (AUDIT.test(e.command)) isAudit = true
    }
    if (!isAudit || isDue || failures >= MAX_FAILURES) return ran
    const { tokens } = (await $.session.usage()).context
    if (tokens === undefined) return ran
    floor ??= tokens
    if (!isOver(tokens)) return ran
    isDue = true
    return { ...ran, context: [...(ran.context ?? []), NOTE] }
  })

  on('turn.start', async (_, e, next) => {
    if (e.agentId === undefined) hasStarted = true
    return next(e)
  })

  on('turn.complete', async ($, e, next) => {
    const done = await next(e)
    if (e.agentId !== undefined) return done
    const isTurn = hasStarted
    hasStarted = false
    if (e.reason !== 'answer') {
      // Stopped by the user or an error: do not restart the run; what follows may be other work.
      // An entry that never started a turn stops nothing.
      if (isTurn) isAudit = isDue = false
      return done
    }
    if (!isDue) return done
    isDue = false
    // The command is refused inside a hook the turn waits for, so it starts after this one has returned.
    $.clock.after(500, async () => {
      let problem = ''
      try {
        const { tokens } = (await $.session.usage()).context
        // Below the limit again: Claude Code has compacted by itself during the turn.
        // The command, not $.session.compact: that one does not exist in the desktop app and other SDK hosts.
        if (tokens === undefined || isOver(tokens)) await $.command.run({ command: 'compact', args: KEEP })
        floor = undefined
        failures = 0
      } catch (error) {
        failures += 1
        problem = `Compaction did not run (${error instanceof Error ? error.message : String(error)}). `
      }
      await $.prompt.submit({ text: problem + CONTINUE }) // also after a failure, or the run would stand still
    })
    return done
  })
}
