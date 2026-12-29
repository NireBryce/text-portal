"""Checks that the test cases, their schema and the error table of the
specification agree. It does not implement the format. The standard library
has no JSON Schema validator, so `problems` checks the keywords that
cases.schema.json uses, and fails on one that it does not know."""
import json
import pathlib
import re
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
SCHEMA = json.loads((ROOT / 'cases.schema.json').read_text(encoding='utf-8'))
KINDS = ('read', 'compare', 'fill')
TYPES = {'object': dict, 'array': list, 'string': str, 'boolean': bool,
         'integer': int, 'null': type(None)}
KNOWN = {'$schema', '$defs', '$ref', 'title', 'type', 'enum', 'const',
         'minimum', 'required', 'properties', 'additionalProperties',
         'items', 'oneOf'}


def cases(kind):
    path = ROOT / 'cases' / f'{kind}.json'
    return json.loads(path.read_text(encoding='utf-8'))['cases']


def has_type(value, name):
    if name == 'integer' and isinstance(value, bool):
        return False
    return isinstance(value, TYPES[name])


def problems(value, schema, where='$'):
    """The ways in which `value` does not follow `schema`."""
    unknown = set(schema) - KNOWN
    if unknown:
        raise AssertionError(f'{where}: unknown keywords {sorted(unknown)}')
    found = []
    if '$ref' in schema:
        found += problems(value, SCHEMA['$defs'][schema['$ref'].split('/')[-1]],
                          where)
    names = schema.get('type', [])
    names = [names] if isinstance(names, str) else names
    if names and not any(has_type(value, name) for name in names):
        return found + [f'{where}: not of type {names}']
    if 'enum' in schema and value not in schema['enum']:
        found.append(f'{where}: {value!r} is not one of the values')
    if 'const' in schema and value != schema['const']:
        found.append(f'{where}: not {schema["const"]!r}')
    if 'minimum' in schema and value < schema['minimum']:
        found.append(f'{where}: too small')
    if isinstance(value, dict):
        found += [f'{where}: no {key!r}' for key in schema.get('required', ())
                  if key not in value]
        more = schema.get('additionalProperties', True)
        for key, item in value.items():
            if key in schema.get('properties', {}):
                found += problems(item, schema['properties'][key],
                                  f'{where}.{key}')
            elif more is False:
                found.append(f'{where}: unknown key {key!r}')
            elif isinstance(more, dict):
                found += problems(item, more, f'{where}.{key}')
    if isinstance(value, list) and 'items' in schema:
        for index, item in enumerate(value):
            found += problems(item, schema['items'], f'{where}[{index}]')
    if 'oneOf' in schema:
        fits = sum(not problems(value, option, where)
                   for option in schema['oneOf'])
        if fits != 1:
            found.append(f'{where}: fits {fits} of the options, not 1')
    return found


class Cases(unittest.TestCase):
    def test_every_file_follows_the_schema(self):
        for kind in KINDS:
            path = ROOT / 'cases' / f'{kind}.json'
            whole = json.loads(path.read_text(encoding='utf-8'))
            self.assertEqual(problems(whole, SCHEMA), [], kind)
            for case in whole['cases']:
                with self.subTest(kind=kind, case=case['name']):
                    self.assertEqual(problems(case, SCHEMA['$defs'][kind]), [])

    def test_a_wrong_case_does_not_follow_the_schema(self):
        case = cases('read')[1]
        for change in ({'format': 'html'}, {'text': 1}, {'extra': 1},
                       {'error': {'name': 'overlap', 'line': 1}}):
            with self.subTest(change=change):
                self.assertNotEqual(
                    problems({**case, **change}, SCHEMA['$defs']['read']), [])

    def test_names_are_unique(self):
        for kind in KINDS:
            names = [case['name'] for case in cases(kind)]
            self.assertEqual(len(names), len(set(names)), kind)

    def test_every_error_is_in_the_specification_and_has_a_case(self):
        errors = SCHEMA['$defs']['read']['properties']['error']['properties'][
            'name']['enum']
        text = (ROOT / 'SPEC.md').read_text(encoding='utf-8')
        section = text.split('## Reading a file')[1].split('\n## ')[0]
        self.assertEqual(
            sorted(re.findall(r'^\| `([a-z-]+)` \|', section, re.M)),
            sorted(errors))
        self.assertEqual({case['error']['name'] for case in cases('read')
                          if 'error' in case}, set(errors))

    def test_the_version_is_the_same_everywhere(self):
        title = (ROOT / 'SPEC.md').read_text(encoding='utf-8').split('\n')[0]
        version = int(re.search(r'version (\d+)$', title)[1])
        self.assertEqual(SCHEMA['properties']['version']['const'], version)


if __name__ == '__main__':
    unittest.main()
