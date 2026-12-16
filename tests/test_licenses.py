"""Tests for the license classifier and scope rules in scripts/licenses.py.

    python3 -m unittest discover tests
"""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "scripts"))
import licenses  # noqa: E402


class ClassifyTests(unittest.TestCase):
    def test_single_licenses(self):
        self.assertEqual(licenses.classify("MIT"), "permissive")
        self.assertEqual(licenses.classify("MPL-2.0"), "weak copyleft")
        self.assertEqual(licenses.classify("GPL-3.0-only"), "strong copyleft")
        self.assertEqual(licenses.classify(""), "unknown")
        self.assertEqual(licenses.classify("LicenseRef-Proprietary"), "unknown")

    def test_or_takes_the_most_permissive_option(self):
        self.assertEqual(licenses.classify("MIT OR GPL-3.0-only"), "permissive")

    def test_and_takes_the_most_restrictive_term(self):
        self.assertEqual(licenses.classify("MIT AND GPL-3.0-only"), "strong copyleft")

    def test_parentheses_group_before_and(self):
        # Regression: this used to split on OR first and come out permissive.
        self.assertEqual(licenses.classify("(MIT OR Apache-2.0) AND GPL-3.0-only"), "strong copyleft")
        self.assertEqual(licenses.classify("GPL-3.0-only AND (MIT OR Apache-2.0)"), "strong copyleft")

    def test_and_binds_tighter_than_or(self):
        self.assertEqual(licenses.classify("MIT OR Apache-2.0 AND GPL-3.0-only"), "permissive")
        self.assertEqual(licenses.classify("GPL-3.0-only AND MIT OR GPL-2.0-only"), "strong copyleft")

    def test_with_exception_is_classed_as_its_license(self):
        self.assertEqual(licenses.classify("GPL-2.0-only WITH Classpath-exception-2.0"), "strong copyleft")
        self.assertEqual(licenses.classify("Apache-2.0 WITH LLVM-exception"), "permissive")

    def test_malformed_expression_is_unknown(self):
        self.assertEqual(licenses.classify("(MIT OR"), "unknown")
        self.assertEqual(licenses.classify("MIT AND"), "unknown")
        self.assertEqual(licenses.classify("MIT)"), "unknown")


class ScopeTests(unittest.TestCase):
    def test_test_tools_in_requirements_are_dev(self):
        self.assertEqual(licenses.requirement_scope("pytest>=8"), "dev")
        self.assertEqual(licenses.requirement_scope("pytest-cov==5.0"), "dev")
        self.assertEqual(licenses.requirement_scope("anthropic>=2.14,<3"), "runtime")


class ReviewTests(unittest.TestCase):
    def test_reviews_are_pinned_to_a_version(self):
        for key in licenses.REVIEWED:
            self.assertEqual(len(key), 3, key)


if __name__ == "__main__":
    unittest.main()
