#!/usr/bin/env python
# Minimal PrettyTable implementation demonstrating the unused 'options' parameter issue

import re

# hrule styles
FRAME = 0
ALL = 1
NONE = 2
HEADER = 3

_re = re.compile(r"\033\[[0-9;]*m|\033\(B")


def _get_size(text):
    """Get display width and height of text"""
    lines = text.split("\n")
    height = len(lines)
    width = max(len(_re.sub("", line)) for line in lines)
    return width, height


class PrettyTable:
    def __init__(self, field_names=None, **kwargs):
        """Return a new PrettyTable instance"""
        
        # Data
        self._field_names = []
        self._rows = []
        self._widths = []
        
        # Options
        self._options = [
            "fields", "start", "end", "sortby", "reversesort", "sort_key",
            "header", "border", "hrules", "vrules", "int_format", "float_format",
            "padding_width", "left_padding_width", "right_padding_width",
            "vertical_char", "horizontal_char", "junction_char",
            "print_empty", "oldsortslice", "title"
        ]
        
        # Set defaults
        self._title = kwargs.get("title", None)
        self._start = kwargs.get("start", 0)
        self._end = kwargs.get("end", None)
        self._fields = kwargs.get("fields", None)
        self._header = kwargs.get("header", True)
        self._border = kwargs.get("border", True)
        self._hrules = kwargs.get("hrules", FRAME)
        self._vrules = kwargs.get("vrules", ALL)
        self._sortby = kwargs.get("sortby", None)
        self._reversesort = kwargs.get("reversesort", False)
        self._sort_key = kwargs.get("sort_key", lambda x: x)
        self._padding_width = kwargs.get("padding_width", 1)
        self._left_padding_width = kwargs.get("left_padding_width", None)
        self._right_padding_width = kwargs.get("right_padding_width", None)
        self._vertical_char = kwargs.get("vertical_char", "|")
        self._horizontal_char = kwargs.get("horizontal_char", "-")
        self._junction_char = kwargs.get("junction_char", "+")
        self._print_empty = kwargs.get("print_empty", True)
        self._oldsortslice = kwargs.get("oldsortslice", False)
        
        # Column specific options
        self._align = {}
        self._valign = {}
        self._int_format = {}
        self._float_format = {}
        
        if field_names:
            self.field_names = field_names
    
    @property
    def field_names(self):
        """List of field names"""
        return self._field_names
    
    @field_names.setter
    def field_names(self, val):
        if not val:
            val = []
        self._field_names = val
        for field in val:
            if field not in self._align:
                self._align[field] = "c"
            if field not in self._valign:
                self._valign[field] = "t"
    
    @property
    def rowcount(self):
        return len(self._rows)
    
    def add_row(self, row):
        """Add a row to the table"""
        if self._field_names and len(row) != len(self._field_names):
            raise Exception(
                f"Row has {len(row)} values, but table has "
                f"{len(self._field_names)} columns!"
            )
        self._rows.append(list(row))
    
    def add_column(self, fieldname, column):
        """Add a column to the table"""
        if len(self._rows) > 0 and len(column) != len(self._rows):
            raise Exception(
                f"Column length {len(column)} does not match number of rows "
                f"{len(self._rows)}"
            )
        
        self._field_names.append(fieldname)
        self._align[fieldname] = "c"
        self._valign[fieldname] = "t"
        
        for i, value in enumerate(column):
            if i < len(self._rows):
                self._rows[i].append(value)
            else:
                self._rows.append([value])
    
    def _format_value(self, field, value):
        """Format a value for display"""
        if isinstance(value, int) and field in self._int_format:
            value = ("%%%sd" % self._int_format[field]) % value
        elif isinstance(value, float) and field in self._float_format:
            value = ("%%%sf" % self._float_format[field]) % value
        return str(value)
    
    def _get_options(self, kwargs):
        """Build options dictionary from kwargs"""
        options = {}
        for option in self._options:
            if option in kwargs:
                options[option] = kwargs[option]
            else:
                options[option] = getattr(self, "_" + option)
        return options
    
    def _get_rows(self, options):
        """Get rows for display, with sorting and slicing applied"""
        rows = self._rows[:]
        
        # Sort if needed
        if options["sortby"]:
            sortindex = self._field_names.index(options["sortby"])
            # Decorate-Sort-Undecorate
            rows = [[row[sortindex]] + row for row in rows]
            rows.sort(reverse=options["reversesort"], key=options["sort_key"])
            rows = [row[1:] for row in rows]
        
        # Slice if necessary
        if not options["oldsortslice"]:
            rows = rows[options["start"]: options["end"]]
        
        return rows
    
    # BUG: The 'options' parameter is never used in _format_row
    def _format_row(self, row, options):
        """Format a row for display"""
        return [
            self._format_value(field, value)
            for (field, value) in zip(self._field_names, row)
        ]
    
    # BUG: The 'options' parameter is passed but never used
    def _format_rows(self, rows, options):
        """Format rows for display"""
        return [self._format_row(row, options) for row in rows]
    
    def _compute_widths(self, rows, options):
        """Compute column widths"""
        if options["header"]:
            widths = [_get_size(field)[0] for field in self._field_names]
        else:
            widths = len(self.field_names) * [0]
        
        for row in rows:
            for index, value in enumerate(row):
                widths[index] = max(widths[index], _get_size(value)[0])
        
        self._widths = widths
    
    def _get_padding_widths(self, options):
        """Get padding widths for columns"""
        if options["left_padding_width"] is not None:
            lpad = options["left_padding_width"]
        else:
            lpad = options["padding_width"]
        if options["right_padding_width"] is not None:
            rpad = options["right_padding_width"]
        else:
            rpad = options["padding_width"]
        return lpad, rpad
    
    def _stringify_row(self, row, options):
        """Convert a row to a string"""
        lpad, rpad = self._get_padding_widths(options)
        bits = []
        
        if options["border"]:
            if options["vrules"] in (ALL, FRAME):
                bits.append(options["vertical_char"])
        
        for field, value, width in zip(self._field_names, row, self._widths):
            if options["fields"] and field not in options["fields"]:
                continue
            
            # Pad the value
            padding = width - _get_size(value)[0]
            align = self._align.get(field, "c")
            
            if align == "l":
                padded = value + " " * padding
            elif align == "r":
                padded = " " * padding + value
            else:  # center
                padded = " " * (padding // 2) + value + " " * (padding - padding // 2)
            
            bits.append(" " * lpad + padded + " " * rpad)
            
            if options["border"] and options["vrules"] == ALL:
                bits.append(options["vertical_char"])
        
        if options["border"] and options["vrules"] == FRAME:
            bits.append(options["vertical_char"])
        
        return "".join(bits)
    
    def _stringify_hrule(self, options):
        """Generate a horizontal rule"""
        if not options["border"]:
            return ""
        
        lpad, rpad = self._get_padding_widths(options)
        bits = [options["junction_char"]]
        
        for field, width in zip(self._field_names, self._widths):
            if options["fields"] and field not in options["fields"]:
                continue
            bits.append(options["horizontal_char"] * (width + lpad + rpad))
            bits.append(options["junction_char"])
        
        return "".join(bits)
    
    def get_string(self, **kwargs):
        """Return string representation of table"""
        options = self._get_options(kwargs)
        lines = []
        
        # Get rows
        rows = self._get_rows(options)
        
        # Format rows - BUG: options parameter passed but not used
        formatted_rows = self._format_rows(rows, options)
        
        # Compute widths
        self._compute_widths(formatted_rows, options)
        
        # Build table
        hrule = self._stringify_hrule(options)
        
        # Top border
        if options["border"] and options["hrules"] in (ALL, FRAME):
            lines.append(hrule)
        
        # Header
        if options["header"]:
            header_row = self._field_names
            lines.append(self._stringify_row(header_row, options))
            if options["border"] and options["hrules"] in (ALL, HEADER, FRAME):
                lines.append(hrule)
        
        # Data rows
        for row in formatted_rows:
            lines.append(self._stringify_row(row, options))
            if options["border"] and options["hrules"] == ALL:
                lines.append(hrule)
        
        # Bottom border
        if options["border"] and options["hrules"] in (FRAME,):
            if not (options["hrules"] == ALL and len(formatted_rows) > 0):
                lines.append(hrule)
        
        return "\n".join(lines)
    
    def get_html_string(self, **kwargs):
        """Return HTML representation of table"""
        options = self._get_options(kwargs)
        lines = ["<table>"]
        
        # Header
        if options["header"]:
            lines.append("    <thead>")
            lines.append("        <tr>")
            for field in self._field_names:
                if options["fields"] and field not in options["fields"]:
                    continue
                lines.append(f"            <th>{field}</th>")
            lines.append("        </tr>")
            lines.append("    </thead>")
        
        # Data - BUG: options parameter passed but not used
        lines.append("    <tbody>")
        rows = self._get_rows(options)
        formatted_rows = self._format_rows(rows, options)
        for row in formatted_rows:
            lines.append("        <tr>")
            for field, datum in zip(self._field_names, row):
                if options["fields"] and field not in options["fields"]:
                    continue
                lines.append(f"            <td>{datum}</td>")
            lines.append("        </tr>")
        lines.append("    </tbody>")
        lines.append("</table>")
        
        return "\n".join(lines)
    
    def get_csv_string(self, **kwargs):
        """Return CSV representation of table"""
        options = self._get_options(kwargs)
        lines = []
        
        # Header
        if options["header"]:
            lines.append(",".join(self._field_names))
        
        # Data - BUG: options parameter passed but not used
        rows = self._get_rows(options)
        formatted_rows = self._format_rows(rows, options)
        for row in formatted_rows:
            lines.append(",".join(row))
        
        return "\n".join(lines)
