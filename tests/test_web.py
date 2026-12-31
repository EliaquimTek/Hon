from decimal import Decimal
from io import BytesIO
from unittest import TestCase
from unittest.mock import patch

from app import EXAMPLES, app


class WebAudit(TestCase):
    def setUp(self):
        self.client = app.test_client()

    def files(self):
        return {key: (BytesIO((EXAMPLES / name).read_bytes()), name)
                for key, name in (("a", "a.csv"), ("b", "b.csv"), ("market", "mercado.json"))}

    def send(self, files):
        return self.client.post("/api/audit", data=files, headers={"X-Hon": "local"})

    def test_month(self):
        report = self.client.get("/api/demo/month").get_json()
        self.assertEqual(len(report["points"]), 30)
        self.assertEqual(report["points"][-1][1:], report["returns"])
        self.assertEqual(len(report["changes"]), 3)
        self.assertAlmostEqual(sum(Decimal(c["impact"]) for c in report["changes"]),
                               Decimal(report["gap"]), places=10)
        self.assertEqual(round(Decimal(report["gap"]), 6), Decimal("-1.268437"))

    def test_file_comparison(self):
        report = self.send(self.files()).get_json()
        self.assertEqual(report, self.client.get("/api/demo/fee").get_json())
        self.assertEqual(report["changes"][0]["a"][0]["id_origen"], "fila_2")
        self.assertEqual(round(Decimal(report["gap"]), 6), Decimal("0.100080"))

    def test_control(self):
        control = self.client.get("/api/demo/same").get_json()
        self.assertEqual(control["changes"], [])
        self.assertEqual(Decimal(control["gap"]), 0)

    @patch("nvidia.urlopen")
    def test_no_pdf_without_consent(self, send):
        files = self.files()
        files["a"] = (BytesIO(b"test"), "test.pdf")
        self.assertEqual(self.send(files).status_code, 400)
        send.assert_not_called()

    @patch("pipeline.registrar_cuarentena")
    def test_no_quarantine_log(self, log):
        files = self.files()
        files["a"] = (BytesIO((EXAMPLES / "a.csv").read_bytes().replace(b"200,", b"333,")), "bad.csv")
        result = self.send(files)
        self.assertEqual(result.status_code, 400)
        self.assertIn("R1", result.get_json()["error"])
        log.assert_not_called()

    def test_block_external_requests(self):
        self.assertEqual(self.client.post("/api/audit").status_code, 403)
        self.assertEqual(self.client.post("/api/audit", headers={
            "Origin": "https://example.com", "X-Hon": "local"}).status_code, 403)
        self.assertEqual(self.client.get("/", headers={"Host": "example.com"}).status_code, 400)
