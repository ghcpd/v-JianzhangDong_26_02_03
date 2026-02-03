"""
Auto-generated test to verify removal of unused 'options' parameter
from _format_row and _format_rows methods.
"""
import os
import re
import sys
from pathlib import Path


def read_file_content(filepath):
    """Read and return file content."""
    with open(filepath, 'r', encoding='utf-8') as f:
        return f.read()


def create_logs_directory():
    """Create logs directory if it doesn't exist."""
    log_dir = Path('logs')
    log_dir.mkdir(exist_ok=True)
    return log_dir / 'test_run.log'


def write_log(log_file, message):
    """Write message to log file and print to console."""
    print(message)
    with open(log_file, 'a', encoding='utf-8') as f:
        f.write(message + '\n')


def verify_method_signatures(content, log_file):
    """Verify that method signatures no longer have the options parameter."""
    test_results = []
    
    # Check _format_row signature
    format_row_pattern = r'def _format_row\(self, row\):'
    if re.search(format_row_pattern, content):
        write_log(log_file, "✓ PASS: _format_row method signature correctly updated (no options parameter)")
        test_results.append(True)
    else:
        write_log(log_file, "✗ FAIL: _format_row method signature still has options parameter or not found")
        test_results.append(False)
    
    # Check _format_rows signature
    format_rows_pattern = r'def _format_rows\(self, rows\):'
    if re.search(format_rows_pattern, content):
        write_log(log_file, "✓ PASS: _format_rows method signature correctly updated (no options parameter)")
        test_results.append(True)
    else:
        write_log(log_file, "✗ FAIL: _format_rows method signature still has options parameter or not found")
        test_results.append(False)
    
    return test_results


def verify_format_row_call_in_format_rows(content, log_file):
    """Verify that _format_row is called without options parameter in _format_rows."""
    # Looking for the call pattern: self._format_row(row)
    # Should NOT be: self._format_row(row, options)
    
    # Check that the correct pattern exists
    correct_pattern = r'self\._format_row\(row\)\s+for row in rows'
    if re.search(correct_pattern, content):
        write_log(log_file, "✓ PASS: _format_row is called without options parameter in _format_rows")
        return True
    else:
        write_log(log_file, "✗ FAIL: _format_row call in _format_rows not correctly updated")
        return False


def verify_format_rows_calls(content, log_file):
    """Verify that _format_rows is called without options parameter at all call sites."""
    test_results = []
    
    # Find all _format_rows calls
    # The pattern should be: self._format_rows(rows) or self._format_rows(some_var)
    # Should NOT be: self._format_rows(rows, options) or self._format_rows(var, options)
    
    format_rows_calls = re.findall(r'self\._format_rows\([^)]+\)', content)
    
    if not format_rows_calls:
        write_log(log_file, "✗ FAIL: No _format_rows calls found in the file")
        return [False]
    
    write_log(log_file, f"Found {len(format_rows_calls)} _format_rows call(s)")
    
    for call in format_rows_calls:
        # Check if the call has two arguments (which would mean options is still there)
        if ',' in call:
            write_log(log_file, f"✗ FAIL: _format_rows call still has options parameter: {call}")
            test_results.append(False)
        else:
            write_log(log_file, f"✓ PASS: _format_rows call correctly updated: {call}")
            test_results.append(True)
    
    return test_results


def verify_no_bug_comments(content, log_file):
    """Verify that BUG comments related to options parameter have been removed."""
    bug_patterns = [
        r"# BUG: The 'options' parameter is never used in _format_row",
        r"# BUG: The 'options' parameter is passed but never used",
        r"# BUG: options parameter passed but not used"
    ]
    
    test_results = []
    for pattern in bug_patterns:
        if re.search(pattern, content):
            write_log(log_file, f"✗ FAIL: BUG comment still present: {pattern}")
            test_results.append(False)
        else:
            write_log(log_file, f"✓ PASS: BUG comment removed: {pattern}")
            test_results.append(True)
    
    return test_results


