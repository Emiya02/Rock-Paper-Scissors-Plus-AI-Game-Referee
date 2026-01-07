# Rock-Paper-Scissors-Plus AI Game Referee

An AI-powered game referee chatbot built using **Google ADK (Agent Development Kit)** that runs a best-of-3 Rock-Paper-Scissors-Plus game.

## Quick Start

```bash
# 1. Install Google ADK
pip install google-adk

# 2. Set your API key in rps_game_referee/.env
GOOGLE_API_KEY=your_key_here

# 3. Run the agent
cd c:\Users\HP\Desktop\upliance.ai
adk run rps_game_referee
```

Get your API key from: https://aistudio.google.com/apikey

---

## State Model

Game state is stored in an **in-memory Python dictionary** (not in prompts) that persists across turns:

```python
GAME_STATE = {
    "current_round": 0,        # Round counter (1-3)
    "user_score": 0,           # User's win count
    "bot_score": 0,            # Bot's win count
    "user_bomb_used": False,   # One-time bomb tracking
    "bot_bomb_used": False,
    "game_over": False,
    "round_history": []        # Full round log
}
```

**Why this structure?**
- Flat dictionary for simplicity and fast access
- Boolean flags for bomb usage (O(1) validation)
- Round history enables context-aware responses

---

## Agent/Tool Design

### Architecture: Separation of Concerns

```
Intent Understanding (Agent) → Game Logic (Tools) → Response Generation (Agent)
```

### Tools Implemented

| Tool | Purpose | Type |
|------|---------|------|
| `validate_move` | Validates user input, checks bomb constraints | Validation |
| `resolve_round` | Determines round winner via game rules | Game Logic |
| `update_game_state` | Mutates state, tracks scores, checks game-over | State Mutation |
| `get_bot_move` | Generates bot's random move | Game Logic |
| `reset_game` | Resets state for new game | State Mutation |
| `get_game_status` | Returns current game state | Read-only |

### Design Rationale
- **Tools handle all state logic** → Agent focuses on natural conversation
- **Validation separate from resolution** → Clear error handling
- **State mutation in dedicated tool** → Single source of truth

---

## Tradeoffs

| Decision | Tradeoff |
|----------|----------|
| **In-memory state** | Simple but resets on restart. Acceptable for CLI game. |
| **Single agent** | Simpler than multi-agent, clean separation via tools. |
| **Random bot moves** | Fair gameplay but predictable. Easy to extend. |
| **Global state dict** | Not thread-safe but works for single-session CLI. |

---

## Improvements with More Time

1. **Difficulty Levels**: Smart bot using pattern recognition
2. **Session Persistence**: Save/resume games via JSON file
3. **Extended Gameplay**: Tournament mode, best-of-5 option
4. **Statistics Tracking**: Win rates, move history analysis
5. **Better UX**: Colored CLI output, emoji indicators

---

## Project Structure

```
upliance.ai/
├── rps_game_referee/
│   ├── __init__.py      # Module init
│   ├── agent.py         # Agent + tools + state
│   └── .env             # API key config
└── README.md            # This file
```

---

## Game Rules

- **Best of 3 rounds** - game ends automatically
- **Moves**: rock, paper, scissors, bomb
- **Bomb**: defeats all moves, usable once per player
- **Bomb vs Bomb**: draw
- **Invalid input**: wastes the round
