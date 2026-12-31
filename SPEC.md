# Text portals, version 2

_An LLM (Claude, through Claude Code) wrote this page. The maintainer checks it, but mistakes can slip through._

Status: final. A change to what this page requires gets a new version
number ([Versions](#versions)).

A text portal is a region of a text file, between two marker comments,
that shows a text kept somewhere else. The text it shows is its portal
source. A program can compare a portal with its source, and fill the
portal again when the two differ:

```md
<!-- block:write-plainly source="docs/blocks/write-plainly.md" -->

Lead with the instruction, then give the reason.

<!-- /block:write-plainly -->
```

This page defines the format for a person who writes a program that reads
or fills portals. "Must" marks what every such program does. The files in
[`cases/`](#test-cases) hold inputs with the results they must give.

## Lines

A program reads the file as UTF-8 text and splits it into lines. A line
ends at a line feed (U+000A) only, and a carriage return just before the
line feed is not part of the line. Line numbers start at 1.

"Space" on this page means a space (U+0020) or a tab (U+0009), and no
other character. A blank line is empty or holds only spaces.

A byte-order mark (U+FEFF) is not a space, so a marker on the first line
of a file that starts with one is not a marker. A byte-order mark at the
start of a source file is not part of the source's text.

## Markers

A marker takes one line, and has these parts in this order:

1. any number of spaces;
2. a comment leader;
3. any number of spaces;
4. `block:` in a start marker, or `/block:` in an end marker;
5. the name, which follows the colon directly and ends at a space, at the
   comment's closer or at the end of the line;
6. in a start marker, optionally [fields and a note](#fields-and-notes);
7. the comment's closer, if the comment has one. It may be on a later
   line. A program ignores the text after it.

The file's type decides which leaders count:

| file | leaders | closer |
| --- | --- | --- |
| markdown (`.md` or `.markdown`, in any case) | `<!--` | `-->` |
| any other file | `<!--` | `-->` |
| any other file | `/*` | `*/` |
| any other file | `#`, `//`, `;`, `--` | none; the comment ends with the line |

In markdown, `# block:x` is a heading, so it is not a marker.

A line where a space, the closer or the end of the line follows the colon
is not a marker. `# block: the edit has already happened` is an ordinary
comment.

### Fenced code in markdown

In a markdown file, a line inside a fenced code block is not a marker, so
a page can show the syntax. The fence rules are CommonMark's, applied to
one line at a time:

- A fence opens on a line with at most 3 space characters (U+0020) of
  indentation, followed by 3 or more backticks or 3 or more tildes. When
  it is made of backticks, the rest of the line has no backtick.
- It closes on a line with at most 3 space characters of indentation that
  holds the same character, at least as many times as the opening line,
  and then nothing but spaces.
- A fence that nothing closes runs to the end of the file.

Lists and block quotes are not taken into account, so a fence that is
indented by 4 or more, or that follows a `>`, does not count. Neither does
a code block made by indentation alone: a marker in one is a marker.

## Names

A name is one or more parts with a `.` between them. A part is made of
ASCII letters, ASCII digits, `_` and `-`, and it starts and ends with a
letter, a digit or `_`. Case matters.

| valid | not valid |
| --- | --- |
| `write-plainly`, `use-a-worktree.clean-up`, `_draft`, `2` | `-`, `x/y`, `a..b`, `.a`, `a-`, `café` |

A marker whose name is not valid is a `bad-name` error.

A name occurs in one start marker per file, also when one of the two
portals is inside another portal.

## Portals inside portals

A portal can be inside another one, to any depth. Two portals must not
overlap: one that starts inside another one also ends inside it.

A portal's parent is the innermost portal around it.

### Naming one rule of a text

A program sometimes has to name one part of a portal's text, for example
to replace one rule and keep the others. Put that part in a portal of its
own, inside the first one. Its name is the name of the portal around it, a
`.`, and a name for the part:

```md
<!-- block:use-a-worktree -->
Work in a worktree of your own.
<!-- block:use-a-worktree.clean-up -->
Remove only the worktree that you made.
<!-- /block:use-a-worktree.clean-up -->
<!-- /block:use-a-worktree -->
```

The name stays the same when the text of the rule changes. The prefix lets
two texts in one file each have a rule called `clean-up`.

A portal is a part of another one when it is inside it and its name starts
with the other's name and a `.`. A portal inside another one can also have
a name without that prefix, and is then a text of its own.

## Fields and notes

After the name, a start marker can have fields, then a note.

A field is `key="value"`, with a space before it. The key starts with a
lowercase ASCII letter, and holds lowercase ASCII letters, ASCII digits
and `-`. The value is any text without a `"`, and cannot contain the
comment's closer. A space, the closer or the end of the line follows the
second `"`. Everything from the first text that is not a field is the note.

The text after the name in an end marker has no meaning.

### The source

The source is the path of the file to edit in order to change the portal's
text ([Paths](#paths)). A start marker can give it in two ways:

| form | example |
| --- | --- |
| the field `source` | `<!-- block:x source="docs/blocks/x.md" -->` |
| a note that starts with `-- from` and a path | `<!-- block:x -- from docs/blocks/x.md; edit it there -->` |

In a note, one or more spaces separate `--`, `from` and the path. The path
has no space and no `;`. A `;` or the end of the note follows it, with or
without spaces before. A path with a space or a `;` needs the field.

Any other note is text for people. It is valid and gives no source, for
example `-- copied from AGENTS.md` or `-- from the style guide`.

These are errors:

- The same key occurs twice (`bad-field`).
- `source=` is not followed by a value in `"`, or the value is empty
  (`bad-field`).
- The field and the note give two different paths (`conflicting-source`).

A program that only reads does not have to check that the source exists.

### Paths

A path is relative to the root of the repository and uses `/`. The root is
the top directory of the version control working tree that holds the file
with the marker. For a file outside a working tree, the program chooses
the root, and its documentation says how.

A `\` in a path is part of a file's name, not a separator. A program gives
the path as the marker has it, also when it is absolute or leads out of
the root with `..`. It can refuse to open a file outside the root.

### Pinned portals

A portal is pinned when its start marker has a field with the key
`pinned`, whatever the value, and so is every portal inside it. Write the
reason as the value. `pinned` without `="..."` is a note, and does not pin:

```md
<!-- block:x source="docs/blocks/x.md" pinned="until the new release" -->
```

A program must not [fill](#filling-a-portal) a pinned portal. It can still
report that the text differs from the source. A pinned rule inside a
portal that is filled needs the same pin and text in that portal's source,
or the fill is an error.

### Where fields and the note end

Fields and the note are on the line of the marker's name. They end at the
comment's closer, or at the end of that line when the closer is on a later
line. A value whose second `"` is on a later line is therefore not a field.

### Unknown fields

A program ignores a field with a key that it does not know, and keeps the
field when it writes the file. It does not report one as an error.

## Reading a file

A program reads the lines from the top and stops at the first error that
it finds. It finds each error at the line in the table below, except
`start-without-end`, which it finds at the end of the file. So an
`overlap` is found at the end marker of the later portal, and an error on
an earlier line is reported instead of it. When one line has two errors,
the program reports the one that comes first in this list: `bad-name`,
`duplicate-name`, `bad-field`, `conflicting-source`. The program must
report the error and its line, and must not write to that file. It
can use other words for the error, as long as its documentation gives the
name from this table.

| error | when | line |
| --- | --- | --- |
| `bad-name` | a marker's name is not valid | the marker |
| `duplicate-name` | a start marker has the name of an earlier start marker | the second start marker |
| `end-without-start` | no portal with this name is open at an end marker | the end marker |
| `overlap` | a portal ends, and a portal that began before it ended inside it | the end marker of the later portal |
| `start-without-end` | the file ends while a portal is open | the start marker; the first one, if there are several |
| `bad-field` | see [The source](#the-source) | the marker |
| `conflicting-source` | see [The source](#the-source) | the marker |

A file without an error gives these facts for each portal: its name, the
lines of its text, its parent and its source. The text is the lines between
the two markers. A portal without lines is empty, and is valid.

A program can also give two more facts, for example to show where to edit
a portal:

- its fields: the key and value of each field of the start marker,
  `source` and `pinned` included;
- its note: the rest of the start marker after the last field, up to the
  closer or the end of the line, without the spaces at its two ends. A
  portal without such text has no note.

## Comparing two texts

Two texts are equal when they have the same lines after these steps:

1. Remove the spaces at the end of each line.
2. Remove the blank lines at the start and at the end of the text.

Everything else counts, such as indentation and a blank line in the middle.

## The library

A library is a directory with one portal source per file. The portal
`write-plainly` shows the file whose name without the extension is
`write-plainly`, such as `write-plainly.md`. The extension is the part from
the last `.`, because names can contain a `.`. A file without a `.` has no
extension, and its whole name is the portal's name.

- A program ignores files whose name starts with `.`, and subdirectories.
- Two files that give the same name are an error.
- A file that is not UTF-8 text is an error.
- A portal whose name has no file in the library is not an error, and a
  program that fills from the library leaves it as it is.
- A portal has an outside source when its [source](#the-source) names a
  file that is not the library's file for its name, also when the library
  has no such file. Two paths that name the same file, such as `a.md` and
  `./a.md`, do not differ.
- A program does not fill a portal with an outside source from the library.
  It leaves it as it is and says so, which is not an error. Filling a
  portal around it must [keep it](#filling-a-portal) as it is too. So
  another program can fill it in the same file.
- A program that compares with the library does not report a portal with an
  outside source as different.

A program that finds one of the two errors must report it, and must not
fill from the library. The program chooses how to report it: these errors
have no name in this specification and no line.

A program does not need a library to follow this page. The source can also
be a region of another file. This version does not say how a program fills
from the path in a marker.

## Filling a portal

A program that fills a portal replaces its text with the source, as the
source is written. In a code file, the source therefore has to hold the
comment leaders. A portal has a source in a fill when the program has a
text for it to write. A program that fills from a library has none for a
portal with an outside source ([The library](#the-library)).

- It leaves a portal alone when the text is equal to the source.
- It fills a portal before the portals inside it.
- It must not change the markers of the portal that it fills, or any line
  outside that portal. Each of these lines keeps its line ending, and a
  file that does not end with a line feed still does not.
- Each line that it writes ends as the line of the start marker does.
- The blank lines at the start and end of the old text stay, and the blank
  lines at the start and end of the source are not written.
- A portal that is empty, or holds only blank lines, has all its lines
  replaced. In a markdown file the program writes one blank line before the
  source and one after it. In any other file it writes none.

A source can contain portals, so the program checks the finished file. A
state in between can break these rules, for example while a portal moves
from one outer portal to another. When the finished file cannot follow
them, the program must report an error and leave the file as it was.

- Each portal that has a source and is not pinned in the finished file is
  equal to it, also one inside another. Two sources that give different
  texts for the same inner portal make this impossible.
- Each portal that had a source before the fill is still in the file, in
  the same place or another one.
- Each portal that was [pinned](#pinned-portals) before the fill is still
  in the file, with the same start marker line and an equal text
  ([Comparing two texts](#comparing-two-texts)). A fill can therefore add
  a pin, and cannot remove one.
- For a program that fills from a library, each portal that had an outside
  source before the fill is still in the file, with the same start marker
  line and an equal text.
- The file has no error from [Reading a file](#reading-a-file).

Filling changes the line numbers of what follows, and of the portal around
the filled one. Read the file again before you use a line number.

## Versions

This is version 2. A file does not say which version it uses.
[CHANGELOG.md](CHANGELOG.md) lists what changed, with dates.

- A later version can add fields. A program that follows an earlier version
  ignores them.
- So a field that limits what a program does, such as `pinned`, holds only
  for programs that know it: a version 1 program fills a pinned portal. Use
  only programs that follow version 2 or later on a file that has one.
- A later version must not change what a valid file of an earlier version
  means. A format that does needs another keyword than `block`.
- A correction that changes no requirement, such as a clearer sentence or
  another test case, keeps the version number.

## Test cases

A program follows this page when it passes the cases for what it does. The
files are JSON, and [`cases.schema.json`](cases.schema.json) is their JSON
Schema. Each file has the `version` of this page and a list of `cases`.

| file | input | expected |
| --- | --- | --- |
| [`cases/read.json`](cases/read.json) | `text`, and `format`: `markdown` or `code` | `portals`, or `error` with its name and `line` |
| [`cases/compare.json`](cases/compare.json) | `first` and `second` | `equal` |
| [`cases/fill.json`](cases/fill.json) | `text`, `format`, and `sources`: the text for each name | `result`, the whole new file, or `error`: `true` when the program must report an error and leave the file as it was |
| [`cases/library.json`](cases/library.json) | `files`: the text of each file in the library, by file name | `sources`: the text for each portal name, or `error`: `true` |

In `portals`, `first` and `last` are the lines of the text. For an empty
portal, `first` is `last` + 1. `parent` and `source` are `null` when there
is none. The order of the portals has no meaning. Some portals also have
`note` (`null` when there is none) or `fields` (`{}` when there are none).
A program that does not give these facts leaves them out when it compares.

A fill case is for a program that fills from a library. The library is the
directory `library` at the root of the repository, and the text for the name
`x` is in its file `x.md` when `format` is `markdown`, and `x.sh` when it is
`code`. A case cannot show that a program says what it left alone.
