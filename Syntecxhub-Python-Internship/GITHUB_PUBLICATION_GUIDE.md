# GitHub Publication Guide

The three projects are prepared as independent local Git repositories.
No external publication has been performed. To publish, create three GitHub
repositories with these exact names, then run the commands below.

Repository names:
1. Syntecxhub_Simple_Calculator
2. Syntecxhub_Number_Guessing_Game
3. Syntecxhub_To_Do_List_Manager

## Project 1 - Simple Calculator

```bash
cd Project-01-Simple-Calculator
git init
git add .
git commit -m "Initial commit: Simple Calculator"
git branch -M main
git remote add origin https://github.com/<your-username>/Syntecxhub_Simple_Calculator.git
git push -u origin main
```

## Project 2 - Number Guessing Game

```bash
cd Project-02-Number-Guessing-Game
git init
git add .
git commit -m "Initial commit: Number Guessing Game"
git branch -M main
git remote add origin https://github.com/<your-username>/Syntecxhub_Number_Guessing_Game.git
git push -u origin main
```

## Project 3 - To-Do List Manager

```bash
cd Project-03-To-Do-List-Manager
git init
git add .
git commit -m "Initial commit: To-Do List Manager"
git branch -M main
git remote add origin https://github.com/<your-username>/Syntecxhub_To_Do_List_Manager.git
git push -u origin main
```

Notes:
- Replace `<your-username>` with your GitHub username.
- Requires GitHub authentication (SSH key or personal access token).
- Do not publish without confirming the repository contents.
- Each repo already has a local commit; only the remote/push steps remain.
