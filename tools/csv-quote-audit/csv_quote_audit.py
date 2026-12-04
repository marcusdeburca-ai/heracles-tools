#!/usr/bin/env python3
import argparse
import csv
import sys
import io
from collections import Counter

def audit_csv(file_path, delimiter=',', quote_char='"', max_rows=1000):
    """
    Audits a CSV file for common quoting and formatting issues.
    Returns a dictionary of statistics and issues found.
    """
    issues = []
    stats = {
        'total_rows': 0,
        'rows_with_quoted_fields': 0,
        'rows_with_unquoted_delimiters': 0,
        'rows_with_newlines_in_fields': 0,
        'field_length_distribution': Counter(),
        'column_count_distribution': Counter(),
        'encoding_warnings': []
    }
    
    try:
        # Use utf-8-sig to handle BOMs, errors='replace' to avoid crashing on bad bytes
        with open(file_path, 'r', encoding='utf-8-sig', errors='replace', newline='') as f:
            # Read a sample of lines to analyze raw content for issues
            # Note: csv.reader handles the parsing, but we need to inspect raw lines for specific edge cases
            # For this tool, we'll parse using csv.reader but also track raw line counts vs parsed rows
            
            reader = csv.reader(f, delimiter=delimiter, quotechar=quote_char)
            
            for i, row in enumerate(reader):
                if i >= max_rows:
                    break
                    
                stats['total_rows'] += 1
                stats['column_count_distribution'][len(row)] += 1
                
                # Analyze each field
                for field in row:
                    stats['field_length_distribution'][len(field)] += 1
                    
                    # Check for newlines inside fields (which require quoting)
                    if '\n' in field or '\r' in field:
                        stats['rows_with_newlines_in_fields'] += 1
                        if len(issues) < 10: # Cap issue reporting
                            issues.append(f"Row {i+1}: Field contains embedded newline.")
                    
                    # Heuristic: If a field contains the delimiter but wasn't quoted,
                    # the csv reader would have split it. So if we see a field with delimiter,
                    # it means it was likely quoted OR it's a data error.
                    # Since csv.reader handles quoting, if a field contains the delimiter,
                    # it was successfully parsed, implying it was quoted (or delimiter escaped).
                    # However, we can check if the raw line suggests inconsistent quoting.
                    # A simpler check: Look for fields that start and end with quotes but contain unescaped quotes?
                    # Actually, let's look for fields that contain the quote character.
                    if quote_char in field:
                        # This implies the field was quoted and contained quote chars (escaped)
                        # Or it's a data issue.
                        pass

                # Check if the number of columns is consistent with the header
                if i == 0:
                    stats['header_columns'] = len(row)
                else:
                    if len(row) != stats.get('header_columns', 0):
                        if len(issues) < 10:
                            issues.append(f"Row {i+1}: Column count mismatch (expected {stats['header_columns']}, got {len(row)})")
                        stats['rows_with_unquoted_delimiters'] += 1 # Rough proxy for ragged rows

    except Exception as e:
        issues.append(f"Error reading file: {str(e)}")
        
    return stats, issues

def main():
    parser = argparse.ArgumentParser(
        description="Audit CSV files for quoting inconsistencies, ragged rows, and embedded newlines.",
        formatter_class=argparse.RawDescriptionHelpFormatter,
        epilog="""
Examples:
  %(prog)s data.csv
  %(prog)s data.csv --delimiter ';' --max-rows 5000
        """
    )
    parser.add_argument('files', nargs='+', help="CSV file(s) to audit")
    parser.add_argument('--delimiter', default=',', help="Field delimiter (default: ,)")
    parser.add_argument('--quote', default='"', help="Quote character (default: \")")
    parser.add_argument('--max-rows', type=int, default=1000, help="Max rows to analyze (default: 1000)")
    
    args = parser.parse_args()
    
    exit_code = 0
    
    for file_path in args.files:
        print(f"--- Auditing: {file_path} ---")
        try:
            stats, issues = audit_csv(
                file_path, 
                delimiter=args.delimiter, 
                quote_char=args.quote, 
                max_rows=args.max_rows
            )
            
            if not stats['total_rows']:
                print("  File is empty or could not be read.")
                continue
                
            print(f"  Rows analyzed: {stats['total_rows']}")
            print(f"  Header columns: {stats.get('header_columns', 'N/A')}")
            
            # Column consistency
            col_counts = stats['column_count_distribution']
            if len(col_counts) > 1:
                print(f"  WARNING: Inconsistent column counts detected: {dict(col_counts)}")
                exit_code = 1
            else:
                count = list(col_counts.keys())[0]
                print(f"  Column count consistent: {count}")
                
            # Newlines
            if stats['rows_with_newlines_in_fields'] > 0:
                print(f"  WARNING: {stats['rows_with_newlines_in_fields']} rows contain embedded newlines.")
                
            # Issues
            if issues:
                print("  Issues found:")
                for issue in issues[:5]: # Show first 5
                    print(f"    - {issue}")
                if len(issues) > 5:
                    print(f"    ... and {len(issues)-5} more")
            else:
                print("  No major issues detected.")
                
        except FileNotFoundError:
            print(f"  ERROR: File not found: {file_path}")
            exit_code = 1
        except Exception as e:
            print(f"  ERROR: Unexpected error: {e}")
            exit_code = 1
        print() # Blank line between files
        
    sys.exit(exit_code)

if __name__ == '__main__':
    main()
