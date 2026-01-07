# rock_paper_scissors_plus.py

from dataclasses import dataclass, field
import random

VALID_MOVES = {"rock", "paper", "scissors", "bomb"}


@dataclass
class GameState:
    round: int = 0
    user_score: int = 0
    bot_score: int = 0
    user_used_bomb: bool = False
    bot_used_bomb: bool = False
    history: list = field(default_factory=list)


state = GameState()


# --------- TOOL: validate_move ---------
def validate_move(player, move, state: GameState):
    move = move.lower().strip()

    if move not in VALID_MOVES:
        return {"valid": False, "reason": "invalid_move"}

    if move == "bomb" and (
        (player == "user" and state.user_used_bomb)
        or (player == "bot" and state.bot_used_bomb)
    ):
        return {"valid": False, "reason": "bomb_already_used"}

    return {"valid": True, "move": move}


# --------- TOOL: resolve_round ---------
def resolve_round(user_move, bot_move):
    if user_move == bot_move:
        return "draw"

    if user_move == "bomb" and bot_move != "bomb":
        return "user"
    if bot_move == "bomb" and user_move != "bomb":
        return "bot"

    outcomes = {
        ("rock", "scissors"): "user",
        ("scissors", "paper"): "user",
        ("paper", "rock"): "user",
    }

    return outcomes.get((user_move, bot_move), "bot")


# --------- TOOL: update_game_state ---------
def update_game_state(state: GameState, user_move, bot_move, winner):
    state.round += 1

    if user_move == "bomb":
        state.user_used_bomb = True
    if bot_move == "bomb":
        state.bot_used_bomb = True

    if winner == "user":
        state.user_score += 1
    elif winner == "bot":
        state.bot_score += 1

    state.history.append(
        {
            "round": state.round,
            "user_move": user_move,
            "bot_move": bot_move,
            "winner": winner,
        }
    )

    return state


# --------- REFEREE AGENT ---------
def print_rules():
    print(
        "\nAI Referee: Rock–Paper–Scissors–Plus (Best of 3)\n"
        "- Valid moves: rock, paper, scissors, bomb\n"
        "- bomb beats everything but can be used only once\n"
        "- Invalid input wastes your round\n"
        "- Game ends automatically after 3 rounds\n"
    )


# ---- Smarter Bot Move Logic (no repetition) ----
def choose_bot_move(state: GameState):

    normal_moves = ["rock", "paper", "scissors"]

    # previous bot move (to avoid repeating)
    last_bot_move = state.history[-1]["bot_move"] if state.history else None

    # 🎯 Bomb strategy — meaningful + limited use
    use_bomb = (
        not state.bot_used_bomb
        and (
            (state.round == 2 and state.user_score >= state.bot_score)  # clutch / pressure
            or (state.user_score > state.bot_score)                      # comeback attempt
            or random.random() < 0.15                                    # small surprise chance
        )
    )

    if use_bomb:
        return "bomb"

    # 🎲 choose a random move different from last round
    move = random.choice(normal_moves)

    if last_bot_move:
        for _ in range(5):
            if move != last_bot_move:
                break
            move = random.choice(normal_moves)

    return move


def next_turn():
    global state

    if state.round >= 3:
        end_game()
        return

    print(f"\n----- Round {state.round + 1} -----")
    user_move = input("Enter your move: ")

    validation = validate_move("user", user_move, state)

    if not validation["valid"]:
        print("⚠ Invalid move — round wasted (bot wins this round).")
        user_move = "invalid"
    else:
        user_move = validation["move"]

    bot_move = choose_bot_move(state)
    print(f"Bot plays: {bot_move}")

    if user_move == "invalid":
        winner = "bot"
    else:
        winner = resolve_round(user_move, bot_move)

    update_game_state(state, user_move, bot_move, winner)

    print(f"Round Result → {winner.upper()}")

    if state.round == 3:
        end_game()
    else:
        next_turn()


def end_game():
    print("\n===== FINAL RESULT =====")
    print(f"Score — You: {state.user_score}   Bot: {state.bot_score}")

    if state.user_score > state.bot_score:
        print("🎉 You win the match!")
    elif state.bot_score > state.user_score:
        print("🤖 Bot wins the match!")
    else:
        print("🤝 Match is a draw.")

    print("\nRound Summary:")
    for r in state.history:
        print(
            f"Round {r['round']}: "
            f"You={r['user_move']} | Bot={r['bot_move']} → {r['winner']}"
        )


if __name__ == "__main__":
    print_rules()
    next_turn()
