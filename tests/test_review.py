"""Offline regression checks. No credentials or product images required."""
import csv
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / "skills/dxm-jp-catalog/scripts/review.py"


class ReviewTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.work = Path(tmp.name)
        for name in ("规格.csv", "商品信息核对.csv"):
            shutil.copy(ROOT / "examples/demo" / name, self.work)
        self.report = self.work / "本地复核.html"

    def run_check(self, *options):
        return subprocess.run(
            [sys.executable, "-X", "utf8", str(SCRIPT), str(self.work), *options],
            capture_output=True, encoding="utf-8", timeout=20,
        )

    def test_data_only(self):
        result = self.run_check("--data-only", "--expected", "24")
        self.assertEqual(result.returncode, 0, result.stderr)
        page = self.report.read_text(encoding="utf-8")
        for text in ("24 行规格", "3 项核对", "0 项文件问题", "跳过实图校验", "待核"):
            self.assertIn(text, page)

    def test_full_mode_finds_missing_images(self):
        result = self.run_check()
        self.assertEqual(result.returncode, 1)
        self.assertIn("缺主图 BL.jpg", result.stdout)

    def test_duplicate_and_count(self):
        path = self.work / "规格.csv"
        with path.open(encoding="utf-8-sig", newline="") as f:
            rows = list(csv.reader(f))
        rows[2] = rows[1]
        with path.open("w", encoding="utf-8", newline="") as f:
            csv.writer(f).writerows(rows)
        result = self.run_check("--data-only", "--expected", "25")
        self.assertEqual(result.returncode, 1)
        for text in ("SKU 为空或重复", "规格为空或重复", "预期 25 行"):
            self.assertIn(text, result.stdout)

    def test_missing_evidence_and_safe_html(self):
        path = self.work / "商品信息核对.csv"
        data = path.read_text(encoding="utf-8-sig").replace("缺证", "").replace("材质", "<demo>")
        path.write_text(data, encoding="utf-8")
        result = self.run_check("--data-only")
        self.assertEqual(result.returncode, 1)
        self.assertIn("核对记录不完整", result.stdout)
        self.assertIn("&lt;demo&gt;", self.report.read_text(encoding="utf-8"))

    def test_preserve_existing_report(self):
        self.report.write_text("previous", encoding="utf-8")
        self.assertNotEqual(self.run_check("--data-only").returncode, 0)
        self.assertEqual(self.report.read_text(encoding="utf-8"), "previous")
