# Release management and SemVer

Module 20 · Delivery & Project Management · lesson 4 of 5

**Goal.** Semantic versioning, changelogs and a release-notes generator from commits.

## Versions people can rely on

**Semantic Versioning 2.0.0** (published June 2013): `MAJOR.MINOR.PATCH`.

- **MAJOR** for incompatible API changes, **MINOR** for backwards-compatible features, **PATCH** for backwards-compatible fixes.
- Pre-releases: `1.4.0-rc.1` sorts before `1.4.0`. Build metadata (`+build.7`) is ignored for precedence.
- `0.y.z` means anything may change.

For an AI service, "the API" includes response schemas and documented behaviour. Changing the model or prompt in a way that changes output format is a breaking change for consumers that parse it; a quality improvement with the same schema is a minor or patch release, but should still appear in the changelog with evaluation results.

**Changelogs** (the *Keep a Changelog* format) group changes under Added / Changed / Fixed / Removed / Security, newest first, with an `Unreleased` section at the top.

**Generating release notes from commits** works when commit messages follow a convention such as Conventional Commits: `feat: …` → minor, `fix: …` → patch, `feat!: …` or a `BREAKING CHANGE:` footer → major. `CHANGELOG.md` here is an example for the AI Support Platform.

## Code

`release.py` parses and compares semantic versions (including pre-release precedence), classifies commit messages, computes the next version and renders a changelog section. Tests cover the SemVer precedence examples from the specification, bump rules (including the `0.x` rule that breaking changes bump the minor version) and rendering.

## Exercises

1. Add support for `-rc.N` pre-releases: `next_version("1.4.0", commits, pre="rc")`.
2. Make the generator read commits from `git log` between two tags.

## Run it

```bash
cd course/20-delivery-management
uv venv --python 3.12 && source .venv/bin/activate
uv pip install -r requirements.txt   # once per module
cd 04-release-management
pytest -q
```

## Existed since

Everything used in this lesson was publicly available before the commit date:

- SemVer 2.0.0 (2013)
