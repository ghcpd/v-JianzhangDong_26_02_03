"""Tests for PrettyTable with 'options' parameter removed from formatting methods"""

import pytest
import inspect
from prettytable import PrettyTable, ALL, FRAME, HEADER, NONE


class TestBasicFunctionality:
    """Test basic table functionality"""
    
    def test_create_empty_table(self):
        """Test creating an empty table"""
        table = PrettyTable()
        assert table.rowcount == 0
    
    def test_create_table_with_field_names(self):
        """Test creating a table with field names"""
        table = PrettyTable(["Name", "Age", "City"])
        assert table.field_names == ["Name", "Age", "City"]
    
    def test_add_row(self):
        """Test adding a row to the table"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        assert table.rowcount == 1
    
    def test_add_multiple_rows(self):
        """Test adding multiple rows"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        table.add_row(["Charlie", 35])
        assert table.rowcount == 3
    
    def test_add_column(self):
        """Test adding a column"""
        table = PrettyTable()
        table.add_column("Name", ["Alice", "Bob", "Charlie"])
        assert table.field_names == ["Name"]
        assert table.rowcount == 3


class TestStringOutput:
    """Test string output methods that use _format_rows"""
    
    def test_get_string_simple(self):
        """Test basic get_string output"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        output = table.get_string()
        
        assert "Name" in output
        assert "Age" in output
        assert "Alice" in output
        assert "Bob" in output
        assert "30" in output
        assert "25" in output
    
    def test_get_string_with_sorting(self):
        """Test get_string with sorting - demonstrates _format_rows usage"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Charlie", 35])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        
        output = table.get_string(sortby="Name")
        lines = output.split("\n")
        # Find data lines (skip header and borders)
        data_lines = [l for l in lines if "Alice" in l or "Bob" in l or "Charlie" in l]
        
        # Check that Alice comes before Bob and Charlie
        alice_idx = next(i for i, l in enumerate(data_lines) if "Alice" in l)
        bob_idx = next(i for i, l in enumerate(data_lines) if "Bob" in l)
        charlie_idx = next(i for i, l in enumerate(data_lines) if "Charlie" in l)
        
        assert alice_idx < bob_idx < charlie_idx
    
    def test_get_string_with_slicing(self):
        """Test get_string with start/end parameters"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        table.add_row(["Charlie", 35])
        
        output = table.get_string(start=1, end=2)
        assert "Bob" in output
        assert "Alice" not in output
        assert "Charlie" not in output


class TestHTMLOutput:
    """Test HTML output which also uses _format_rows"""
    
    def test_get_html_string(self):
        """Test HTML output"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        
        html = table.get_html_string()
        
        assert "<table>" in html
        assert "</table>" in html
        assert "<thead>" in html
        assert "<tbody>" in html
        assert "<th>Name</th>" in html
        assert "<th>Age</th>" in html
        assert "<td>Alice</td>" in html
        assert "<td>30</td>" in html
    
    def test_get_html_string_with_sorting(self):
        """Test HTML output with sorting"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Bob", 25])
        table.add_row(["Alice", 30])
        
        html = table.get_html_string(sortby="Name")
        
        # Alice should appear before Bob in HTML
        alice_pos = html.find("Alice")
        bob_pos = html.find("Bob")
        assert alice_pos < bob_pos


class TestCSVOutput:
    """Test CSV output which also uses _format_rows"""
    
    def test_get_csv_string(self):
        """Test CSV output"""
        table = PrettyTable(["Name", "Age", "City"])
        table.add_row(["Alice", 30, "New York"])
        table.add_row(["Bob", 25, "Paris"])
        
        csv = table.get_csv_string()
        lines = csv.split("\n")
        
        assert "Name,Age,City" in lines[0]
        assert "Alice,30,New York" in lines[1]
        assert "Bob,25,Paris" in lines[2]


class TestFormatting:
    """Test formatting features that should work with _format_row"""
    
    def test_integer_formatting(self):
        """Test integer formatting"""
        table = PrettyTable(["Name", "Value"])
        table.add_row(["Item", 42])
        
        output = table.get_string()
        assert "42" in output
    
    def test_float_formatting(self):
        """Test float formatting"""
        table = PrettyTable(["Name", "Price"])
        table.add_row(["Item", 19.99])
        
        output = table.get_string()
        assert "19.99" in output
    
    def test_mixed_types(self):
        """Test mixed data types"""
        table = PrettyTable(["String", "Int", "Float"])
        table.add_row(["Test", 42, 3.14])
        
        output = table.get_string()
        assert "Test" in output
        assert "42" in output
        assert "3.14" in output


class TestUnusedOptionsParameter:
    """Tests updated to verify options parameter removal in formatting methods"""
    
    def test_format_row_signature_and_output(self):
        """_format_row should not accept an 'options' parameter and should format values consistently"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        
        # Signature check
        sig = inspect.signature(table._format_row)
        assert "options" not in sig.parameters
        
        # Behavior check
        row = table._rows[0]
        formatted = table._format_row(row)
        assert formatted == ["Alice", "30"]
    
    def test_format_rows_signature_and_output(self):
        """_format_rows should not accept 'options' parameter and should format rows"""
        table = PrettyTable(["Name", "Age"])
        table.add_row(["Alice", 30])
        table.add_row(["Bob", 25])
        
        sig = inspect.signature(table._format_rows)
        assert "options" not in sig.parameters
        
        formatted = table._format_rows(table._rows)
        assert formatted == [["Alice", "30"], ["Bob", "25"]]


class TestMultipleCallSites:
    """Test that all call sites of _format_rows work correctly"""
    
    def test_get_string_calls_format_rows(self):
        """Test that get_string uses _format_rows correctly"""
        table = PrettyTable(["A", "B"])
        table.add_row([1, 2])
        result = table.get_string()
        assert result is not None
        assert "1" in result
    
    def test_get_html_string_calls_format_rows(self):
        """Test that get_html_string uses _format_rows correctly"""
        table = PrettyTable(["A", "B"])
        table.add_row([1, 2])
        result = table.get_html_string()
        assert result is not None
        assert "<td>1</td>" in result
    
    def test_get_csv_string_calls_format_rows(self):
        """Test that get_csv_string uses _format_rows correctly"""
        table = PrettyTable(["A", "B"])
        table.add_row([1, 2])
        result = table.get_csv_string()
        assert result is not None
        assert "1,2" in result


if __name__ == "__main__":
    pytest.main([__file__, "-v"])