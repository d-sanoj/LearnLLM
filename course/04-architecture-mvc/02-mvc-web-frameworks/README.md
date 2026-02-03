# MVC in web frameworks

Module 04 · Layered Architecture & MVC · lesson 2 of 7

**Goal.** How Rails, Django (MTV) and FastAPI map onto MVC; framework-free router with controllers and views.

## The same idea on the web

On the web, a request arrives and a response leaves. Frameworks map MVC onto that:

| Role | Rails (2004) | Django (2005) | FastAPI (2018) |
| --- | --- | --- | --- |
| Model | ActiveRecord class | `models.Model` | SQLAlchemy / Pydantic models |
| View | ERB template | *template* | JSON serialisation (response model) |
| Controller | controller action | Django calls it a *view* function | path operation function |
| Routing | `routes.rb` | `urls.py` | decorators like `@app.get` |

**Rails** (David Heinemeier Hansson, released July 2004) popularised MVC for web apps. **Django** (public release July 2005) calls its structure **MTV** (Model, Template, View): its "view" is what Rails calls a controller. **FastAPI** (Sebastián Ramírez, December 2018) has no templates by default; the response model *is* the view.

Names differ, but the responsibilities do not: **routing** picks a handler, the handler (controller) coordinates, the model holds rules, a renderer produces the response.

## Code

`mini_router.py` is a framework-free router in about 80 lines: decorators register handlers for a method and a path pattern like `/tickets/{ticket_id}`; `Router.dispatch(method, path)` extracts path parameters, calls the controller and renders its result. It returns 404 for unknown paths and 405 for known paths with the wrong method. Building it once makes every web framework less magical.

## Exercises

1. Add integer converters: `/tickets/{ticket_id:int}`.
2. Add a middleware hook that runs before every handler.

## Run it

```bash
cd course/04-architecture-mvc
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-mvc-web-frameworks
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- Rails (2004), Django (2005)
