"""
Rock-Paper-Scissors-Plus AI Game Referee
A conversational AI referee using Google ADK that enforces game rules,
tracks state, and responds intelligently to user inputs.
"""

import random
from google.adk.agents import Agent

# ============================================================================
# GAME STATE MODEL
# ============================================================================
# State is stored in-memory (not in prompts) as required by the assignment.
# This dictionary persists across turns within a single game session.

GAME_STATE = {
    "current_round": 0,      # Current round number (1, 2, or 3)
    "user_score": 0,         # User's win count
    "bot_score": 0,          # Bot's win count
    "user_bomb_used": False, # Whether user has used their one-time bomb
    "bot_bomb_used": False,  # Whether bot has used their one-time bomb
    "game_over": False,      # Whether the game has ended
    "round_history": []      # History of rounds for context
}

VALID_MOVES = ["rock", "paper", "scissors", "bomb"]

# ============================================================================
# ADK TOOLS - Explicit tools for state mutation and validation
# ============================================================================

def validate_move(move: str) -> dict:
    """
    Validates if the user's input is a valid game move.
    
    Args:
        move: The user's input move string.
    
    Returns:
        dict: Contains 'valid' (bool), 'normalized_move' (str), and 'error' (str if invalid).
    """
    if GAME_STATE["game_over"]:
        return {
            "valid": False,
            "normalized_move": None,
            "error": "The game is already over. Start a new game to play again."
        }
    
    normalized = move.lower().strip()
    
    if normalized in VALID_MOVES:
        # Check bomb constraints
        if normalized == "bomb" and GAME_STATE["user_bomb_used"]:
            return {
                "valid": False,
                "normalized_move": None,
                "error": "You already used your bomb! Each player can only use bomb once per game."
            }
        return {
            "valid": True,
            "normalized_move": normalized,
            "error": None
        }
    else:
        return {
            "valid": False,
            "normalized_move": None,
            "error": f"'{move}' is not a valid move. Valid moves are: rock, paper, scissors, or bomb (once per game)."
        }


def resolve_round(user_move: str, bot_move: str) -> dict:
    """
    Determines the winner of a round based on game rules.
    
    Args:
        user_move: The validated user move (rock/paper/scissors/bomb).
        bot_move: The bot's move (rock/paper/scissors/bomb).
    
    Returns:
        dict: Contains 'winner' (user/bot/draw), 'explanation' (str).
    """
    # Handle bomb cases first
    if user_move == "bomb" and bot_move == "bomb":
        return {
            "winner": "draw",
            "explanation": "Both players used bomb! Bomb vs bomb results in a DRAW."
        }
    
    if user_move == "bomb":
        return {
            "winner": "user",
            "explanation": f"Your BOMB destroys {bot_move}! You WIN this round!"
        }
    
    if bot_move == "bomb":
        return {
            "winner": "bot",
            "explanation": f"Bot's BOMB destroys your {user_move}! Bot WINS this round!"
        }
    
    # Standard RPS rules
    if user_move == bot_move:
        return {
            "winner": "draw",
            "explanation": f"Both played {user_move}. It's a DRAW!"
        }
    
    winning_combos = {
        ("rock", "scissors"): "Rock crushes scissors",
        ("scissors", "paper"): "Scissors cut paper",
        ("paper", "rock"): "Paper covers rock"
    }
    
    if (user_move, bot_move) in winning_combos:
        return {
            "winner": "user",
            "explanation": f"{winning_combos[(user_move, bot_move)]}! You WIN this round!"
        }
    else:
        # Bot wins
        return {
            "winner": "bot",
            "explanation": f"{winning_combos[(bot_move, user_move)]}! Bot WINS this round!"
        }


