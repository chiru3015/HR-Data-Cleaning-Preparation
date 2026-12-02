# Final Internship Report

## Internship Overview

- Company: Syntecxhub
- Domain: Python Programming
- Assignment: Week 1
- Platform: Windows 11, Visual Studio Code
- Language: Python 3

## Assignment Details

The Week 1 assignment required building command-line Python applications.
Three projects were completed: a Simple Calculator, a Number Guessing Game,
and a To-Do List Manager. The minimum requirement was one project; all three
were completed.

## Project Objectives

- Project 1: Build a professional CLI calculator with basic arithmetic,
  validation, and a menu.
- Project 2: Create an interactive guessing game using the `random` module
  with difficulty levels and best scores.
- Project 3: Build a menu-driven task manager with permanent JSON storage.

## Features Implemented

### Project 1 - Simple Calculator
- Addition, subtraction, multiplication, division.
- Integer and decimal support, negative numbers.
- Division-by-zero handling.
- Input validation and clear errors.
- Clear/reset and repeated calculations.
- Optional reuse of previous result.

### Project 2 - Number Guessing Game
- Random secret number per round.
- Three difficulty levels with ranges.
- Higher/lower hints.
- Attempt counting.
- Validation of guesses (numeric and range).
- Best score per difficulty during the session.
- Replay and final summary.

### Project 3 - To-Do List Manager
- Add, view, complete, delete tasks.
- Unique IDs, descriptions, priorities, due dates, tags.
- Search and filter (pending/completed).
- Statistics.
- JSON persistence with automatic file creation.
- Robust handling of missing/empty/invalid JSON.

## Technical Implementation

- All applications are CLI programs using only the Python standard library.
- Logic is split into reusable functions and, for Project 3, into modules
  (`storage.py`, `task_manager.py`, `todo.py`).
- Automated tests use `unittest` with temporary files for storage tests.
- Inputs are injectable in the guessing game to enable deterministic tests.

## Python Concepts Learned

- Functions, modules, and packages.
- Loops, conditionals, and control flow.
- Dictionaries and lists.
- Exception handling.
- File I/O and JSON.
- String parsing and formatting.
- Type hints.
- Random number generation.
- Unit testing with `unittest`.

## Testing Approach

- Automated unit tests for arithmetic, parsing, game logic, validation,
  best scores, task management, and storage (missing/empty/invalid JSON).
- Temporary directories/files used for storage tests to avoid data loss.
- Manual smoke tests run in a real terminal for each application.

## Actual Testing Results

- Project 1: 16 tests - all passed.
- Project 2: 22 tests - all passed.
- Project 3: 29 tests - all passed.
- Manual smoke tests: all three applications started and completed their
  primary flows without errors.

## Project Outcomes

All three required CLI applications are complete, functional, tested, and
documented. Each project has a README and automated tests.

## Conclusion

The Week 1 objectives were met. The projects demonstrate core Python skills
including modular design, input validation, error handling, file persistence,
and unit testing.

## GitHub Publication

All three projects were published to public GitHub repositories on the main branch.

| Project | Repository URL | Branch | Commit Hash |
|---|---|---|---|
| Simple Calculator | https://github.com/chiru3015/Syntecxhub_Simple_Calculator | main | 750f82869b76e5dbb2aded60d10e2236fc62f842 |
| Number Guessing Game | https://github.com/chiru3015/Syntecxhub_Number_Guessing_Game | main | 38d589915eb356c4ac8a36abed827316202ee9af |
| To-Do List Manager | https://github.com/chiru3015/Syntecxhub_To_Do_List_Manager | main | 4479665fd03ad1569336dd7b6b064a07cb8be9f1 |

Publication status: Completed and verified (publicly accessible).
