"""
Rock–Paper–Scissors–Plus referee implemented with a minimal Google ADK-style
agent, tools, and structured state. Runs entirely in a CLI loop.
"""
from __future__ import annotations

import random
from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional

# ----------- ADK primitives -------------------------------------------------


class Tool:
    """Minimal tool wrapper to mirror Google ADK concepts."""

    def __init__(self, name: str, description: str, func: Callable):
        self.name = name
        self.description = description
        self.func = func

    def __call__(self, *args, **kwargs):
        return self.func(*args, **kwargs)


@dataclass
class GameState:
    """Structured state that persists across turns."""

    round_number: int = 0
    user_score: int = 0
    bot_score: int = 0
    user_bomb_used: bool = False
    bot_bomb_used: bool = False
    history: List[str] = field(default_factory=list)

    def record(self, entry: str) -> None:
        self.history.append(entry)


class GameAgent:
    """Coordinates intent handling, tool usage, and response generation."""

    VALID_MOVES = {"rock", "paper", "scissors", "bomb"}

    def __init__(self) -> None:
        self.state = GameState()
        self.tools: Dict[str, Tool] = {
            "validate_move": Tool(
                "validate_move",
                "Checks move validity and bomb usage constraints.",
                self._validate_move,
            ),
            "resolve_round": Tool(
                "resolve_round",
                "Determines round outcome given two moves.",
                self._resolve_round,
            ),
            "update_state": Tool(
                "update_state",
                "Mutates game state based on round results.",
                self._update_state,
            ),
        }

    # ----------- Tools ------------------------------------------------------

    def _validate_move(self, player: str, move: str) -> Dict[str, Optional[str]]:
        normalized = move.strip().lower()
        if normalized not in self.VALID_MOVES:
            return {
                "valid": False,
                "move": None,
                "reason": "Invalid move; round is wasted.",
            }
        if normalized == "bomb":
            bomb_used = (
                self.state.user_bomb_used if player == "user" else self.state.bot_bomb_used
            )
            if bomb_used:
                return {
                    "valid": False,
                    "move": None,
                    "reason": "Bomb already used; round is wasted.",
                }
        return {"valid": True, "move": normalized, "reason": ""}

    def _resolve_round(
        self, user_move: Optional[str], bot_move: Optional[str]
    ) -> Dict[str, Optional[str]]:
        if user_move is None:
            return {
                "winner": None,
                "detail": "User input invalid; no points awarded.",
            }
        if bot_move is None:
            return {
                "winner": None,
                "detail": "Bot move invalid; no points awarded.",
            }

        # Bomb rules
        if user_move == "bomb" and bot_move == "bomb":
            return {"winner": "draw", "detail": "Bomb vs bomb draws."}
        if user_move == "bomb":
            return {"winner": "user", "detail": "Bomb beats everything."}
        if bot_move == "bomb":
            return {"winner": "bot", "detail": "Bomb beats everything."}

        beats = {
            "rock": "scissors",
            "paper": "rock",
            "scissors": "paper",
        }
        if user_move == bot_move:
            return {"winner": "draw", "detail": "Same moves draw."}
        if beats[user_move] == bot_move:
            return {"winner": "user", "detail": f"{user_move} beats {bot_move}."}
        return {"winner": "bot", "detail": f"{bot_move} beats {user_move}."}

    def _update_state(
        self,
        user_move: Optional[str],
        bot_move: Optional[str],
        resolution: Dict[str, Optional[str]],
    ) -> GameState:
        # Track bomb usage flags
        if user_move == "bomb":
            self.state.user_bomb_used = True
        if bot_move == "bomb":
            self.state.bot_bomb_used = True

        winner = resolution.get("winner")
        if winner == "user":
            self.state.user_score += 1
        elif winner == "bot":
            self.state.bot_score += 1

        self.state.round_number += 1
        detail = resolution.get("detail", "")
        round_summary = (
            f"Round {self.state.round_number}: "
            f"user={user_move or 'invalid'} vs bot={bot_move or 'invalid'} | "
            f"winner={winner or 'none'} | {detail}"
        )
        self.state.record(round_summary)
        return self.state

    # ----------- Agent control ---------------------------------------------

    def _explain_rules(self) -> None:
        rules = [
            "Best of 3: rock, paper, scissors, plus one-time bomb.",
            "Bomb beats all; bomb vs bomb draws.",
            "Invalid input wastes the round (no points).",
            "Each player may use bomb only once.",
            "Round summary shown after each turn.",
        ]
        print("\n".join(rules))

    def _choose_bot_move(self) -> str:
        options = ["rock", "paper", "scissors"]
        if not self.state.bot_bomb_used:
            options.append("bomb")
        return random.choice(options)

    def _render_round(
        self,
        user_move: Optional[str],
        bot_move: Optional[str],
        resolution: Dict[str, Optional[str]],
    ) -> None:
        winner = resolution.get("winner") or "none"
        detail = resolution.get("detail", "")
        print(
            f"Round {self.state.round_number + 1} | "
            f"You: {user_move or 'invalid'} vs Bot: {bot_move} | "
            f"Winner: {winner} | {detail}"
        )

    def _render_final(self) -> None:
        print("\nGame over after 3 rounds.")
        if self.state.user_score > self.state.bot_score:
            result = "You win!"
        elif self.state.user_score < self.state.bot_score:
            result = "Bot wins!"
        else:
            result = "It's a draw!"
        print(
            f"Final score -> You: {self.state.user_score} | Bot: {self.state.bot_score}"
        )
        print(result)

    def run(self) -> None:
        self._explain_rules()
        while self.state.round_number < 3:
            user_raw = input("\nEnter your move (rock/paper/scissors/bomb): ")
            validation = self.tools["validate_move"]("user", user_raw)
            user_move = validation["move"]
            if not validation["valid"]:
                print(validation["reason"])
            bot_move = self._choose_bot_move()

            resolution = self.tools["resolve_round"](user_move, bot_move)
            self._render_round(user_move, bot_move, resolution)
            self.tools["update_state"](user_move, bot_move, resolution)

        self._render_final()


def main() -> None:
    agent = GameAgent()
    agent.run()


if __name__ == "__main__":
    main()