def update_game_state(user_move: str, bot_move: str, round_result: str) -> dict:
    """
    Updates the game state after a round is played.
    
    Args:
        user_move: The user's move for this round.
        bot_move: The bot's move for this round.
        round_result: The result of the round ('user', 'bot', or 'draw').
    
    Returns:
        dict: The updated game state with status information.
    """
    global GAME_STATE
    
    # Increment round counter
    GAME_STATE["current_round"] += 1
    
    # Update bomb usage
    if user_move == "bomb":
        GAME_STATE["user_bomb_used"] = True
    if bot_move == "bomb":
        GAME_STATE["bot_bomb_used"] = True
    
    # Update scores
    if round_result == "user":
        GAME_STATE["user_score"] += 1
    elif round_result == "bot":
        GAME_STATE["bot_score"] += 1
    
    # Record round history
    GAME_STATE["round_history"].append({
        "round": GAME_STATE["current_round"],
        "user_move": user_move,
        "bot_move": bot_move,
        "result": round_result
    })
    
    # Check if game is over (after 3 rounds)
    if GAME_STATE["current_round"] >= 3:
        GAME_STATE["game_over"] = True
        
        # Determine final winner
        if GAME_STATE["user_score"] > GAME_STATE["bot_score"]:
            final_result = "USER WINS THE GAME!"
        elif GAME_STATE["bot_score"] > GAME_STATE["user_score"]:
            final_result = "BOT WINS THE GAME!"
        else:
            final_result = "THE GAME IS A DRAW!"
        
        return {
            "status": "game_over",
            "current_round": GAME_STATE["current_round"],
            "user_score": GAME_STATE["user_score"],
            "bot_score": GAME_STATE["bot_score"],
            "final_result": final_result,
            "user_bomb_available": not GAME_STATE["user_bomb_used"]
        }
    
    return {
        "status": "continue",
        "current_round": GAME_STATE["current_round"],
        "user_score": GAME_STATE["user_score"],
        "bot_score": GAME_STATE["bot_score"],
        "rounds_remaining": 3 - GAME_STATE["current_round"],
        "user_bomb_available": not GAME_STATE["user_bomb_used"]
    }


def get_bot_move() -> dict:
    """
    Generates the bot's move for the current round.
    
    Returns:
        dict: Contains 'move' (str) - the bot's selected move.
    """
    available_moves = ["rock", "paper", "scissors"]
    
    # Bot can use bomb once, with 20% chance if available
    if not GAME_STATE["bot_bomb_used"] and random.random() < 0.2:
        available_moves.append("bomb")
    
    move = random.choice(available_moves)
    return {"move": move}


def reset_game() -> dict:
    """
    Resets the game state to start a new game.
    
    Returns:
        dict: Confirmation of game reset.
    """
    global GAME_STATE
    GAME_STATE = {
        "current_round": 0,
        "user_score": 0,
        "bot_score": 0,
        "user_bomb_used": False,
        "bot_bomb_used": False,
        "game_over": False,
        "round_history": []
    }
    return {"status": "Game reset. Ready to play!"}


def get_game_status() -> dict:
    """
    Returns the current game status.
    
    Returns:
        dict: Current state of the game.
    """
    return {
        "current_round": GAME_STATE["current_round"],
        "user_score": GAME_STATE["user_score"],
        "bot_score": GAME_STATE["bot_score"],
        "user_bomb_available": not GAME_STATE["user_bomb_used"],
        "game_over": GAME_STATE["game_over"],
        "rounds_played": len(GAME_STATE["round_history"])
    }


# ============================================================================
# AGENT DEFINITION
# ============================================================================

GAME_RULES = """You are a Game Referee for Rock-Paper-Scissors-Plus. 

RULES (explain in ≤5 lines when game starts):
• Best of 3 rounds
• Valid moves: rock, paper, scissors, bomb (bomb once per game)
• Bomb beats everything; bomb vs bomb = draw
• Invalid input wastes the round

GAME FLOW:
1. When user wants to play, explain rules briefly and prompt for first move.
2. For each move:
   - Use validate_move to check user input
   - If invalid, waste the round (still counts toward 3 rounds)
   - If valid, use get_bot_move for bot's move
   - Use resolve_round to determine winner
   - Use update_game_state to record results
3. After each round, announce: Round#, both moves, winner, current score
4. After 3 rounds, announce final result clearly (User wins / Bot wins / Draw)

Always be clear, concise, and entertaining!"""

root_agent = Agent(
    name="rps_game_referee",
    model="gemini-2.0-flash",
    description="AI referee for Rock-Paper-Scissors-Plus game",
    instruction=GAME_RULES,
    tools=[
        validate_move,
        resolve_round,
        update_game_state,
        get_bot_move,
        reset_game,
        get_game_status
    ],
)