def verify_code_functionality(log_file):
    """Verify that the modified code still functions correctly."""
    try:
        # Add case_after to path
        sys.path.insert(0, 'case_after/src')
        
        # Import the module
        from prettytable import PrettyTable
        
        # Create a simple table and test basic functionality
        pt = PrettyTable()
        pt.field_names = ["Name", "Age", "City"]
        pt.add_row(["Alice", "30", "New York"])
        pt.add_row(["Bob", "25", "San Francisco"])
        
        # Test get_string()
        string_output = pt.get_string()
        if string_output and "Alice" in string_output and "Bob" in string_output:
            write_log(log_file, "✓ PASS: get_string() works correctly")
            test_string = True
        else:
            write_log(log_file, "✗ FAIL: get_string() does not work correctly")
            test_string = False
        
        # Test get_html_string()
        html_output = pt.get_html_string()
        if html_output and "<table>" in html_output and "Alice" in html_output:
            write_log(log_file, "✓ PASS: get_html_string() works correctly")
            test_html = True
        else:
            write_log(log_file, "✗ FAIL: get_html_string() does not work correctly")
            test_html = False
        
        # Test get_csv_string()
        csv_output = pt.get_csv_string()
        if csv_output and "Alice" in csv_output and "Bob" in csv_output:
            write_log(log_file, "✓ PASS: get_csv_string() works correctly")
            test_csv = True
        else:
            write_log(log_file, "✗ FAIL: get_csv_string() does not work correctly")
            test_csv = False
        
        return [test_string, test_html, test_csv]
        
    except Exception as e:
        write_log(log_file, f"✗ FAIL: Error during functionality test: {str(e)}")
        return [False, False, False]


def main():
    """Main test execution function."""
    # Create logs directory and log file
    log_file = create_logs_directory()
    
    # Clear previous log content
    with open(log_file, 'w', encoding='utf-8') as f:
        f.write("=== Auto-generated Test Run ===\n")
        f.write("Testing removal of unused 'options' parameter\n")
        f.write("=" * 50 + "\n\n")
    
    write_log(log_file, "Starting verification tests...\n")
    
    # Read the modified file
    prettytable_file = 'case_after/src/prettytable/prettytable.py'
    
    if not os.path.exists(prettytable_file):
        write_log(log_file, f"✗ FAIL: File not found: {prettytable_file}")
        write_log(log_file, "\n=== FINAL RESULT: FAIL ===")
        return 1
    
    content = read_file_content(prettytable_file)
    
    all_results = []
    
    # Test 1: Verify method signatures
    write_log(log_file, "Test 1: Verifying method signatures")
    write_log(log_file, "-" * 50)
    results = verify_method_signatures(content, log_file)
    all_results.extend(results)
    write_log(log_file, "")
    
    # Test 2: Verify _format_row call in _format_rows
    write_log(log_file, "Test 2: Verifying _format_row call in _format_rows")
    write_log(log_file, "-" * 50)
    result = verify_format_row_call_in_format_rows(content, log_file)
    all_results.append(result)
    write_log(log_file, "")
    
    # Test 3: Verify _format_rows calls at all call sites
    write_log(log_file, "Test 3: Verifying _format_rows calls at all call sites")
    write_log(log_file, "-" * 50)
    results = verify_format_rows_calls(content, log_file)
    all_results.extend(results)
    write_log(log_file, "")
    
    # Test 4: Verify BUG comments are removed
    write_log(log_file, "Test 4: Verifying BUG comments are removed")
    write_log(log_file, "-" * 50)
    results = verify_no_bug_comments(content, log_file)
    all_results.extend(results)
    write_log(log_file, "")
    
    # Test 5: Verify code functionality
    write_log(log_file, "Test 5: Verifying code functionality")
    write_log(log_file, "-" * 50)
    results = verify_code_functionality(log_file)
    all_results.extend(results)
    write_log(log_file, "")
    
    # Calculate summary
    total_tests = len(all_results)
    passed_tests = sum(all_results)
    failed_tests = total_tests - passed_tests
    
    write_log(log_file, "=" * 50)
    write_log(log_file, "TEST SUMMARY")
    write_log(log_file, "=" * 50)
    write_log(log_file, f"Total tests: {total_tests}")
    write_log(log_file, f"Passed: {passed_tests}")
    write_log(log_file, f"Failed: {failed_tests}")
    write_log(log_file, "")
    
    # Final result
    if all(all_results):
        write_log(log_file, "=" * 50)
        write_log(log_file, "=== FINAL RESULT: PASS ===")
        write_log(log_file, "All modifications have been correctly applied.")
        write_log(log_file, "The unused 'options' parameter has been successfully removed from:")
        write_log(log_file, "  1. _format_row method definition")
        write_log(log_file, "  2. _format_rows method definition")
        write_log(log_file, "  3. All call sites in get_string(), get_html_string(), and get_csv_string()")
        write_log(log_file, "=" * 50)
        return 0
    else:
        write_log(log_file, "=" * 50)
        write_log(log_file, "=== FINAL RESULT: FAIL ===")
        write_log(log_file, "Some modifications were not correctly applied.")
        write_log(log_file, "=" * 50)
        return 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
