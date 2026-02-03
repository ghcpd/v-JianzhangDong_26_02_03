#!/usr/bin/env python3
"""
Automated test script for Issue PR138: Unused 'options' parameter detection

This script analyzes the prettytable.py code to detect unused parameters
in _format_row and _format_rows methods.

Usage:
    python auto_test.py case_before  # Should detect issues
    python auto_test.py case_after   # Should pass (no issues)
"""

import sys
import os
import re
import ast
import json
from pathlib import Path


class UnusedParameterDetector(ast.NodeVisitor):
    """AST visitor to detect unused parameters in methods"""
    
    def __init__(self):
        self.issues = []
        self.current_function = None
        self.function_params = {}
        self.param_usage = {}
        
    def visit_FunctionDef(self, node):
        """Visit function definitions to track parameters"""
        old_function = self.current_function
        self.current_function = node.name
        
        # Extract parameter names
        params = [arg.arg for arg in node.args.args if arg.arg != 'self']
        self.function_params[node.name] = params
        self.param_usage[node.name] = {param: False for param in params}
        
        # Visit function body
        for child in ast.walk(node):
            if isinstance(child, ast.Name) and isinstance(child.ctx, ast.Load):
                param_name = child.id
                if param_name in self.param_usage.get(node.name, {}):
                    self.param_usage[node.name][param_name] = True
        
        self.generic_visit(node)
        self.current_function = old_function
        
    def get_unused_params(self):
        """Return list of functions with unused parameters"""
        unused = {}
        for func_name, params in self.param_usage.items():
            unused_params = [param for param, used in params.items() if not used]
            if unused_params:
                unused[func_name] = unused_params
        return unused


def analyze_code_with_ast(code_content):
    """Analyze code using AST to find unused parameters"""
    try:
        tree = ast.parse(code_content)
        detector = UnusedParameterDetector()
        detector.visit(tree)
        return detector.get_unused_params()
    except SyntaxError as e:
        print(f"Syntax error in code: {e}")
        return {}


def find_line_numbers(content, pattern, context=None):
    """Find line numbers where pattern occurs"""
    lines = content.split('\n')
    line_numbers = []
    
    for i, line in enumerate(lines, 1):
        if re.search(pattern, line):
            if context is None or context in line:
                line_numbers.append(i)
    
    return line_numbers


def extract_code_snippet(content, line_number, context_lines=3):
    """Extract code snippet around a line number"""
    lines = content.split('\n')
    start = max(0, line_number - context_lines - 1)
    end = min(len(lines), line_number + context_lines)
    
    snippet = '\n'.join(lines[start:end])
    return snippet.strip()


def detect_unused_options_parameter(prettytable_path):
    """
    Detect unused 'options' parameter in _format_row and _format_rows methods
    
    Returns:
        list: List of detected issues
    """
    issues = []
    
    if not os.path.exists(prettytable_path):
        return issues
    
    with open(prettytable_path, 'r', encoding='utf-8') as f:
        content = f.read()
    
    # Issue 1: Check if _format_row has 'options' parameter
    format_row_pattern = r'def\s+_format_row\s*\([^)]*options[^)]*\)'
    format_row_lines = find_line_numbers(content, format_row_pattern)
    
    if format_row_lines:
        # Check if 'options' is actually used in the method body
        lines = content.split('\n')
        for line_num in format_row_lines:
            # Get the method body (next 10 lines or until next def)
            method_start = line_num - 1
            method_body = []
            indent_level = None
            
            for i in range(method_start, min(method_start + 20, len(lines))):
                line = lines[i]
                
                # Determine initial indent
                if indent_level is None and 'def _format_row' in line:
                    indent_level = len(line) - len(line.lstrip())
                    continue
                
                # Stop at next method or class definition at same or lower indent
                if indent_level is not None:
                    current_indent = len(line) - len(line.lstrip())
                    if line.strip() and current_indent <= indent_level:
                        if 'def ' in line or 'class ' in line:
                            break
                
                method_body.append(line)
            
            method_text = '\n'.join(method_body)
            
            # Check if 'options' is used in the body (excluding the parameter list)
            # Look for options being accessed (not just mentioned in def line)
            options_usage_pattern = r'\boptions\s*[\[\.]'
            if not re.search(options_usage_pattern, method_text):
                # Options parameter is not used
                original = extract_code_snippet(content, line_num, 2)
                updated = original.replace(', options', '').replace('options, ', '')
                
                issues.append({
                    "id": len(issues) + 1,
                    "file": "src/prettytable/prettytable.py",
                    "line_numbers": [line_num],
                    "original": f"def _format_row(self, row, options):",
                    "updated": f"def _format_row(self, row):",
                    "fix_explanation": "The 'options' parameter is declared but never used in the _format_row method. It should be removed to improve code clarity."
                })
    
    # Issue 2: Check if _format_rows passes options to _format_row
    format_rows_pattern = r'def\s+_format_rows\s*\([^)]*options[^)]*\)'
    format_rows_lines = find_line_numbers(content, format_rows_pattern)
    
    if format_rows_lines:
        for line_num in format_rows_lines:
            # Check if it calls _format_row with options parameter
            method_start = line_num - 1
            method_body = []
            
            for i in range(method_start, min(method_start + 10, len(lines))):
                method_body.append(lines[i])
            
            method_text = '\n'.join(method_body)
            
            # Look for _format_row(row, options) call
            if re.search(r'_format_row\s*\([^)]*,\s*options\s*\)', method_text):
                original = extract_code_snippet(content, line_num, 2)
                
                issues.append({
                    "id": len(issues) + 1,
                    "file": "src/prettytable/prettytable.py",
                    "line_numbers": [line_num],
                    "original": "def _format_rows(self, rows, options):",
                    "updated": "def _format_rows(self, rows):",
                    "fix_explanation": "The 'options' parameter is passed to _format_row but is not used there. Remove the parameter from method signature and the call to _format_row."
                })
    
    # Issue 3: Check call sites that pass options to _format_rows
    call_sites_pattern = r'_format_rows\s*\([^)]*,\s*options\s*\)'
    call_site_lines = find_line_numbers(content, call_sites_pattern)
    
    # Filter out the definition line (already captured above)
    call_site_lines = [line for line in call_site_lines if line not in format_rows_lines]
    
    if call_site_lines and len(call_site_lines) > 0:
        for line_num in call_site_lines:
            line_text = content.split('\n')[line_num - 1]
            
            issues.append({
                "id": len(issues) + 1,
                "file": "src/prettytable/prettytable.py",
                "line_numbers": [line_num],
                "original": line_text.strip(),
                "updated": line_text.replace(', options', '').replace('options, ', '').strip(),
                "fix_explanation": "Remove the unused 'options' argument from the _format_rows method call."
            })
    
    return issues


