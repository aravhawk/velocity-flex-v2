import os
import subprocess
import tempfile
import unittest
from pathlib import Path


class RouterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(temp.cleanup)
        cls.router = Path(temp.name) / "router"
        source = Path(__file__).resolve().parents[1] / "tools/router.cpp"
        subprocess.run(
            [os.environ.get("CXX", "c++"), "-std=c++20", source, "-o", cls.router],
            check=True,
        )

    def setUp(self):
        temp = tempfile.TemporaryDirectory()
        self.addCleanup(temp.cleanup)
        self.root = Path(temp.name)
        self.build = self.root / "build"
        self.build.mkdir()
        (self.build / "pads").write_text("R1.1 A 5 5 0.5 0.5 0\n")
        (self.build / "fixed").write_text("A 0 5 5 5.1 5 0.1\n")
        (self.build / "groups").write_text("A 0 0 1 100 100 0\nA 0 0 1 120 100 0\n")
        self.routes = self.build / "routes"
        self.routes.write_text("old routes\n")

    def route(self):
        return subprocess.run(
            [self.router], cwd=self.root, capture_output=True, text=True, timeout=10
        )

    def failed(self):
        result = self.route()
        self.assertGreater(result.returncode, 0, result.stderr)
        self.assertEqual(self.routes.read_text(), "old routes\n")

    def test_connected(self):
        result = self.route()
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(self.routes.read_text(), "A 0 6 5 5 5 0.1\n")

    def test_missing_inputs(self):
        for name in ("groups", "pads", "fixed"):
            with self.subTest(name=name):
                path = self.build / name
                original = path.read_bytes()
                path.unlink()
                try:
                    self.failed()
                finally:
                    path.write_bytes(original)

    def test_truncated_group(self):
        (self.build / "groups").write_text("A 0 0 2 100 100 0\n")
        self.failed()

    def test_truncated_obstacles(self):
        for name in ("pads", "fixed"):
            with self.subTest(name=name):
                path = self.build / name
                original = path.read_text()
                path.write_text(original + "A 0 1\n")
                try:
                    self.failed()
                finally:
                    path.write_text(original)

    def test_no_escape(self):
        # The second group is inside the forbidden flex hinge.
        (self.build / "groups").write_text("A 0 0 1 100 100 0\nA 0 0 1 400 100 0\n")
        self.failed()

    def test_unresolved_conflicts(self):
        # Two nets have coincident endpoints, so no iteration can separate them.
        # Bound the search to this small rectangle on both layers.
        (self.build / "pads").write_text(
            "P.1 - 6 4 5 1 1\nP.2 - 6 6 5 1 1\nP.3 - 4 5 1 2 1\nP.4 - 8 5 1 2 1\n"
        )
        with (self.build / "groups").open("a") as stream:
            stream.write("B 0 0 1 120 100 0\nB 0 0 1 140 100 0\n")
        self.failed()

    def test_output_failure(self):
        self.routes.unlink()
        self.routes.mkdir()
        result = self.route()
        self.assertGreater(result.returncode, 0, result.stderr)
