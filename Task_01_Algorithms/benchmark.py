
"""
Benchmarking Program - ABC Vehicle Rentals

Compares Linear Search, Binary Search and Hash-Based Search
using different dataset sizes and search conditions.
"""

import timeit
import statistics

from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search


def generate_test_data(size):
    """Generate synthetic customer records for benchmarking."""

    if type(size) is not int or size <= 0:
        raise ValueError(
            "Dataset size must be a positive integer."
        )

    records = []

    for number in range(1, size + 1):
        records.append({
            "customer_id": f"C{number:06d}",
            "customer_name": f"Customer {number}",
            "phone": f"077{number:07d}"
        })

    return records


def benchmark_algorithm(
    algorithm, data, search_key, search_value
):
    """Measure median execution time per search."""

    # Warm-up execution.
    algorithm(data, search_key, search_value)

    # Perform nine measured repetitions.
    execution_times = timeit.repeat(
        lambda: algorithm(data, search_key, search_value),
        repeat=9,
        number=100
    )

    # Calculate median time per individual search.
    median_time = statistics.median(execution_times) / 100

    return median_time


def get_search_scenarios(size):
    """Create different search conditions."""

    middle_number = (size + 1) // 2

    return {
        "First Record": "C000001",
        "Middle Record": f"C{middle_number:06d}",
        "Last Record": f"C{size:06d}",
        "Missing Record": "C999999"
    }


def run_benchmark():
    """Execute and display algorithm benchmarks."""

    dataset_sizes = [100, 1000, 5000, 10000]

    algorithms = {
        "Linear Search": linear_search,
        "Binary Search": binary_search,
        "Hash Search": hash_search
    }

    print("\n" + "=" * 90)
    print("ABC VEHICLE RENTALS - SEARCH ALGORITHM BENCHMARK")
    print("=" * 90)

    print("Measurement: Median execution time per search")
    print("Dataset sizes: 100, 1,000, 5,000 and 10,000")
    print("Measured repetitions: 9")
    print("Executions per repetition: 100")
    print("Search scenarios: First, Middle, Last and Missing")

    print(
        "\nNote: Measurements include sorting and hash-table "
        "construction where applicable."
    )

    for size in dataset_sizes:

        data = generate_test_data(size)
        scenarios = get_search_scenarios(size)

        print("\n" + "=" * 90)
        print(f"DATASET SIZE: {size:,} RECORDS")
        print("=" * 90)

        print(
            "{:<18} {:<20} {:<22} {:<15}".format(
                "Search Condition",
                "Algorithm",
                "Time (milliseconds)",
                "Result Count"
            )
        )

        print("-" * 90)

        for scenario_name, target in scenarios.items():

            results = {}

            for algorithm_name, algorithm in algorithms.items():

                execution_time = benchmark_algorithm(
                    algorithm,
                    data,
                    "customer_id",
                    target
                )

                # Verify the returned number of records.
                search_results = algorithm(
                    data,
                    "customer_id",
                    target
                )

                results[algorithm_name] = execution_time

                print(
                    "{:<18} {:<20} {:<22.6f} {:<15}".format(
                        scenario_name,
                        algorithm_name,
                        execution_time * 1000,
                        len(search_results)
                    )
                )

            # Identify the fastest measured implementation.
            fastest_algorithm = min(
                results,
                key=results.get
            )

            print(
                f"Fastest measured implementation: "
                f"{fastest_algorithm}"
            )

            print("-" * 90)

    print("\nBenchmark completed successfully.")


if __name__ == "__main__":

    try:
        run_benchmark()

    except (ValueError, TypeError, ArithmeticError) as error:
        print(f"\nBenchmark error: {error}")

    except Exception as error:
        print(
            f"\nUnexpected benchmarking error: "
            f"{type(error).__name__}: {error}"
        )
