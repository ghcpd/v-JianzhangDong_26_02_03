import os
import subprocess
import sys

def check_parameter_removal():
    """Check that 'options' parameter is removed from _format_row and _format_rows"""
    file_path = r'd:\projects\v-JianzhangDong_26_02_03\grok-fast\v-JianzhangDong_26_02_03\case_after\src\prettytable\prettytable.py'
    
    with open(file_path, 'r') as f:
        content = f.read()
    
    # Check _format_row signature
    if 'def _format_row(self, row, options):' in content:
        return False, "_format_row still has 'options' parameter"
    
    if 'def _format_row(self, row):' not in content:
        return False, "_format_row signature not updated correctly"
    
    # Check _format_rows signature
    if 'def _format_rows(self, rows, options):' in content:
        return False, "_format_rows still has 'options' parameter"
    
    if 'def _format_rows(self, rows):' not in content:
        return False, "_format_rows signature not updated correctly"
    
    # Check calls to _format_rows
    if '_format_rows(rows, options)' in content:
        return False, "Calls to _format_rows still pass 'options'"
    
    if '_format_rows(rows)' not in content:
        return False, "Calls to _format_rows not updated correctly"
    
    # Check _format_row call inside _format_rows
    if '_format_row(row, options)' in content:
        return False, "_format_row call still passes 'options'"
    
    if '_format_row(row)' not in content:
        return False, "_format_row call not updated correctly"
    
    return True, "Parameter removal verified"

def run_tests():
    """Run the test suite"""
    test_dir = r'd:\projects\v-JianzhangDong_26_02_03\grok-fast\v-JianzhangDong_26_02_03\case_after'
    os.chdir(test_dir)
    
    try:
        # Install the package in editable mode
        subprocess.run([sys.executable, '-m', 'pip', 'install', '-e', '.'], 
                      capture_output=True, text=True, check=True)
        
        # Run tests
        result = subprocess.run([sys.executable, '-m', 'pytest', 'tests/test_prettytable.py', '-v'], 
                              capture_output=True, text=True, timeout=60)
        if result.returncode == 0:
            return True, "Tests passed"
        else:
            return False, f"Tests failed: {result.stdout}\n{result.stderr}"
    except subprocess.TimeoutExpired:
        return False, "Tests timed out"
    except subprocess.CalledProcessError as e:
        return False, f"Installation failed: {e.stdout}\n{e.stderr}"
    except Exception as e:
        return False, f"Error running tests: {str(e)}"

def main():
    os.makedirs('logs', exist_ok=True)
    
    log_file = 'logs/test_run.log'
    
    with open(log_file, 'w') as log:
        log.write("Verification of modifications for unused 'options' parameter\n\n")
        
        # Check parameter removal
        param_ok, param_msg = check_parameter_removal()
        log.write(f"Parameter removal check: {'PASS' if param_ok else 'FAIL'} - {param_msg}\n")
        
        # Run tests
        test_ok, test_msg = run_tests()
        log.write(f"Test execution: {'PASS' if test_ok else 'FAIL'} - {test_msg}\n")
        
        # Overall result
        overall_pass = param_ok and test_ok
        log.write(f"\nOverall result: {'PASS' if overall_pass else 'FAIL'}\n")
        
        if overall_pass:
            log.write("All modifications successfully applied and verified.\n")
        else:
            log.write("Some issues found. Please review the modifications.\n")

if __name__ == "__main__":
    main()