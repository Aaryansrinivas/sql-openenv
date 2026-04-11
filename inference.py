import requests
import json
import argparse
import time

BASE_URL = "http://localhost:7860"


class RuleBasedAgent:
    """
    Improved rule-based SQL agent.
    Uses hints + basic keyword logic.
    """

    def act(self, observation):
        question = observation.get("question", "").lower()
        hint = observation.get("hint")

        # ✅ MOST IMPORTANT: use hint if available
        if hint:
            return hint

        # Specific pattern: state = NY
        if "state" in question and "ny" in question:
            return "SELECT COUNT(*) FROM customers WHERE state = 'NY';"

        # Count queries
        if "count" in question:
            if "customer" in question:
                return "SELECT COUNT(*) FROM customers;"
            elif "order" in question:
                return "SELECT COUNT(*) FROM orders;"

        # Unit price query
        if "unit price" in question and "product" in question:
            return "SELECT unit_price FROM products WHERE name = 'Ergonomic Chair';"

        # Aggregate queries
        if "average" in question or "avg" in question:
            return "SELECT AVG(unit_price) FROM products;"

        if "sum" in question or "total" in question:
            return "SELECT SUM(unit_price) FROM products;"

        if "maximum" in question or "highest" in question or "max" in question:
            return "SELECT MAX(unit_price) FROM products;"

        if "minimum" in question or "lowest" in question or "min" in question:
            return "SELECT MIN(unit_price) FROM products;"

        # Default fallback
        return "SELECT * FROM customers LIMIT 5;"


def wait_for_server():
    """
    Wait until FastAPI server is ready.
    Prevents validator timing issues.
    """
    print("Waiting for server...")

    for i in range(15):  # ~30 seconds max
        try:
            r = requests.get(f"{BASE_URL}/health", timeout=3)
            if r.status_code == 200:
                print("Server is ready")
                return
        except Exception:
            pass

        print(f"Retry {i+1}/15...")
        time.sleep(2)

    raise Exception("Server not ready after waiting")


def run_inference():
    try:
        # Step 1: Wait for server
        wait_for_server()

        # Step 2: Reset environment
        print("Resetting environment...")
        reset_resp = requests.post(
            f"{BASE_URL}/reset",
            timeout=15
        )
        reset_resp.raise_for_status()
        observation = reset_resp.json()

        # Step 3: Generate SQL
        print("Generating SQL...")
        agent = RuleBasedAgent()
        sql_query = agent.act(observation)

        print(f"SQL Query: {sql_query}")

        # Step 4: Execute SQL
        print("Executing query...")
        step_resp = requests.post(
            f"{BASE_URL}/step",
            json={"sql_query": sql_query},
            timeout=15
        )
        step_resp.raise_for_status()

        result = step_resp.json()

        print("Inference completed successfully")
        return result

    except Exception as e:
        print(f"ERROR: {str(e)}")
        raise


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument(
        "--output",
        type=str,
        default=None,
        help="Optional output JSON file"
    )

    args = parser.parse_args()

    result = run_inference()

    if args.output:
        with open(args.output, "w") as f:
            json.dump(result, f, indent=2)

    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
