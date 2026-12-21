import timeit
import statistics
from linear_search import linear_search
from binary_search import binary_search
from hash_search import hash_search

def generate_test_data(size):
    """Generate synthetic customer records for benchmarking."""
    if not isinstance(size, int) or size <= 0:
        raise ValueError("Dataset size must be a positive integer.")
    records = []

    # Generate customer records with unique identifiers.
    for number in range(1, size + 1):
        records.append({
            "customer_id": f"C{number:06d}",
            "customer_name": f"Customer {number}",
            "phone": f"077{number:07d}"
        })
    return records

def benchmark_algorithm(algorithm,data,search_key,search_value):
    """Measure the execution time of a search algorithm."""
    # Include sorting and hash-table construction in measurements.
    # Perform a warm-up execution before collecting measurements.
    algorithm(data, search_key, search_value)
    execution_times = timeit.repeat(
        lambda: algorithm(data,search_key,search_value),
        repeat=9,
        number=100
    )
    # Calculate the median execution time per execution.
    median_time = statistics.median(execution_times) / 100
    return median_time

def get_search_scenarios(size):
    """Create different search conditions."""
    middle_number = (size + 1) // 2
    return {
        "First Record": f"C{1:06d}",
        "Middle Record": f"C{middle_number:06d}",
        "Last Record": f"C{size:06d}",
        "Missing Record": "C999999"
    }

def run_benchmark():
    """Execute and display the search algorithm benchmarks."""
    dataset_sizes = [100, 1000, 5000, 10000]
    algorithms = {
        "Linear Search": linear_search,
        "Binary Search": binary_search,
        "Hash Search": hash_search
    }

    print("\n" + "=" * 100)
    print("           ABC VEHICLE RENTALS - SEARCH ALGORITHM BENCHMARK")
    print("=" * 100)
    print("Measurement: Median execution time")
    print("Dataset sizes: 100, 1,000, 5,000 and 10,000")
    print("Repetitions: 9")
    print("Executions per repetition: 100")
    print("Search scenarios: First, Middle, Last and Missing")
    print("\nNote: Measurements include sorting and hash-table ""construction where applicable.")

    # Benchmark each dataset size.
    for size in dataset_sizes:
        data = generate_test_data(size)
        scenarios = get_search_scenarios(size)

        print("\n" + "=" * 100)
        print(f"DATASET SIZE: {size:,} RECORDS")
        print("=" * 100)

        print("{:<18} {:<20} {:<22} {:<20}".format(
            "Search Condition", "Algorithm",
            "Time (milliseconds)", "Result Count"
        ))
        print("-" * 100)

        # Test each search scenario using all three algorithms.
        for scenario_name, target in scenarios.items():
            results = {}

            for algorithm_name, algorithm in algorithms.items():
                execution_time = benchmark_algorithm(
                    algorithm, data, "customer_id", target
                )
                # Verify the number of matching records.
                search_results = algorithm(data, "customer_id", target)
                results[algorithm_name] = execution_time
                print("{:<18} {:<20} {:<22.6f} {:<20}".format(
                    scenario_name, algorithm_name,
                    execution_time * 1000, len(search_results)
                ))
            # Identify the fastest algorithm for the current scenario.
            fastest_algorithm = min(results, key=results.get)
            print(f"Fastest measured algorithm: "f"{fastest_algorithm}")
            print("-" * 100)
    print("\nBenchmark completed successfully.")

if __name__ == "__main__":
    try:
        run_benchmark()
    except (ValueError, TypeError, ArithmeticError) as error:
        print(f"\nBenchmark error: {error}")
    except Exception as error:
        print(f"\nUnexpected benchmarking error: "f"{type(error).__name__}: {error}")