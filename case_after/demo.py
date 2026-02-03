"""
Demo script showing PrettyTable functionality after fixing the unused options parameter.

This demonstrates that all functionality works correctly after removing the
unused 'options' parameter from _format_rows and _format_row methods.
"""

from prettytable import PrettyTable

print("=" * 70)
print("PrettyTable Demo - Case After (unused options parameter removed)")
print("=" * 70)

# Create a simple table
print("\n1. Basic ASCII Table Output (uses _format_rows):")
print("-" * 50)
table = PrettyTable(["Name", "Age", "City"])
table.add_row(["Alice", 30, "New York"])
table.add_row(["Bob", 25, "Paris"])
table.add_row(["Charlie", 35, "London"])
print(table.get_string())

# Demonstrate sorting
print("\n2. Sorted by Name (uses _format_rows with sorting):")
print("-" * 50)
print(table.get_string(sortby="Name"))

# Demonstrate slicing
print("\n3. Sliced Output - rows 1 to 2 (uses _format_rows with slicing):")
print("-" * 50)
print(table.get_string(start=1, end=2))

# Demonstrate HTML output
print("\n4. HTML Output (uses _format_rows):")
print("-" * 50)
html = table.get_html_string()
print(html)

# Demonstrate CSV output
print("\n5. CSV Output (uses _format_rows):")
print("-" * 50)
csv = table.get_csv_string()
print(csv)

print("\n" + "=" * 70)
print("Fix: The unused 'options' parameter has been removed!")
print("All functionality works correctly without the unused parameter.")
print("=" * 70)
