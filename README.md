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

- [SPEC.md](SPEC.md) is the specification, version 2. It says how to read,
  compare and fill portals, and which errors to report.
- [CHANGELOG.md](CHANGELOG.md) lists what changed in each version and
  correction, with dates.
- [`cases/`](cases) holds test cases in JSON, and
  [`cases.schema.json`](cases.schema.json) is their JSON Schema. A program
  follows the specification when it passes the cases for what it does.

## Implementations

- [factcheck](https://github.com/NireBryce/factcheck) reads portals in
  `factcheck/markers.py`, reports a portal that differs from its source, and
  fills portals with `factcheck fix-portals`. It is written in Python. It
  follows version 1; [`tests/reference_gaps.json`](tests/reference_gaps.json)
  lists the version 2 cases that it fails.

## Use the test cases

Copy `cases/` into the tests of your program, and note the tag that you
copied it from. "Test cases" in [SPEC.md](SPEC.md#test-cases) describes the
fields.

A tag names each state of the cases: `v1`, `v2` for a new version, then
`v2.1`, `v2.2` and so on for corrections that change `cases/`.
[CHANGELOG.md](CHANGELOG.md) says what each one changed.

## Change the specification

Version 2 is final. [Versions](SPEC.md#versions) says which changes keep
the version number. A new test case or a clearer sentence does. Add each
change to [CHANGELOG.md](CHANGELOG.md), and tag it after the merge when it
changes `cases/`.
Run the tests after a change. They check that the cases, the schema and the specification
agree, and need Python 3.11 or newer:

```sh
python3 -m unittest discover -s tests
```

CI also runs the read, compare and fill cases against factcheck, at the
commit that [`.github/workflows/ci.yml`](.github/workflows/ci.yml) names.
The library cases are not run there. To run that here, give the path of a factcheck checkout:

```sh
python3 tests/reference.py ../factcheck
```

A case that factcheck fails has to be listed, with the reason, in
`tests/reference_gaps.json`.

## License

MIT. See [LICENSE](LICENSE).