def categorize_severity(issues):
    """Categorize issues by severity"""
    # Unused parameters are typically low to medium severity
    # They don't affect functionality but reduce code quality
    
    summary = {
        "total_vulnerabilities": len(issues),
        "critical": 0,
        "high": 0,
        "medium": len(issues),  # All unused parameter issues are medium severity
        "low": 0
    }
    
    return summary


def generate_report(issues, output_path="report.json"):
    """Generate JSON report"""
    summary = categorize_severity(issues)
    
    report = {
        "summary": summary,
        "details": issues
    }
    
    with open(output_path, 'w', encoding='utf-8') as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    
    return report


def main():
    """Main entry point"""
    if len(sys.argv) != 2:
        print("Usage: python auto_test.py <case_directory>")
        print("Example: python auto_test.py case_before")
        print("Example: python auto_test.py case_after")
        sys.exit(1)
    
    case_dir = sys.argv[1]
    
    # Determine the prettytable.py path
    if os.path.isdir(case_dir):
        prettytable_path = os.path.join(case_dir, "src", "prettytable", "prettytable.py")
    else:
        print(f"Error: '{case_dir}' is not a valid directory")
        sys.exit(1)
    
    if not os.path.exists(prettytable_path):
        print(f"Error: Could not find prettytable.py at {prettytable_path}")
        sys.exit(1)
    
    print(f"Analyzing: {prettytable_path}")
    print("=" * 70)
    
    # Detect issues
    issues = detect_unused_options_parameter(prettytable_path)
    
    # Generate report
    report_path = "report.json"
    report = generate_report(issues, report_path)
    
    # Print summary
    print(f"\nAnalysis Summary:")
    print(f"  Total Issues Found: {report['summary']['total_vulnerabilities']}")
    print(f"  Critical: {report['summary']['critical']}")
    print(f"  High: {report['summary']['high']}")
    print(f"  Medium: {report['summary']['medium']}")
    print(f"  Low: {report['summary']['low']}")
    print(f"\nReport saved to: {report_path}")
    
    # Print details
    if issues:
        print("\nIssue Details:")
        print("-" * 70)
        for issue in issues:
            print(f"\nIssue #{issue['id']}:")
            print(f"  File: {issue['file']}")
            print(f"  Lines: {issue['line_numbers']}")
            print(f"  Original: {issue['original']}")
            print(f"  Fixed: {issue['updated']}")
            print(f"  Explanation: {issue['fix_explanation']}")
        print("=" * 70)
        print(f"\n❌ FAILED: Found {len(issues)} code quality issue(s)")
        return 1
    else:
        print("\n✅ PASSED: No unused parameter issues detected")
        print("=" * 70)
        return 0


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
