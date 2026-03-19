# Minesweeper: The Dark Field - Horror Game

A horror-themed minesweeper game with jumpscares built with Python and Pygame.

## Description

Navigate through a dark, ominous field filled with hidden mines. Each wrong step could be your last. The darkness watches... and waits. Clear the field to survive, but one mistake triggers a terrifying jumpscare!

## Features

- Classic minesweeper gameplay with horror twist
- Dark, atmospheric environment with flickering effects
- Intense jumpscare when you hit a mine
- Tension-building visual effects (heartbeat, flickering lights)
- Progressive difficulty and tension system
- Win condition when all safe cells are revealed

## Requirements

- Python 3.7 or higher
- pygame-ce (or pygame 2.5.2+)

## Installation

1. Install the required dependencies:
```bash
pip install pygame-ce
```
or
```bash
pip install -r requirements.txt
```

## How to Play

1. Run the game:
```bash
python horror_game.py
```

2. **Menu Screen**: Press `SPACE` to start the game

3. **Gameplay**:
   - Left Click: Reveal a cell
   - Right Click: Flag/unflag a cell (mark suspected mines)
   - Numbers show how many mines are adjacent
   - Clear all non-mine cells to win
   - Hitting a mine triggers a jumpscare!

4. **Controls**:
   - `SPACE` - Start game (from menu)
   - `Left Mouse Button` - Reveal cell
   - `Right Mouse Button` - Flag/unflag cell
   - `ESC` - Return to menu/quit
   - `R` - Restart (after game over or win)

## Game Rules

- The grid is 16x16 with 40 mines
- Numbers indicate how many mines are in adjacent cells (including diagonals)
- Flag cells you think contain mines
- Reveal all safe cells to win
- Clicking a mine triggers a jumpscare and game over

## Warning

This game contains jumpscares and horror elements. Play at your own discretion!

## Customization

You can modify the game by editing `horror_game.py`:
- Change `GRID_SIZE` to adjust grid dimensions
- Adjust `NUM_MINES` to change difficulty
- Modify `jumpscare_duration` to change jumpscare length
- Change colors, fonts, and messages to customize the experience

Good luck... and watch your step! 💀
