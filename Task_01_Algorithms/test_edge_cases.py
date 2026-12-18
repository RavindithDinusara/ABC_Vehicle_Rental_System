import unittest
from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search

class TestSearchEdgeCases(unittest.TestCase):
    #Test edge cases for all three search algorithms.
    def setUp(self):
        #Prepare sample records and searching algorithms
        self.data = [
            {"customer_id": "C001", "customer_name": "Kamal"},
            {"customer_id": "C002", "customer_name": "Nimal"},
            {"customer_id": "C003", "customer_name": "Kamal"},
            {"customer_id": "C004", "customer_name": ""},
            {"customer_id": "C005"}
        ]
        self.algorithms = [linear_search,binary_search,hash_search]

    def test_empty_dataset(self):
        #Verify that algorithms handle empty datasets
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm([], "customer_id", "C001"), [])

    def test_empty_search_value(self):
        #Verify that empty search values return no results
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm(self.data, "customer_id", ""), [])

    def test_none_search_value(self):
        #Verify that None search values are handled correctly
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm(self.data, "customer_id", None), [])

    def test_missing_record(self):
        #Verify that non-existing records return empty results
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                self.assertEqual(algorithm(self.data, "customer_id", "C999"), [])

    def test_duplicate_records(self):
        #Verify that all matching duplicate records are returned
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(self.data, "customer_name", "Kamal")
                self.assertEqual(len(result), 2)

    def test_missing_attribute(self):
        #Verify that missing attributes are handled correctly
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(self.data, "phone", "0771234567")
                self.assertEqual(result, [])

    def test_case_insensitive_search(self):
        #Verify that searches ignore differences in letter case
        for algorithm in self.algorithms:
            with self.subTest(algorithm=algorithm.__name__):
                result = algorithm(self.data, "customer_name", "KAMAL")
                self.assertEqual(len(result), 2)

if __name__ == "__main__":
    unittest.main(verbosity=2)