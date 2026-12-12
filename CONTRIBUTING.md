# Contributing

`ifdd-de/overview` collects the descriptive side of `ifdd.de`: concepts, naming rules,
decisions. Code belongs in its own repository inside the `ifdd-de`
organisation and links back here.

## What fits here

- A new concept → `docs/concepts/NN-topic.md`
- A decision that closes an open question → `docs/decisions/NNNN-title.md`
- A correction to an existing document → a pull request against that file

## Conventions

- **Language:** English, including file names and headings. One exception:
  `README_1st_de.md` is the German twin of `README_1st_en.md`; a change to one
  page needs the same change in the other, with identical shell blocks.
- **Shell blocks of the README_1st pages** carry a marker in the line before
  them (`<!-- test: run -->`, `full` or `skip, <reason>`) and are run by
  `tests/test_readme_1st.py`; see its docstring for the levels.
- **Claims:** anything not verifiable from a linked source is marked `[VERIFY]`.
  Removing such a marker requires naming the source.
- **Decisions are append-only.** A superseded decision stays in place and gets a
  `Superseded by` line; it is not rewritten.
- **Diagrams** are PlantUML sources in `docs/**/diagrams/*.puml`. Render them with
  `tools/diagrams/render.sh` (Java and Graphviz needed) and commit the SVG next to
  the source; the CI checks that every SVG matches its source.
- **Identifiers never move.** Proposals that put an owner, an environment or a
  visibility class into a permanent IRI will be rejected — see
  `docs/concepts/02-namespace.md`.

## Decision records

Copy `docs/decisions/0000-template.md`, give it the next number, and open a pull
request. Status starts at `Proposed` and changes to `Accepted` when merged.

