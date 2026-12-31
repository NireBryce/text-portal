# Changelog

_An LLM (Claude, through Claude Code) wrote this page. The maintainer checks it, but mistakes can slip through._

A program that copied `cases/` can read here what changed since its copy.
An entry for a change to `cases/` names the tag of that state
([README](README.md#use-the-test-cases)).
The numbers are those of the issues.

## v2, 2026-12-31

A program that follows version 1 has to change in these ways to follow
version 2. A file that is valid in version 1 stays valid, with two
exceptions to check for before you update:

- A `-- from` note whose next word was not meant as a path, such as
  `-- from upstream; edit it there`, now keeps the library from filling the
  portal.
- A `source` field and a `-- from` note with another path and spaces before
  its `;` are now `conflicting-source`.

Filling:

- A portal whose source names another file than the library's file for its
  name is not filled from the library, and a fill around it must not change
  or remove it.
- This version does not say how to fill from the path in a marker (#8, #14
  and #15 stay open).
- The blank lines of the old text win over those of the source (#4).
- A filled file keeps its line endings, and a missing final line feed (#5).
- A portal that is empty or holds only blank lines gets one blank line at
  each edge in markdown, and none in other files (#10).
- A fill must not remove a portal that has a source. It can move it (#9).
- A portal with the new field `pinned`, and each portal inside it, must not
  be filled (#16).
- An outer portal is filled before the portals inside it.
- A byte-order mark at the start of a source file is not written.

Reading:

- `overlap` is found at the end marker of the later portal, so an error on an
  earlier line is reported instead (#6).
- Two errors on one line have an order (#6).
- Fields and the note end with the line of the marker's name (#7).
- A `-- from` note can have more than one space between its parts, and
  spaces before its `;`.

Libraries:

- A file without a `.` is named by its whole file name (#12).
- A program reports the two library errors in its own way, and does not fill
  from that library (#11).

Also in this version:

- What the root of the repository is, and what `\` and `..` do in a path (#13).
- How later fields meet earlier programs (#17).
- A program can report a portal's note and fields (#18).
- A byte-order mark before a marker is not a space (#1).

The test cases:

- Cases for behavior that version 1 already required (#1).
- A fill case says where its library is.
- `cases/library.json` is new.
- `cases.schema.json` allows `note` and `fields`, and line numbers from 1
  (#2).

## v1, 2026-12-29

The first version.
