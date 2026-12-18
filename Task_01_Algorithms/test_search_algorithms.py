import unittest
from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search

class TestSearchAlgorithms(unittest.TestCase):
    #Test the functionality of all three search algorithms
    def setUp(self):
        #Prepare sample customer records for testing
        self.customers = [
            {"customer_id": "C001", "customer_name": "Kamal Perera"},
            {"customer_id": "C002", "customer_name": "Nimal Silva"},
            {"customer_id": "C003", "customer_name": "Kamal Perera"},
            {"customer_id": "C004", "customer_name": "Amal Fernando"}
        ]

    # Linear Search Tests
    def test_linear_search_existing_record(self):
        #Test linear search with an existing customer ID
        result = linear_search(self.customers, "customer_id", "C001")
        self.assertEqual(len(result), 1)

    def test_linear_search_duplicate_records(self):
        #Test linear search with duplicate customer names
        result = linear_search(self.customers, "customer_name", "Kamal Perera")
        self.assertEqual(len(result), 2)

    def test_linear_search_missing_record(self):
        #Test linear search with a non-existing customer ID
        result = linear_search(self.customers, "customer_id", "C999")
        self.assertEqual(result, [])

    # Binary Search Tests
    def test_binary_search_existing_record(self):
        #Test binary search with an existing customer ID
        result = binary_search(self.customers, "customer_id", "C002")
        self.assertEqual(len(result), 1)

    def test_binary_search_duplicate_records(self):
        #Test binary search with duplicate customer names
        result = binary_search(self.customers, "customer_name", "Kamal Perera")
        self.assertEqual(len(result), 2)

    def test_binary_search_missing_record(self):
        #Test binary search with a non-existing customer ID
        result = binary_search(self.customers, "customer_id", "C999")
        self.assertEqual(result, [])

    # Hash Search Tests
    def test_hash_search_existing_record(self):
        #Test hash search with an existing customer ID
        result = hash_search(self.customers, "customer_id", "C003")
        self.assertEqual(len(result), 1)

    def test_hash_search_duplicate_records(self):
        #Test hash search with duplicate customer names
        result = hash_search(self.customers, "customer_name", "Kamal Perera")
        self.assertEqual(len(result), 2)

    def test_hash_search_missing_record(self):
        #Test hash search with a non-existing customer ID
        result = hash_search(self.customers, "customer_id", "C999")
        self.assertEqual(result, [])

    # Additional Validation Tests
    def test_case_insensitive_search(self):
        #Test searching without case-sensitive matching
        result = linear_search(self.customers, "customer_name", "kamal perera")
        self.assertEqual(len(result), 2)

    def test_empty_dataset(self):
        #Test hash search with an empty dataset
        result = hash_search([], "customer_id", "C001")
        self.assertEqual(result, [])

    def test_empty_search_value(self):
        #Test linear search with an empty search value
        result = linear_search(self.customers, "customer_id", "")
        self.assertEqual(result, [])

if __name__ == "__main__":
    unittest.main(verbosity=2)