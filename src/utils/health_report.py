from typing import List


class HealthReport:
    def __init__(self):
        self.sections: List[str] = []
        self.errors: List[str] = []
        self.warnings: List[str] = []

    def section(self, title: str):
        self.sections.append(f"\n[{title.upper()}]")

    def ok(self, message: str):
        self.sections.append(f"✓ {message}")

    def warn(self, message: str):
        self.warnings.append(message)
        self.sections.append(f"⚠ {message}")

    def fail(self, message: str):
        self.errors.append(message)
        self.sections.append(f"✗ {message}")

    def assert_no_critical(self):
        if self.errors:
            report = "\n".join(self.sections)
            summary = (
                f"\n\nCRITICAL ERRORS: {len(self.errors)}\n"
                + "\n".join(self.errors)
            )
            raise AssertionError(report + summary)
