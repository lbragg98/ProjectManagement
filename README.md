# Project Management CLI

Python CLI tool for managing `User`, `Project`, and `Task` entities with JSON persistence.

## Structure

- `main.py`: CLI entry point (`argparse`)
- `models/`: `User`, `Project`, `Task`, and base classes
- `utils/`: storage helpers
- `data/`: JSON files used by runtime
- `tests/`: unit tests for models and CLI flows

## Install

```bash
pip install -r requirements.txt
```

## Examples

```bash
python main.py add-user --name "Alex" --email "alex@example.com"
python main.py update-user --user-id 1 --email "alex.new@example.com"
python main.py add-project --user-id 1 --title "Final App" --description "Semester project" --due-date 2026-04-15
python main.py update-project --project-id 1 --title "Final App v2"
python main.py add-task --project-id 1 --title "Write tests" --assigned-to 1
python main.py complete-task --task-id 1
python main.py list-tasks --project-id 1
```

## Test

```bash
python -m unittest discover -s tests -v
```
