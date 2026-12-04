#!/usr/bin/env python3
import io
import importlib.util
from pathlib import Path
import sys
import unittest
from contextlib import redirect_stdout, redirect_stderr

spec = importlib.util.spec_from_file_location('census_stream', Path(__file__).with_name('census_stream.py'))
module = importlib.util.module_from_spec(spec)
spec.loader.exec_module(module)
stream = module.stream


class StreamTest(unittest.TestCase):
    def test_success_retains_and_prints_both_streams(self):
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            result = stream([sys.executable, '-u', '-c',
                             'import sys; print("seed 0"); print("notice", file=sys.stderr)'], 5)
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout, 'seed 0\n')
        self.assertEqual(result.stderr, 'notice\n')
        self.assertEqual(out.getvalue(), result.stdout)
        self.assertEqual(err.getvalue(), result.stderr)

    def test_timeout_keeps_partial_output(self):
        import subprocess
        out, err = io.StringIO(), io.StringIO()
        with redirect_stdout(out), redirect_stderr(err):
            with self.assertRaises(subprocess.TimeoutExpired) as raised:
                stream([sys.executable, '-u', '-c',
                        'import time,sys; print("seed 0"); print("notice", file=sys.stderr); time.sleep(10)'], 0.5)
        self.assertEqual(out.getvalue(), 'seed 0\n')
        self.assertEqual(err.getvalue(), 'notice\n')
        self.assertEqual(raised.exception.stdout, 'seed 0\n')
        self.assertEqual(raised.exception.stderr, 'notice\n')


if __name__ == '__main__':
    unittest.main()
