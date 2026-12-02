from __future__ import annotations

import argparse
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent
RESULTS = ROOT / "reports" / "allure-results"
REPORT = ROOT / "reports" / "allure-report"


def main() -> int:
    """Read command-line options, run Behave, and optionally open Allure."""

    # Command-line options such as --browser, --tags, and --headed come here.
    p = argparse.ArgumentParser(description="Run the BDD UI test suite")
    p.add_argument("--browser", default=None, help="chromium | firefox | webkit | chrome | msedge")
    p.add_argument("--env", default=None, help="environment from config/config.yaml (qa, staging)")
    p.add_argument("--tags", action="append", default=[], help="behave tag expression, repeatable")
    p.add_argument("--feature", action="append", default=[], help="feature file/dir to run, repeatable")
    p.add_argument("--headed", action="store_true", help="show the browser window")
    p.add_argument("--slow-mo", type=int, default=None, help="delay (ms) between browser actions")
    p.add_argument("--keep-results", action="store_true", help="do not clear previous allure-results")
    p.add_argument("--report", action="store_true", help="generate & open the Allure report afterwards")
    args = p.parse_args()

    # Start with a clean Allure result folder unless the user explicitly keeps old results.
    if not args.keep_results and RESULTS.exists():
        shutil.rmtree(RESULTS)
    RESULTS.mkdir(parents=True, exist_ok=True)

    # Behave will produce Allure JSON files and also show readable output in the terminal.
    cmd = [sys.executable, "-m", "behave",
           "-f", "allure_behave.formatter:AllureFormatter", "-o", str(RESULTS),
           "-f", "pretty"]

    # Repeated --tags options are passed to Behave exactly as supplied by the user.
    for tag in args.tags:
        cmd.append(f"--tags={tag}")

    # Runtime settings override the values in config/config.yaml.
    for key, value in (("browser", args.browser), ("env", args.env), ("slow_mo", args.slow_mo)):
        if value is not None:
            cmd += ["-D", f"{key}={value}"]

    # A headed run means that the real browser window will be visible.
    if args.headed:
        cmd += ["-D", "headless=false"]

    # Run every feature by default, or only the feature(s) requested by the user.
    cmd += args.feature or ["features"]

    print("Running:", " ".join(cmd), flush=True)

    # Behave performs the complete UI test run here.
    exit_code = subprocess.call(cmd, cwd=ROOT)

    # Optionally rebuild and open the Allure HTML report after the test run.
    if args.report:
        allure = shutil.which("allure")
        if not allure:
            print("Allure CLI not found - install it (see README > Reports).")
        else:
            subprocess.call([allure, "generate", str(RESULTS), "-o", str(REPORT), "--clean"])
            subprocess.call([allure, "open", str(REPORT)])
    return exit_code


if __name__ == "__main__":
    raise SystemExit(main())
