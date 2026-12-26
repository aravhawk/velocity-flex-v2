"""Exercise the release commands in disposable copies with the KiCad 9 toolchain."""

import csv
import json
import math
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from zipfile import ZipFile

from tools.fit import Board, section

ROOT = Path(__file__).resolve().parents[1]
NAME = "velocity-flex-v2"
PYTHON = os.environ.get("KICAD_PYTHON", sys.executable)


class FitTests(unittest.TestCase):
    def test_half_turn_contact(self):
        board = Board(hinge=math.pi * 3.06 + 1, parts=3)
        with self.assertRaisesRegex(ValueError, "touch"):
            section(board, 3, 0.5)

    def test_nonfinite_dimensions(self):
        for value in (math.inf, math.nan):
            with (
                self.subTest(value=value),
                self.assertRaisesRegex(ValueError, "finite"),
            ):
                section(Board(backing=value), 3, 0.5)

    def test_half_turn_clearance(self):
        board = Board(hinge=math.pi * 3.06 + 1)
        turn, _, _, gap, _ = section(board, 3, 0.5)
        self.assertEqual(turn, 180)
        self.assertAlmostEqual(gap, 0.4)


class OrderTests(unittest.TestCase):
    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        (self.root / "tools").mkdir()
        shutil.copy(ROOT / "design.json", self.root)
        self.fab = self.root / "fab"
        self.fab.mkdir()
        self.outputs = [self.fab / name for name in ("BOM.csv", "priced.csv")]
        for path in self.outputs:
            path.write_text("previous order\n")

    def order(self, **changes):
        with (ROOT / "tools/lcsc.csv").open() as src:
            rows = list(csv.DictReader(src))
        rows[-1].update(changes)
        with (self.root / "tools/lcsc.csv").open("w", newline="") as dst:
            writer = csv.DictWriter(dst, fieldnames=rows[0].keys())
            writer.writeheader()
            writer.writerows(rows)
        return subprocess.run(
            [PYTHON, ROOT / "tools/bom.py"],
            cwd=self.root,
            capture_output=True,
            text=True,
        )

    def test_snapshot(self):
        result = self.order()
        self.assertEqual(result.returncode, 0, result.stderr)
        for path in self.outputs:
            self.assertEqual(path.read_bytes(), (ROOT / "fab" / path.name).read_bytes())

    def test_failed_order_preserves_both_files(self):
        result = self.order(stock="0")
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(
            [p.read_text() for p in self.outputs], ["previous order\n"] * 2
        )

    def test_invalid_prices(self):
        for tiers in ("1=NaN", "1=Infinity", "1=-1", "1=2 1=1"):
            with self.subTest(tiers=tiers):
                self.assertNotEqual(self.order(tiers=tiers).returncode, 0)

    def test_order_constraints(self):
        for changes in (
            {"multiple": "0"},
            {"multiple": "-1", "tiers": "1=2"},
            {"min": "-1"},
        ):
            with self.subTest(**changes):
                result = self.order(**changes)
                self.assertNotEqual(result.returncode, 0)
                self.assertNotIn("ZeroDivisionError", result.stderr)


class ReleaseTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.project = shutil.copytree(
            ROOT,
            Path(temp.name) / "project",
            ignore=shutil.ignore_patterns(".git", "build", "__pycache__", ".*_cache"),
        )
        subprocess.run(
            ["tools/release.sh"],
            cwd=cls.project,
            check=True,
            env={**os.environ, "KICAD_PYTHON": PYTHON},
        )

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = shutil.copytree(self.project, Path(temp.name) / "case")
        self.archive = self.root / f"fab/{NAME}-gerbers.zip"
        self.plots = self.root / "build/plots"

    def rejected(self, *args):
        previous = self.archive.read_bytes()
        result = subprocess.run(
            [PYTHON, *args], cwd=self.root, capture_output=True, text=True
        )
        self.assertNotEqual(result.returncode, 0, result.stdout)
        self.assertEqual(self.archive.read_bytes(), previous)

    def test_release_outputs(self):
        for name in ("reports/export.txt", "reports/fit.txt", "fab/CPL.csv"):
            self.assertEqual(
                (ROOT / name).read_bytes(), (self.root / name).read_bytes()
            )
        with (
            ZipFile(self.archive) as actual,
            ZipFile(ROOT / "fab" / self.archive.name) as expected,
        ):
            self.assertCountEqual(actual.namelist(), expected.namelist())
            self.assertIsNone(actual.testzip())

    def test_optimized_audit(self):
        self.rejected("-O", "tools/check.py")

    def test_optimized_release(self):
        report = self.root / "reports/fit.txt"
        report.write_text("previous fit")
        result = subprocess.run(
            ["tools/release.sh"],
            cwd=self.root,
            capture_output=True,
            env={**os.environ, "KICAD_PYTHON": PYTHON, "PYTHONOPTIMIZE": "1"},
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertEqual(report.read_text(), "previous fit")

    def test_inexact_five_board_quantity(self):
        for name in ("BOM.csv", "priced.csv"):
            path = self.root / "fab" / name
            path.write_text(path.read_text().replace(",1,5,5", ",1,6,5", 1))
        self.rejected("tools/check.py")

    def test_changed_plot_during_packaging(self):
        path = self.plots / f"{NAME}-F_Paste.gtp"
        audited = path.read_bytes()
        # Simulate a second exporter replacing the file as ZIP creation begins.
        subprocess.run(
            [
                PYTHON,
                "-c",
                """
import runpy, sys, zipfile
from pathlib import Path
sys.path.insert(0, "tools")
class ConcurrentExport(zipfile.ZipFile):
    def __init__(self, file, mode="r", *args, **kwargs):
        if mode == "w":
            Path(sys.argv[1]).write_bytes(b"M02*")
        super().__init__(file, mode, *args, **kwargs)
zipfile.ZipFile = ConcurrentExport
runpy.run_path("tools/check.py")
""",
                path,
            ],
            cwd=self.root,
            check=True,
            capture_output=True,
        )
        self.assertEqual(path.read_bytes(), b"M02*")
        with ZipFile(self.archive) as archive:
            self.assertEqual(archive.read(path.name), audited)

    def test_reversed_mask_polarity(self):
        path = self.plots / f"{NAME}-F_Mask.gts"
        path.write_text(
            path.read_text().replace("FilePolarity,Negative", "FilePolarity,Positive")
        )
        self.rejected("tools/check.py")

    def test_duplicate_job_entry(self):
        path = self.plots / f"{NAME}-job.gbrjob"
        job = json.loads(path.read_text())
        job["FilesAttributes"].append(job["FilesAttributes"][0])
        path.write_text(json.dumps(job))
        self.rejected("tools/check.py")

    def test_wrong_copper_layer(self):
        shutil.copy(self.plots / f"{NAME}-F_Cu.gtl", self.plots / f"{NAME}-B_Cu.gbl")
        self.rejected("tools/check.py")

    def test_substituted_plot(self):
        path = self.plots / f"{NAME}-job.gbrjob"
        job = json.loads(path.read_text())
        job["FilesAttributes"][0]["Path"] = "old.gtl"
        shutil.copy(self.plots / f"{NAME}-F_Cu.gtl", self.plots / "old.gtl")
        path.write_text(json.dumps(job))
        self.rejected("tools/check.py")

    def test_failed_integrity_check_keeps_last_archive(self):
        with ZipFile(self.archive, "a") as archive:
            archive.comment = b"previous release"
        self.rejected(
            "-c",
            "import runpy, sys, zipfile; sys.path.insert(0, 'tools'); "
            "zipfile.ZipFile.testzip = lambda self: 'bad member'; "
            "runpy.run_path('tools/check.py')",
        )
