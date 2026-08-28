# Documenting with C4 and arc42

Module 18 · Architecture Design for an App Service · lesson 2 of 6

**Goal.** C4 context and container diagrams as Mermaid text, an arc42 outline and a diagram linter.

## Diagrams people can read, text git can diff

Simon Brown's **C4 model** describes software at four zoom levels: **Context** (the system and its users and neighbours), **Containers** (deployable units: apps, services, databases), **Components** (inside one container) and **Code**. Most teams only need the first two.

Writing diagrams as text keeps them in the repository, reviewable and diffable. **Mermaid** (first released in 2014) renders text diagrams in GitHub Markdown directly. `c4/context.mmd` and `c4/containers.mmd` describe the AI Support Platform as Mermaid flowcharts with C4 conventions: every element names its type, every arrow names its purpose and protocol.

**arc42** (first published 2005) is a template for architecture documentation. Its 12 sections, in short:
