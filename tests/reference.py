"""Runs the cases against factcheck, the reference implementation, with the
tests that factcheck has for them:

    python3 tests/reference.py <factcheck checkout>

tests/reference_gaps.json names each case that factcheck fails, with the
reason. The run fails when another case fails, and when a listed case passes,
so the list stays true. The read and compare cases run in factcheck's own
tests. A fill case runs `fix-portals` here, because factcheck's test puts the
library in another place than the case says. Library cases are not run."""
import importlib
import json
import os
import pathlib
import subprocess
import sys
import tempfile
import unittest

ROOT = pathlib.Path(__file__).resolve().parents[1]
TESTS = {'read': 'Read', 'compare': 'Compare'}


def run_test(module, test, case):
    """What is wrong when factcheck's test class `test` runs `case`."""
    asked = []
    module.cases = lambda name: asked.append(name) or [case]
    result = unittest.TestResult()
    unittest.defaultTestLoader.loadTestsFromTestCase(
        getattr(module, test)).run(result)
    # Without these, a skipped test or a renamed helper in factcheck would
    # look like a pass.
    if not asked or not result.testsRun or result.skipped:
        raise RuntimeError(f'{test}: {case["name"]!r} was not run')
    return [trace for _, trace in result.errors + result.failures]


def run_fill(checkout, case):
    """What is wrong when `fix-portals` fills the page of `case`."""
    suffix = 'md' if case['format'] == 'markdown' else 'sh'
    with tempfile.TemporaryDirectory() as folder:
        top = pathlib.Path(folder)
        (top / '.agents').mkdir()
        (top / 'library').mkdir()
        (top / '.agents' / 'factcheck').write_text('[portals]\ndir = "library"\n')
        for name, text in case['sources'].items():
            (top / 'library' / f'{name}.{suffix}').write_bytes(text.encode())
        page = top / f'page.{suffix}'
        page.write_bytes(case['text'].encode())
        done = subprocess.run(
            [sys.executable, '-m', 'factcheck', 'fix-portals', page.name,
             '--root', str(top)], cwd=top, capture_output=True, text=True,
            env={**os.environ, 'PYTHONPATH': str(checkout)})
        written = page.read_bytes().decode()
    # Python also exits 1 on a crash, which must not count as the error that
    # a case expects, or as a failure that the list of gaps covers.
    if 'Traceback' in done.stderr:
        raise RuntimeError(f'{case["name"]!r}: factcheck crashed\n{done.stderr}')
    expected = case.get('result', case['text'])
    said = 'error' not in case or done.stdout.strip()
    if (done.returncode == (1 if 'error' in case else 0) and written == expected
            and said):
        return []
    return [f'exit {done.returncode}, page {written!r}, expected {expected!r}'
            f'\n{done.stdout}{done.stderr}']


def main(checkout):
    checkout = pathlib.Path(checkout).resolve()
    sys.path.insert(0, str(checkout))
    module = importlib.import_module('tests.test_text_portal')
    gaps = json.loads((ROOT / 'tests' / 'reference_gaps.json')
                      .read_text(encoding='utf-8'))
    wrong, run = [], 0
    for kind in ('read', 'compare', 'fill'):
        path = ROOT / 'cases' / f'{kind}.json'
        listed = gaps.get(kind, {})
        seen = set()
        for case in json.loads(path.read_text(encoding='utf-8'))['cases']:
            seen.add(case['name'])
            run += 1
            # A program that does not give these leaves them out (SPEC.md,
            # "Test cases").
            for portal in case.get('portals', []):
                portal.pop('note', None)
                portal.pop('fields', None)
            problems = (run_fill(checkout, case) if kind == 'fill'
                        else run_test(module, TESTS[kind], case))
            if problems and case['name'] not in listed:
                wrong.append(f'{kind}: {case["name"]!r} fails\n{problems[0]}')
            elif not problems and case['name'] in listed:
                wrong.append(f'{kind}: {case["name"]!r} passes; remove it '
                             f'from reference_gaps.json')
        wrong += [f'{kind}: reference_gaps.json names {name!r}, which is '
                  f'not a case' for name in set(listed) - seen]
    for line in wrong:
        print(line)
    print(f'{run} cases run, the library cases not run, {len(wrong)} problems')
    return 1 if wrong else 0


if __name__ == '__main__':
    sys.exit(main(*sys.argv[1:]))
