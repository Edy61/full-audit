import type { Register } from 'claude-code'

// The limit until `ka.py ledger` has printed the one the user chose. Unlike in `ka.py context`, the floor
// counts as 0 before the first compaction, so the limit holds in a chat that is already long, too.
// ROOM only prevents an endless loop when the chat is still near the limit right after a compaction.
const DEFAULT_LIMIT = 150_000
const ROOM = 20_000
const MAX_FAILURES = 2

// Only what a running audit calls: `prepass` and `context` are also used without one.
// The command is cut into words, so text about the script (a search, a comment, a commit message) is no audit.
// shortcut: no real shell parser, a call inside `bash -c "…"` or a heredoc is not seen; use one if that bites
const HEREDOC = /(?<!<)<<-?[ \t]*(['"]?)(\w+)\1([^\n]*)\n(?:[^]*?\n)?[ \t]*\2(?=\n|$)/g
const SUBST = '\\$\\((?:[^()]|\\([^()]*\\))*\\)|`(?:\\\\[^]|[^`\\\\])*`' // $(…) and `…`
const DOUBLE = `"(?:${SUBST}|\\\\[^]|\\$(?!\\()|[^"\\\\$\`])*"`
const TOKEN = new RegExp(
  '(?<![^\\s;|&()])#[^\\n]*' + // comment
    `|(?:${DOUBLE}|'[^']*'|${SUBST}|\\\\[^]|[<>]&|&>|[^\\s"'\`;|&()\\\\])+` + // word
    '|[\\n;|&()]', // end of a command
  'g',
)
const QUOTES = new RegExp(`${SUBST}|${DOUBLE}|\\\\[^]|'[^']*'`, 'g')
const INNER = new RegExp(`\\\\[^]|${SUBST}`, 'g')
const ONLY_TEXT = /(^|\/)(echo|printf|grep|rg|git)$/

// The arguments of each `ka.py ledger` call. Empty: the command runs no audit.
function calls(command: string): string[][] {
  const found: string[][] = []
  let hasVariable = false // K=…/ka.py; python3 "$K" ledger run.md
  const walk = (text: string) => {
    let words: string[] = []
    for (const [token] of `${text}\n`.matchAll(TOKEN)) {
      if (token.startsWith('#')) continue
      if (/^[\n;|&()]$/.test(token)) {
        const at = words.findIndex(
          (word, i) => (word.endsWith('ka.py') || (hasVariable && word.includes('$'))) && /^(ledger|laufbuch)$/.test(words[i + 1] ?? ''),
        )
        if (at >= 0 && !words.slice(0, at).some(word => ONLY_TEXT.test(word))) found.push(words.slice(at + 2))
        words = []
        continue
      }
      const word = token.replace(/\\([^])|["']/g, '$1')
      hasVariable ||= /^\w+=[^]*ka\.py$/.test(word)
      words.push(word)
      // $(…) runs, except in single quotes or behind a backslash
      const live = token.replace(QUOTES, part => (part.startsWith("'") ? '' : part))
      for (const [part] of live.matchAll(INNER)) if (!part.startsWith('\\')) walk(part.slice(part.startsWith('$') ? 2 : 1, -1))
    }
  }
  walk(command.replace(/\\\n/g, ' ').replace(HEREDOC, '$3'))
  return found
}
const isFinal = (args: string[]) => args.some(arg => arg === 'final' || arg === 'schluss')
// What `ka.py ledger … final` prints when nothing is left. A pipe or a later command hides its exit code, not this line.
const CLOSED = /^RUN CLOSED$/m
const CHOSEN = /^context limit: (\d+)$/m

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
  let limit = DEFAULT_LIMIT
  let floor: number | undefined = 0 // undefined: just compacted, the next reading is the floor
  let failures = 0
  let hasStarted = false // a turn of the main chat is running
  const isOver = (tokens: number) => tokens >= Math.max(limit, (floor ?? 0) + ROOM)
  const stop = () => {
    isAudit = isDue = false
    failures = 0
    limit = DEFAULT_LIMIT
  }

  on('tool.call', async ($, e, next) => {
    const ran = await next(e)
    if (e.agentId !== undefined || ran.deny !== undefined) return ran
    if (e.tool === 'Bash') {
      const ledgers = calls(e.command)
      const stdout = ledgers.length > 0 ? ((ran.result as { stdout?: string } | undefined)?.stdout ?? '') : ''
      if (CLOSED.test(stdout)) stop()
      else {
        limit = Number(CHOSEN.exec(stdout)?.[1] ?? limit) // a pipe may hide the line: the last one stays
        if (ledgers.some(args => !isFinal(args))) isAudit = true // a final call with open findings starts and ends nothing
      }
    }
    if (!isAudit || isDue || failures >= MAX_FAILURES) return ran
    const { tokens } = (await $.session.usage()).context
    if (tokens === undefined) return ran
    floor = Math.min(floor ?? tokens, tokens) // lower again: compacted by Claude Code or the user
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
      if (isTurn) stop()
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
