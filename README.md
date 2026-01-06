## Rock–Paper–Scissors–Plus Referee (Google ADK style)

### How to run
- Python 3.9+, no dependencies. Run `python game_referee.py`.

### State model
- `GameState` tracks: `round_number`, `user_score`, `bot_score`, `user_bomb_used`, `bot_bomb_used`, `history`.
- State is owned outside prompts and passed through every turn, so it persists and gates bomb usage.
- Round count always advances, even on invalid input, honoring “wasted round”.

### Agent / tool design
- Agent: `GameAgent` orchestrates intent capture (CLI input), tool calls, state mutation, and rendering. Bot move selection checks its own bomb flag before sampling moves.
- Tools:
  - `validate_move`: membership + one-time bomb rule; returns `move=None` when invalid.
  - `resolve_round`: pure logic deciding winner (`user`/`bot`/`draw`/`None`) with rationale, including bomb cases.
  - `update_state`: sole mutator; marks bomb usage, increments scores, advances round, logs summary.

### Tradeoffs
- Built a minimal ADK scaffold (simple `Tool` wrapper) for clarity; a fuller runtime could add schemas, tracing, and safety rails.
- Invalid input yields no-winner rounds instead of auto-awarding the bot, matching “wasted” wording.
- Bot is uniform random for simplicity—no prediction or adaptation.

### If more time
- Add unit tests around each tool and state transition.
- Improve UX: aliases, colored CLI output, clearer bomb-remaining hints.
- Plug into a richer ADK library for schema-driven IO and better observability.
- Extend configurability (series length, move sets) while keeping tool boundaries intact.

