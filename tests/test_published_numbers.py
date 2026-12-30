"""The numbers in the report and on the website must be the ones the model gives. Run with: pytest"""
import re
import sys
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from models.dcf_model import run_nazara_dcf  # noqa: E402

DCF = run_nazara_dcf(wacc=0.126)


def test_report_sensitivity_table():
    text = (ROOT / "docs/NAZARA_TECHNOLOGIES_VALUATION_REPORT.md").read_text(encoding="utf-8")
    section = text[text.index("## 7."):text.index("## 8.")]
    rows = [[float(x) for x in re.findall(r"₹([\d.]+)", line)] for line in section.splitlines() if re.match(r"\| \*\*1\d\.\d\d%", line)]
    assert rows == DCF["sensitivity_matrix"]


def test_workbook_sensitivity_table():
    book = openpyxl.load_workbook(ROOT / "reports/Nazara_Technologies_Valuation_Model.xlsx")
    rows = [list(r[1:6]) for r in book["Sensitivity Matrix"].iter_rows(values_only=True) if re.match(r"1\d\.\d\d%", str(r[0]))]
    assert rows == DCF["sensitivity_matrix"]


def test_website_headline_values():
    page = (ROOT / "index.html").read_text(encoding="utf-8")
    assert f'id="res-gordon">₹{DCF["implied_share_price_gordon"]:.2f}<' in page
    assert f'id="res-multiple">₹{DCF["implied_share_price_multiple"]:.2f}<' in page
