# PrettyTable - Case After (Issue PR138 Fixed)

This is the fixed version where the unused `options` parameter has been removed 
from the `_format_row` and `_format_rows` methods.

## What Was Fixed

The issue has been resolved by:

1. Removing the unused `options` parameter from `_format_row` method signature
2. Removing the `options` parameter from `_format_rows` method signature
3. Updating all call sites to no longer pass the `options` argument

## Changes Made

In `src/prettytable/prettytable.py`:

- Line ~145: `def _format_row(self, row):` - Removed unused `options` parameter
- Line ~151: `def _format_rows(self, rows):` - Removed `options` parameter and updated call
- Line ~226: `formatted_rows = self._format_rows(rows)` - Removed `options` argument
- Line ~269: `formatted_rows = self._format_rows(rows)` - Removed `options` argument  
- Line ~287: `formatted_rows = self._format_rows(rows)` - Removed `options` argument

## Installation

```bash
pip install -e .
```

## Running Tests

```bash
pytest tests/
```

## Usage Example

```python
from prettytable import PrettyTable

table = PrettyTable(["Name", "Age", "City"])
table.add_row(["Alice", 30, "New York"])
table.add_row(["Bob", 25, "Paris"])
print(table.get_string())
```
