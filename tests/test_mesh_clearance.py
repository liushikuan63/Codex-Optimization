import shutil
import subprocess
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
NODE = shutil.which("node")


class MeshClearanceTests(unittest.TestCase):
    def test_triangle_clearance_and_exporter_regressions(self):
        if NODE is None:
            self.skipTest("Node.js 18 or later is required for the mesh helper tests")
        version = subprocess.run([NODE, "--version"], capture_output=True, text=True, encoding="utf-8", check=True).stdout.strip()
        major = int(version.removeprefix("v").split(".")[0])
        if major < 18:
            self.skipTest(f"Node.js 18 or later is required, found {version}")
        result = subprocess.run(
            [NODE, "--test", str(ROOT / "tests" / "mesh-clearance.test.mjs")],
            capture_output=True,
            text=True,
            encoding="utf-8",
            timeout=30,
            check=False,
        )
        self.assertEqual(result.returncode, 0, (result.stdout or "") + (result.stderr or ""))


if __name__ == "__main__":
    unittest.main()
