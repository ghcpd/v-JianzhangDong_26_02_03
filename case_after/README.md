# PrettyTable - Case Before (Issue PR138)

This is a minimal but complete reproduction of the issue where the `options` parameter 
is unused in the `_format_row` and `_format_rows` methods.

## Issue Description

The `_format_rows` method accepts an `options` parameter and passes it to `_format_row`,
but `_format_row` never actually uses this parameter. This is an unused argument that 
should be removed.

## Bug Location

In `src/prettytable/prettytable.py`:

1. Line ~145: `def _format_row(self, row, options):` - The `options` parameter is declared but never used
2. Line ~151: `def _format_rows(self, rows, options):` - Passes unused `options` to `_format_row`
3. Multiple call sites pass `options` unnecessarily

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
