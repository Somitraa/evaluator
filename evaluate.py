
import os
import json
import argparse
import importlib.util


def evaluate(source, output):

    score = 0
    results = []

    def check(condition, points, description):
        nonlocal score

        earned = points if condition else 0
        score += earned

        results.append({
            "check": description,
            "earned": earned,
            "maximum": points,
            "status": "PASS" if condition else "FAIL"
        })

    # Check application files

    app_path = os.path.join(source, "app.py")

    check(
        os.path.isfile(app_path),
        10,
        "Application file exists"
    )

    check(
        os.path.isfile(os.path.join(source, "README.md")),
        10,
        "README file exists"
    )

    check(
        os.path.isfile(os.path.join(source, "requirements.txt")),
        5,
        "Requirements file exists"
    )

    # Load application

    app = None

    if os.path.isfile(app_path):
        try:
            spec = importlib.util.spec_from_file_location(
                "candidate_app",
                app_path
            )

            app = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(app)

        except Exception as error:
            print("Application loading failed:", error)

    # Check required functions

    functions = ["add", "subtract", "multiply"]

    for function_name in functions:

        exists = (
            app is not None
            and callable(getattr(app, function_name, None))
        )

        check(
            exists,
            15,
            f"{function_name}() function exists"
        )

    # Test function outputs

    test_cases = [
        ("add", (10, 20), 30),
        ("subtract", (20, 10), 10),
        ("multiply", (10, 20), 200)
    ]

    for function_name, arguments, expected in test_cases:

        try:
            function = getattr(app, function_name)
            actual = function(*arguments)

            passed = (
                type(actual) is type(expected)
                and actual == expected
            )

        except Exception:
            passed = False

        check(
            passed,
            10,
            f"{function_name}() output validation"
        )

    # Generate report

    report = {
        "score": score,
        "maximum_score": 100,
        "threshold": 70,
        "decision": "PASS" if score >= 70 else "FAIL",
        "checks": results
    }

    output_directory = os.path.dirname(output)

    if output_directory:
        os.makedirs(output_directory, exist_ok=True)

    with open(output, "w", encoding="utf-8") as file:
        json.dump(report, file, indent=4)

    print("\n========== EVALUATION REPORT ==========")
    print(json.dumps(report, indent=4))
    print("\nFINAL SCORE:", score, "/100")
    print("DECISION:", report["decision"])
    print("=======================================")

    return score


if __name__ == "__main__":

    parser = argparse.ArgumentParser()

    parser.add_argument(
        "--source",
        required=True
    )

    parser.add_argument(
        "--output",
        required=True
    )

    args = parser.parse_args()

    evaluate(args.source, args.output)
