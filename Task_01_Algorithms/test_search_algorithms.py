
"""
Unit Tests for ABC Vehicle Rentals Search Algorithms.

Tests Linear Search, Binary Search and Hash-Based Search.
"""

import unittest

from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search


class TestSearchAlgorithms(unittest.TestCase):
    """Test normal searching operations."""

    def setUp(self):
        self.customers = [
            {"customer_id": "C001", "customer_name": "Kamal Perera"},
            {"customer_id": "C002", "customer_name": "Nimal Silva"},
            {"customer_id": "C003", "customer_name": "Kamal Perera"},
            {"customer_id": "C004", "customer_name": "Amal Fernando"}
        ]

    def test_linear_search_existing_record(self):
        result = linear_search(
            self.customers, "customer_id", "C001"
        )
        self.assertEqual(len(result), 1)

    def test_linear_search_duplicate_records(self):
        result = linear_search(
            self.customers, "customer_name", "Kamal Perera"
        )
        self.assertEqual(len(result), 2)

    def test_linear_search_missing_record(self):
        result = linear_search(
            self.customers, "customer_id", "C999"
        )
        self.assertEqual(result, [])

    def test_binary_search_existing_record(self):
        result = binary_search(
            self.customers, "customer_id", "C002"
        )
        self.assertEqual(len(result), 1)

    def test_binary_search_duplicate_records(self):
        result = binary_search(
            self.customers, "customer_name", "Kamal Perera"
        )
        self.assertEqual(len(result), 2)

    def test_binary_search_missing_record(self):
        result = binary_search(
            self.customers, "customer_id", "C999"
        )
        self.assertEqual(result, [])

    def test_hash_search_existing_record(self):
        result = hash_search(
            self.customers, "customer_id", "C003"
        )
        self.assertEqual(len(result), 1)

    def test_hash_search_duplicate_records(self):
        result = hash_search(
            self.customers, "customer_name", "Kamal Perera"
        )
        self.assertEqual(len(result), 2)

    def test_hash_search_missing_record(self):
        result = hash_search(
            self.customers, "customer_id", "C999"
        )
        self.assertEqual(result, [])

    def test_case_insensitive_search(self):
        result = linear_search(
            self.customers, "customer_name", "kamal perera"
        )
        self.assertEqual(len(result), 2)

    def test_empty_dataset(self):
        result = hash_search(
            [], "customer_id", "C001"
        )
        self.assertEqual(result, [])

    def test_empty_search_value(self):
        result = linear_search(
            self.customers, "customer_id", ""
        )
        self.assertEqual(result, [])


class TestSearchEdgeCases(unittest.TestCase):
    """Test edge cases for all three algorithms."""

    def setUp(self):
        self.data = [
            {"customer_id": "C001", "customer_name": "Kamal"},
            {"customer_id": "C002", "customer_name": "Nimal"},
            {"customer_id": "C003", "customer_name": "Kamal"},
            {"customer_id": "C004", "customer_name": ""},
            {"customer_id": "C005"}
        ]

        self.algorithms = [
            linear_search,
            binary_search,
            hash_search
        ]

    def test_empty_dataset_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm([], "customer_id", "C001"), []
                )

    def test_empty_search_value_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm(self.data, "customer_id", ""), []
                )

    def test_none_search_value_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm(self.data, "customer_id", None), []
                )

    def test_missing_record_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm(self.data, "customer_id", "C999"), []
                )

    def test_duplicate_records_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(
                    self.data, "customer_name", "Kamal"
                )
                self.assertEqual(len(result), 2)

    def test_missing_attribute_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(
                    self.data, "phone", "0771234567"
                )
                self.assertEqual(result, [])

    def test_case_insensitive_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(
                    self.data, "customer_name", "KAMAL"
                )
                self.assertEqual(len(result), 2)

    def test_invalid_record_types_all_algorithms(self):
        data = [
            {"customer_id": "C001"},
            None,
            "invalid",
            123
        ]

        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(
                    data, "customer_id", "C001"
                )
                self.assertEqual(len(result), 1)

    def test_invalid_dataset_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm(None, "customer_id", "C001"), []
                )

    def test_empty_search_key_all_algorithms(self):
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(
                    algorithm(self.data, "", "C001"), []
                )


if __name__ == "__main__":
    unittest.main(verbosity=2)
