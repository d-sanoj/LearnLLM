# MVC explained

Module 04 · Layered Architecture & MVC · lesson 1 of 7

**Goal.** Model, View, Controller separation shown with a small command-line ticket app.

## Separating what, how it looks, and who decides

**Model-View-Controller** was invented by Trygve Reenskaug at Xerox PARC in 1979 for Smalltalk. It splits an interactive program into three roles:

- **Model**: the data and the business rules. It knows nothing about screens.
- **View**: presents the model to the user (text, HTML, JSON). It contains no business rules.
- **Controller**: receives input, asks the model to change, then picks a view.

The payoff is that each part can change independently: swap the command line for a web page without touching the rules, or test the rules without any user interface.

## The example: a command-line ticket app

`mvc_cli.py` implements a tiny support-ticket tracker.

- `TicketModel` stores tickets and enforces rules (titles must not be empty, closing twice is an error).
- `TicketView` turns tickets into text lines.
- `Controller.handle("add Printer jammed")` parses a command, calls the model and returns what the view renders.

The tests drive the controller with plain strings, and test the model with no view at all. That is the practical test of whether MVC has been applied: *can I test the rules without the UI?*

## Common mistakes

- Business rules in the controller ("fat controller").
- The model printing output.
- The view calling the database.

This lesson is the foundation for layered architecture later in the module.

## Exercises

1. Add a `reopen` command and decide which class owns the rule.
2. Add a second view that prints JSON, and select it with a flag.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 01-mvc-explained
python mvc_cli.py
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- MVC (Reenskaug, 1979)
