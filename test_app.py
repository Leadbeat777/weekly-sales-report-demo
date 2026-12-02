import io
import unittest
from types import SimpleNamespace

from app import app, generate_report
from email_drafter import draft_follow_up


class ReportTests(unittest.TestCase):
    def test_generate_report_totals_and_region_ranking(self):
        csv_file = io.BytesIO(
            b"date,product,region,units,revenue\n"
            b"2026-11-24,Rice,Nairobi,10,1000\n"
            b"2026-11-25,Sugar,Nakuru,5,750\n"
        )
        file_storage = SimpleNamespace(stream=csv_file)
        report = generate_report(file_storage)

        self.assertEqual(report["revenue"], "1,750.00")
        self.assertEqual(report["units"], "15")
        self.assertEqual(report["top_region"], "Nairobi")
        self.assertEqual(report["period"], "2026-11-24 to 2026-11-25")

    def test_missing_csv_column_is_rejected(self):
        csv_file = io.BytesIO(b"date,product,units,revenue\n")
        file_storage = SimpleNamespace(stream=csv_file)

        with self.assertRaises(ValueError):
            generate_report(file_storage)

    def test_home_page_loads(self):
        client = app.test_client()
        response = client.get("/")
        self.assertEqual(response.status_code, 200)
        self.assertIn(b"Weekly Sales Report", response.data)


class EmailDrafterTests(unittest.TestCase):
    def test_follow_up_uses_only_provided_details(self):
        draft = draft_follow_up(
            "Amina",
            "Acme Ltd",
            "the sales report",
            "Could you share the latest CSV?",
        )

        self.assertIn("Hi Amina,", draft)
        self.assertIn("sales report at Acme Ltd", draft)
        self.assertIn("Could you share the latest CSV?", draft)
        self.assertIn("[Your name]", draft)


if __name__ == "__main__":
    unittest.main()
