from pathlib import Path

from src.profiling.csv_profiler import profile_csv
from src.profiling.stats import detect_primary_key_candidates
from src.utils.health_report import HealthReport


CSV_FIXTURES = [
    Path("tests/fixtures/simple_customer.csv"),
    Path("tests/fixtures/simple_orders.csv"),
]


def test_project_health():
    report = HealthReport()

    report.section("Files")
    for path in CSV_FIXTURES:
        if path.exists():
            report.ok(f"{path.name} exists")
        else:
            report.fail(f"{path} missing")

    report.section("Profiling & PK detection")
    for path in CSV_FIXTURES:
        if not path.exists():
            report.warn(f"{path.name} skipped (file missing)")
            continue

        try:
            profile = profile_csv(path)
            report.ok(f"{path.name} profiled")

            pk = detect_primary_key_candidates(profile)
            if pk:
                report.ok(f"{path.name} PK detected: {list(pk.keys())}")
            else:
                report.fail(f"{path.name} PK not detected")

        except Exception as e:
            report.fail(f"{path.name} profiling failed: {type(e).__name__}: {e}")

    report.assert_no_critical()
