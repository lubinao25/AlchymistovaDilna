# Alchemist's Workshop — Game Design

## Purpose and scope

Create a small, playable, single-player Python puzzle game based on the
repository README: the player arranges ingredients on a grid and crafts target
items from recipes. Treat this as a school-project prototype, with clear
controls, readable feedback, and no external art or audio assets.

The game uses Pygame for its window, input, and drawing. Recipe/state logic is
kept independent of rendering so it can be tested without opening a window.
The project targets the Python version available in the development
environment and installs its runtime and test dependencies into `.venv` with
pip.

## Gameplay

- The game presents four short challenges in order. Each challenge starts with
  its own finite ingredient stock and one requested target item.
- The player selects an item from the inventory and clicks an empty cell on a
  5×5 board to place it. Clicking an occupied cell returns that piece to
  inventory; a clear-board action returns every placed piece.
- Crafting searches for a known recipe among contiguous horizontal or vertical
  board cells. Ingredient order does not matter. A successful craft consumes
  only the matched cells and adds the output to inventory.
- A failed craft leaves the board and inventory unchanged and explains that no
  recipe matched. The requested item and recipe book remain visible.
- When the target is crafted, the player advances to the next challenge. After
  the last challenge, a completion screen offers a replay.
- The recipe book is visible throughout; this is a placement and resource
  planning puzzle, not a hidden-recipe discovery game.

## Architecture

- `alchemist_workshop/recipes.py`: immutable recipe/challenge definitions and
  pure matching helpers.
- `alchemist_workshop/state.py`: inventory, board, placement, crafting, and
  challenge progression; no Pygame dependency.
- `alchemist_workshop/ui.py`: Pygame rendering and mouse/keyboard event
  handling.
- `alchemist_workshop/__main__.py`: application entry point and main loop.
- `tests/`: focused tests for matching, stock accounting, failed/successful
  crafting, and progression.

Use only Pygame as an external runtime library. Use Python's standard library
for data structures and test support; do not introduce a framework or asset
pipeline.

## User experience and failure handling

The window uses a calm workshop palette and draws all visuals with Pygame
shapes and text. It shows the board, available inventory, current target,
recipe book, and a short status message. Keyboard shortcuts provide crafting
and clearing in addition to visible buttons. Invalid clicks (out-of-board,
occupied cell, or empty inventory selection) do not mutate state and produce
clear feedback. Closing the window exits normally.

## Packaging and setup

- `requirements.txt` lists Pygame and the test runner.
- `.venv` is created at the repository root and remains ignored by Git.
- The README explains venv creation/activation, pip installation, launch, and
  controls for Windows and other common platforms.

## Verification

Run the unit tests against the pure state/recipe modules. Then install the
declared dependencies into `.venv`, run the tests in that environment, and
perform a headless Pygame initialization/quit smoke check so display hardware
is not required for automated verification.

## Out of scope

No save files, user-created recipes, sound, online features, campaign editor,
or packaging into an executable.
