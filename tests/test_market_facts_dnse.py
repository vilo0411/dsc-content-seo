"""market_facts DNSE MCP ingest: fundamentals, business results, price fallback, verify."""
import contextlib
import io
import json
import sys
import tempfile
import time
import unittest
from pathlib import Path
from unittest import mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import market_facts as mf  # noqa: E402

FIN_INDEX = {"data": {"companyType": "Sản xuất", "indexes": {
    "eps": {"tooltip": "x", "value": 3000.0},
    "bookValue": {"value": 20000.0},
    "roe": {"value": 0.15},
    "dividendRatio": {"value": 10},
    "dividendYield": {"value": 0.01},
    "pe": {"tooltip": "no value"},
}}, "disclaimer": "x"}

BIZ = {"data": {"result": {"data": [{"label": "Doanh thu thuần", "y": [10.0, -5.0]}],
                           "unit": "%", "x": ["Q2/2026", "Q3/2026"]}}, "disclaimer": "x"}


def price(n=40, close=30.0):
    now = int(time.time())
    t = [now - 86400 * (n - i) for i in range(n)]
    return {"data": {"t": t, "o": [close] * n, "h": [close] * n, "l": [close] * n,
                     "c": [close] * n, "v": [1000] * n}, "disclaimer": "x"}


def down(_url):
    raise mf.SourceDown("offline")


class DnseIngest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        patches = [mock.patch.object(mf, "CACHE", Path(self.tmp.name) / "market-cache.json"),
                   mock.patch.object(mf, "_get", down)]
        for p in patches:
            p.start()
            self.addCleanup(p.stop)
        self.addCleanup(self.tmp.cleanup)

    def test_fin_index_keeps_numbers_only(self):
        msg = mf.ingest(json.dumps(FIN_INDEX), "abc", None)
        self.assertIn("ABC", msg)
        vals = mf.load_cache()["fund"]["ABC"]["index"]["values"]
        self.assertEqual(vals["eps"], 3000.0)
        self.assertNotIn("pe", vals)

    def test_derived_ratios_use_dnse_price_when_source_down(self):
        mf.ingest(json.dumps(FIN_INDEX), "ABC", None)
        mf.ingest(json.dumps(price(close=30.0)), "ABC", None)
        f = mf.fundamentals("ABC", mf.load_cache())
        self.assertAlmostEqual(f["values"]["pe"], 10.0)            # 30.000 / 3.000
        self.assertAlmostEqual(f["values"]["pb"], 1.5)             # 30.000 / 20.000
        self.assertAlmostEqual(f["values"]["dividendYield"], 1000 / 30000)
        self.assertIn("pe", f["derived"])

    def test_history_falls_back_to_dnse_and_tags_source(self):
        mf.ingest(json.dumps(price()), "ABC", None)
        s = mf.summarise("ABC", mf.history("ABC", 20))
        self.assertEqual(s["source"], "DNSE")
        self.assertIn("[DNSE]", mf.fmt_summary(s))

    def test_business_result_and_brief_section(self):
        mf.ingest(json.dumps(FIN_INDEX), "ABC", None)
        mf.ingest(json.dumps(BIZ), "ABC", "business_result")
        lines = "\n".join(mf.fmt_fundamentals("ABC", mf.load_cache()))
        self.assertIn("BUSINESS_RESULT", lines)
        self.assertIn("Q3/2026", lines)
        self.assertIn("ROE 15.0%", lines)

    def test_missing_fundamentals_prints_hint(self):
        self.assertIn("financial_get_index", mf.fmt_fundamentals("XYZ", mf.load_cache())[0])

    def test_unknown_payload_rejected(self):
        with self.assertRaises(ValueError):
            mf.ingest('{"data": {"foo": 1}, "disclaimer": "x"}', "ABC", None)

    def test_verify_flags_wrong_roe_but_skips_dated_sentence(self):
        mf.ingest(json.dumps(FIN_INDEX), "ABC", None)
        art = Path(self.tmp.name) / "a.md"
        art.write_text("Cổ phiếu ABC có ROE khoảng 25%. ROE của ABC năm 2022 đạt 25%.\n"
                       "ABC duy trì ROE 15%.\n"
                       "Giá trị sổ sách (P/B) của ABC giảm vì khoản trích lập 7.000 tỷ đồng.\n",
                       encoding="utf-8")
        buf = io.StringIO()
        with mock.patch.object(mf, "listed_symbols", side_effect=mf.SourceDown("x")), \
                contextlib.redirect_stdout(buf):
            rc = mf.verify_file(art, as_json=True)
            findings = json.loads(buf.getvalue())["findings"]
        fund = [f for f in findings if f["check"] == "FACT-fundamental"]
        self.assertEqual(len(fund), 1)
        self.assertIn("25", fund[0]["message"])
        self.assertEqual(rc, 0)  # MINOR never fails the gate


    def test_market_overview_brief_and_vnindex_pe_check(self):
        ov = {"data": {"assessments": {"htmlContent": "<div>Vnindex <b>+4%</b></div>"},
                       "mentalities": {"currentSession": 15, "tradingDate": "2026-12-01T00:00:00Z"},
                       "valuations": {"peAverage10Years": 13.88, "standardDeviation10Years": 3.85,
                                      "peHistory": [{"pe": 10.5, "tradingDate": "2026-11-30T00:00:00Z"}]}},
              "disclaimer": "x"}
        mf.ingest(json.dumps(ov), "VNINDEX", None)
        lines = "\n".join(mf.fmt_market(mf.load_cache()))
        self.assertIn("P/E VN-Index 10.50", lines)
        self.assertIn("Vnindex +4%", lines)
        art = Path(self.tmp.name) / "b.md"
        art.write_text("Hiện P/E của VN-Index quanh 15 lần.\n", encoding="utf-8")
        buf = io.StringIO()
        with mock.patch.object(mf, "listed_symbols", side_effect=mf.SourceDown("x")), \
                contextlib.redirect_stdout(buf):
            mf.verify_file(art, as_json=True)
        checks = [f["check"] for f in json.loads(buf.getvalue())["findings"]]
        self.assertIn("FACT-fundamental", checks)

    def test_rsi_extremes(self):
        up = [float(i) for i in range(1, 30)]
        self.assertEqual(mf.rsi_series(up)[-1], 100.0)
        self.assertIsNone(mf.rsi_series(up)[5])
        down_ = [float(i) for i in range(30, 1, -1)]
        self.assertAlmostEqual(mf.rsi_series(down_)[-1], 0.0)


if __name__ == "__main__":
    unittest.main()
