# Documenting with C4 and arc42

Module 18 · Architecture Design for an App Service · lesson 2 of 6

**Goal.** C4 context and container diagrams as Mermaid text, an arc42 outline and a diagram linter.

## Diagrams people can read, text git can diff

Simon Brown's **C4 model** describes software at four zoom levels: **Context** (the system and its users and neighbours), **Containers** (deployable units: apps, services, databases), **Components** (inside one container) and **Code**. Most teams only need the first two.

Writing diagrams as text keeps them in the repository, reviewable and diffable. **Mermaid** (first released in 2014) renders text diagrams in GitHub Markdown directly. `c4/context.mmd` and `c4/containers.mmd` describe the AI Support Platform as Mermaid flowcharts with C4 conventions: every element names its type, every arrow names its purpose and protocol.

**arc42** (first published 2005) is a template for architecture documentation. Its 12 sections, in short:

1. Introduction and goals (top quality goals, stakeholders)
2. Constraints
3. Context and scope (the C4 context diagram)
4. Solution strategy
5. Building block view (C4 containers and components)
6. Runtime view (key scenarios as sequences)
7. Deployment view
8. Cross-cutting concepts (auth, logging, error handling)
9. Architecture decisions (ADRs)
10. Quality requirements (scenarios from lesson 1)
11. Risks and technical debt
12. Glossary

## Code

`check_diagrams.py` is a linter for the Mermaid C4 files: each node declares a C4 type in its label (`[Person]`, `[Software System]`, `[Container: ...]`, `[Database]`), every edge has a label, no orphan nodes, every container appears in the context system's boundary, and every external system in the container diagram also appears in the context diagram. Tests lint the real diagrams and broken ones.

## Exercises

1. Add a Knowledge service container with a vector database and update both diagrams.
2. Write arc42 section 6 for "ticket triaged" as a Mermaid sequence diagram.

## Run it

```bash
cd course/18-app-architecture
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 02-documenting-c4-arc42
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- C4 model (Brown), arc42 (2005), Mermaid (2014)
