"""Verify school-payment-provider-receipt through the installed command."""
import json
import subprocess
import tempfile
import unittest
from pathlib import Path


class CommandTests(unittest.TestCase):
    """Compare command results with independently specified cases."""

    def test_examples(self):
        """Check valid outputs and diagnostic failures through JSON and process status."""
        cases = [('two provider formats', {'order': 'school-22', 'responses': {'bank': {'invoice_url': 'https://bank.invalid/i/22', 'pdf_url': 'https://bank.invalid/r/22'}, 'wallet': {'checkout': {'link': 'https://wallet.invalid/i/22'}}}}, {'results': [{'provider': 'bank', 'order': 'school-22', 'payment_url': 'https://bank.invalid/i/22', 'receipt_url': 'https://bank.invalid/r/22'}, {'provider': 'wallet', 'order': 'school-22', 'payment_url': 'https://wallet.invalid/i/22'}]}, None), ('explicit decline', {'order': 'school-22', 'responses': {'bank': {'invoice_url': 'https://bank.invalid/i/22', 'pdf_url': 'https://bank.invalid/r/22'}, 'wallet': {'declined': 'limit'}}}, {'results': [{'provider': 'bank', 'order': 'school-22', 'payment_url': 'https://bank.invalid/i/22', 'receipt_url': 'https://bank.invalid/r/22'}, {'provider': 'wallet', 'order': 'school-22', 'error': 'declined', 'reason': 'limit'}]}, None), ('bank without optional PDF', {'order': 'school-22', 'responses': {'bank': {'invoice_url': 'https://bank.invalid/i/22'}, 'wallet': {'checkout': {'link': 'https://wallet.invalid/i/22'}}}}, {'results': [{'provider': 'bank', 'order': 'school-22', 'payment_url': 'https://bank.invalid/i/22'}, {'provider': 'wallet', 'order': 'school-22', 'payment_url': 'https://wallet.invalid/i/22'}]}, None)]
        with tempfile.TemporaryDirectory() as work:
            scenario = Path(work) / "scenario.json"
            for name, payload, expected, diagnostic in cases:
                with self.subTest(case=name):
                    scenario.write_text(json.dumps(payload), encoding="utf-8")
                    result = subprocess.run(["school-payment-provider-receipt", scenario], capture_output=True,
                                            text=True, timeout=8)
                    if diagnostic is None:
                        self.assertEqual(result.returncode, 0, result.stderr)
                        self.assertEqual(json.loads(result.stdout), expected)
                    else:
                        self.assertEqual(result.returncode, 2)
                        self.assertEqual(result.stdout, "")
                        self.assertIn(diagnostic, result.stderr)
