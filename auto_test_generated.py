"""Auto-generated verifier for verifying removal of unused 'options' parameter in case_after."""
import os
import inspect
import importlib.util
import traceback

ROOT = os.path.dirname(__file__)
CASE_BEFORE = os.path.join(ROOT, "case_before")
CASE_AFTER = os.path.join(ROOT, "case_after")
LOG_DIR = os.path.join(CASE_AFTER, "logs")
LOG_FILE = os.path.join(LOG_DIR, "test_run.log")


def load_module_from_path(path, module_name):
    spec = importlib.util.spec_from_file_location(module_name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def main():
    os.makedirs(LOG_DIR, exist_ok=True)
    logs = []
    passed = True

    try:
        before_path = os.path.join(CASE_BEFORE, "src", "prettytable", "prettytable.py")
        after_path = os.path.join(CASE_AFTER, "src", "prettytable", "prettytable.py")

        before_mod = load_module_from_path(before_path, "pretty_before")
        after_mod = load_module_from_path(after_path, "pretty_after")

        before_cls = before_mod.PrettyTable
        after_cls = after_mod.PrettyTable

        # 1) Signature checks
        logs.append("Checking signatures...")

        fmt_row_sig = inspect.signature(after_cls._format_row)
        if "options" in fmt_row_sig.parameters:
            logs.append("FAIL: after._format_row still accepts 'options' parameter")
            passed = False
        else:
            logs.append("PASS: after._format_row does not accept 'options'")

        fmt_rows_sig = inspect.signature(after_cls._format_rows)
        if "options" in fmt_rows_sig.parameters:
            logs.append("FAIL: after._format_rows still accepts 'options' parameter")
            passed = False
        else:
            logs.append("PASS: after._format_rows does not accept 'options'")

        # 2) Calling _format_row with extra arg should raise TypeError
        logs.append("Checking that calling _format_row with an options arg raises TypeError...")
        t = after_cls(["A","B"])
        t.add_row([1,2])
        options = t._get_options({})
        try:
            try:
                # Bound method call should raise TypeError because extra argument
                t._format_row(t._rows[0], options)
                logs.append("FAIL: after._format_row accepted an options argument")
                passed = False
            except TypeError:
                logs.append("PASS: after._format_row rejects an extra options argument (TypeError)")
        except Exception as e:
            logs.append(f"ERROR while testing _format_row extra arg: {e}")
            logs.append(traceback.format_exc())
            passed = False

        # 3) Functional equivalence: get_string, get_html_string, get_csv_string
        logs.append("Checking functional equivalence between case_before and case_after outputs...")

        option_cases = [
            {},
            {"fields": ["A"]},
            {"header": False},
            {"border": False},
            {"start": 0, "end": 1},
            {"sortby": "A"},
        ]

        for opts in option_cases:
            b = before_cls(["A","B"])
            a = after_cls(["A","B"])
            b.add_row([1,2])
            b.add_row([3,4])
            a.add_row([1,2])
            a.add_row([3,4])

            try:
                b_str = b.get_string(**opts)
                a_str = a.get_string(**opts)
                if b_str != a_str:
                    logs.append(f"FAIL: get_string mismatch for opts={opts}\nBEFORE:\n{b_str}\nAFTER:\n{a_str}")
                    passed = False
                else:
                    logs.append(f"PASS: get_string matched for opts={opts}")

                b_html = b.get_html_string(**opts)
                a_html = a.get_html_string(**opts)
                if b_html != a_html:
                    logs.append(f"FAIL: get_html_string mismatch for opts={opts}\nBEFORE:\n{b_html}\nAFTER:\n{a_html}")
                    passed = False
                else:
                    logs.append(f"PASS: get_html_string matched for opts={opts}")

                b_csv = b.get_csv_string(**opts)
                a_csv = a.get_csv_string(**opts)
                if b_csv != a_csv:
                    logs.append(f"FAIL: get_csv_string mismatch for opts={opts}\nBEFORE:\n{b_csv}\nAFTER:\n{a_csv}")
                    passed = False
                else:
                    logs.append(f"PASS: get_csv_string matched for opts={opts}")

            except Exception as e:
                logs.append(f"ERROR during functional test for opts={opts}: {e}")
                logs.append(traceback.format_exc())
                passed = False

        # 4) _format_rows should format values correctly
        logs.append("Checking _format_rows output correctness...")
        a2 = after_cls(["Name","Age"])
        a2.add_row(["Alice", 30])
        a2.add_row(["Bob", 25])
        formatted = a2._format_rows(a2._rows)
        if formatted == [["Alice","30"],["Bob","25"]]:
            logs.append("PASS: _format_rows produces expected formatted output")
        else:
            logs.append(f"FAIL: _format_rows unexpected output: {formatted}")
            passed = False

    except Exception as e:
        logs.append(f"ERROR: Unexpected exception during tests: {e}")
        logs.append(traceback.format_exc())
        passed = False

    # Final result
    logs.append("")
    if passed:
        logs.append("FINAL RESULT: PASS - All verification checks succeeded.")
    else:
        logs.append("FINAL RESULT: FAIL - Some verification checks failed. See above for details.")

    with open(LOG_FILE, "w", encoding="utf-8") as f:
        f.write("\n".join(logs))

    # Also print summary to stdout
    print('\n'.join(logs[-3:]))

    return 0 if passed else 1


if __name__ == "__main__":
    raise SystemExit(main())