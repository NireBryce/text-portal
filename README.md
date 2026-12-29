# Text portals

_An LLM (Claude, through Claude Code) wrote this page. The maintainer checks it, but mistakes can slip through._

A text portal is a region of a text file, between two marker comments, that
shows a text kept somewhere else. A program can compare the portal with that
text, its portal source, and fill the portal again when the two differ:

```md
<!-- block:write-plainly source="docs/blocks/write-plainly.md" -->

Lead with the instruction, then give the reason.

<!-- /block:write-plainly -->
```

The markers do not show in rendered markdown, and work in the comments of
code files too.

This repository holds the format, not a program:

- [SPEC.md](SPEC.md) is the specification, version 1. It says how to read,
  compare and fill portals, and which errors to report.
- [`cases/`](cases) holds test cases in JSON, and
  [`cases.schema.json`](cases.schema.json) is their JSON Schema. A program
  follows the specification when it passes the cases for what it does.

## Implementations

- [factcheck](https://github.com/NireBryce/factcheck) reads portals in
  `factcheck/markers.py`, reports a portal that differs from its source, and
  fills portals with `factcheck fix-blocks`. It is written in Python.

## Use the test cases

Copy `cases/` into the tests of your program, and note the commit that you
copied it from. "Test cases" in [SPEC.md](SPEC.md#test-cases) describes the
fields.

## Change the specification

Version 1 is final. [Versions](SPEC.md#versions) says which changes keep the
version number. A new test case or a clearer sentence does. Run the tests
after a change. They check that the cases, the schema and the specification
agree, and need Python 3.11 or newer:

```sh
python3 -m unittest discover -s tests
```

## License

MIT. See [LICENSE](LICENSE).
