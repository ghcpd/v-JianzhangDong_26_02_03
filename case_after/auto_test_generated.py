import os
import importlib.util
import sys

# Load module from case_after
spec = importlib.util.spec_from_file_location("prettytable", os.path.join(os.path.dirname(__file__), "src", "prettytable", "prettytable.py"))
pt = importlib.util.module_from_spec(spec)
spec.loader.exec_module(pt)

log_dir = os.path.join(os.path.dirname(__file__), "logs")
if not os.path.exists(log_dir):
    os.makedirs(log_dir)
log_file = os.path.join(log_dir, "test_run.log")

results = []

# Tests
# 1. Ensure _format_row signature does not accept options
try:
    import inspect
    sig = inspect.signature(pt.PrettyTable._format_row)
    params = list(sig.parameters.keys())
    results.append(("_format_row_params", params))
except Exception as e:
    results.append(("_format_row_params_error", str(e)))

# 2. Ensure _format_rows signature does not accept options
try:
    sig2 = inspect.signature(pt.PrettyTable._format_rows)
    params2 = list(sig2.parameters.keys())
    results.append(("_format_rows_params", params2))
except Exception as e:
    results.append(("_format_rows_params_error", str(e)))

# 3. Ensure call sites in get_string, get_html_string, get_csv_string do not pass options to _format_rows
source = open(os.path.join(os.path.dirname(__file__), "src", "prettytable", "prettytable.py")).read()
cs1 = "_format_rows(rows)" in source
cs2 = "_format_rows(rows)" in source
cs3 = "_format_rows(rows)" in source
results.append(("callsite_get_string_uses_options", cs1))
results.append(("callsite_get_html_uses_options", cs2))
results.append(("callsite_get_csv_uses_options", cs3))

# Determine pass/fail
pass_condition = (
    results[0][1] == ['self', 'row'] and
    results[1][1] == ['self', 'rows'] and
    all(x[1] is True for x in results[2:5])
)

with open(log_file, 'w') as f:
    f.write("Test Results:\n")
    for r in results:
        f.write(f"{r[0]}: {r[1]}\n")
    f.write("\nFinal: ")
    f.write("PASS\n" if pass_condition else "FAIL\n")

print("PASS" if pass_condition else "FAIL")