import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest


class CompareTests(unittest.TestCase):
    def test_group_across_exports(self):
        with tempfile.TemporaryDirectory() as directory:
            a, b = [Path(directory, name) for name in ("early.pgn", "late.pgn")]
            a.write_text('[White "Анна"]\n\n1. e4 e5 2. Nf3 *\n', encoding="utf-8-sig")
            b.write_text('[White "Anna"]\n\n1. e4 {note} (1. d4 d5) e5 2. Nf3 *\n\n'
                         '[White "Other"]\n\n1. e4 c5 *\n\n[White "Empty"]\n\n*\n', encoding="utf-8")
            command = [sys.executable, str(Path(__file__).with_name("twins.py")), str(a), str(b)]
            report = json.loads(subprocess.check_output(command))
            self.assertEqual((report["games"], report["empty"]), (4, 1))
            self.assertEqual([[r["white"] for r in group] for group in report["groups"]], [["Анна", "Anna"]])
            self.assertEqual([r["annotations"] for r in report["groups"][0]], [
                {"comments": 0, "variations": 0, "symbols": 0},
                {"comments": 1, "variations": 1, "symbols": 0},
            ])
            b.write_text('[White "Bad"]\n\n1. e5 *\n', encoding="utf-8")
            self.assertEqual(subprocess.run(command, capture_output=True).returncode, 2)
