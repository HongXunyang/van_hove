"""
Read spec files and save as JSON.

This module parses SPEC format files commonly used in synchrotron experiments,
extracting scan metadata and spectroscopic data.

Data Processing Steps:
----------------------
1. Deduplication: If multiple scans have the same scan_number, only the last 
   occurrence is kept. This handles cases where a scan was repeated/overwritten
   in the original spec file.

2. what is not included in this process: sometimes the L values are written as, for example, 3.197,
   3.21, etc, while in the logbook they are all 3.2. Therefore, after generating the json file, I
   manually round it up to match the values in the logbook.
"""

import os
import json
import re


def read_spec_file(file_path):
    """
    Read a spec file and return a dictionary with all scans data.
    
    Parameters
    ----------
    file_path : str
        Path to the spec file
        
    Returns
    -------
    dict
        Dictionary containing:
        - file_name: Name of the spec file
        - scans: List of scan dictionaries with metadata and data
    """
    with open(file_path, 'r') as f:
        content = f.read()
    
    file_name = os.path.basename(file_path)
    
    # Split content into scans (each scan starts with #S)
    scan_blocks = re.split(r'(?=^#S\s+\d+)', content, flags=re.MULTILINE)
    
    result = {
        'file_name': file_name,
        'scans': []
    }
    
    for block in scan_blocks:
        if not block.strip() or not block.strip().startswith('#S'):
            continue
            
        scan_data = _parse_scan_block(block)
        if scan_data:
            result['scans'].append(scan_data)
    
    # Deduplicate scans by scan_number, keeping the last occurrence
    result['scans'] = _deduplicate_scans(result['scans'])
    
    return result


def _deduplicate_scans(scans):
    """
    Remove duplicate scans by scan_number, keeping only the last occurrence.
    
    Iterates backwards through the list to keep the last occurrence of each
    scan_number, then reverses to maintain original order.
    
    Parameters
    ----------
    scans : list
        List of scan dictionaries
        
    Returns
    -------
    list
        Deduplicated list of scans with original order preserved
    """
    seen_scan_numbers = set()
    deduplicated = []
    
    # Iterate backwards to keep the last occurrence
    for scan in reversed(scans):
        scan_number = scan['scan_number']
        if scan_number not in seen_scan_numbers:
            seen_scan_numbers.add(scan_number)
            deduplicated.append(scan)
    
    # Reverse to restore original order
    deduplicated.reverse()
    
    return deduplicated


def _parse_scan_block(block):
    """
    Parse a single scan block and extract metadata and data.
    
    Parameters
    ----------
    block : str
        Text block for a single scan
        
    Returns
    -------
    dict
        Parsed scan data with scan_number, metadata, ecalib, and data
    """
    lines = block.strip().split('\n')
    
    scan_info = {
        'scan_number': None,
        'metadata': {},
        'ecalib': None,
        'data': {
            'Energy': [],
            'SPC': [],
            'Mirror current / 1e6': []
        }
    }
    
    # Parse header names and values from #O and #P lines
    header_names = {}  # {row_idx: [list of names]}
    header_values = {}  # {row_idx: [list of values]}
    
    data_headers = []
    reading_data = False
    expected_columns = 0
    pending_data_line = ""  # For handling split lines
    
    for line in lines:
        # Don't strip the line entirely - we need to detect if it's a continuation
        stripped_line = line.strip()
        
        # Extract scan number from #S line (second number, e.g., "#S 12  13 - ..." -> 13)
        if stripped_line.startswith('#S'):
            match = re.match(r'#S\s+\d+\s+(\d+)', stripped_line)
            if match:
                scan_info['scan_number'] = int(match.group(1))
        
        # Extract header names from #O lines
        elif stripped_line.startswith('#O'):
            match = re.match(r'#O(\d+)\s+(.+)', stripped_line)
            if match:
                idx = int(match.group(1))
                names = match.group(2).split()
                header_names[idx] = names
        
        # Extract header values from #P lines
        elif stripped_line.startswith('#P'):
            match = re.match(r'#P(\d+)\s+(.+)', stripped_line)
            if match:
                idx = int(match.group(1))
                values = match.group(2).split()
                header_values[idx] = [float(v) for v in values]
        
        # Extract Ecalib from #C line
        elif stripped_line.startswith('#C') and 'Ecalib:' in stripped_line:
            match = re.search(r'Ecalib:\s+([\d.]+)', stripped_line)
            if match:
                scan_info['ecalib'] = float(match.group(1))
        
        # Extract data column headers from #L line
        elif stripped_line.startswith('#L'):
            # Remove "#L" prefix and split by two or more spaces
            header_str = stripped_line[2:].strip()
            data_headers = re.split(r'\s{2,}', header_str)
            expected_columns = len(data_headers)
            reading_data = True
        
        # Skip comment and empty lines when reading data
        elif reading_data and stripped_line and not stripped_line.startswith('#'):
            # Handle potential line continuation (data split across lines)
            if pending_data_line:
                full_line = pending_data_line + " " + stripped_line
                pending_data_line = ""
            else:
                full_line = stripped_line
            
            values = full_line.split()
            
            # Check if we have the expected number of columns
            if len(values) < expected_columns:
                # Line might be split, save for continuation
                pending_data_line = full_line
                continue
            
            # Parse the data row
            _parse_data_row(values, data_headers, scan_info['data'])
    
    # Extract specific metadata values
    # Mapping: parameter_name -> (row_index, column_index)
    metadata_mapping = {
        'H': (15, 5),
        'K': (15, 6),
        'L': (15, 7),
        'xsam': (11, 2),
        'ysam': (11, 3),
        'zsam': (11, 4),
        'th': (10, 7),
        'phi': (11, 1),
        'chi': (11, 0),
        'rtth': (11, 5)
    }
    
    for name, (row_idx, col_idx) in metadata_mapping.items():
        if row_idx in header_values and col_idx < len(header_values[row_idx]):
            scan_info['metadata'][name] = header_values[row_idx][col_idx]
    
    return scan_info


def _parse_data_row(values, headers, data_dict):
    """
    Parse a single data row and append values to the data dictionary.
    
    Parameters
    ----------
    values : list
        List of string values from the data row
    headers : list
        List of column header names
    data_dict : dict
        Dictionary to append parsed values to
    """
    # Create a mapping of header name to column index
    header_to_idx = {h: i for i, h in enumerate(headers)}
    
    # Extract the columns we need
    columns_to_extract = ['Energy', 'SPC', 'Mirror current / 1e6']
    
    for col_name in columns_to_extract:
        if col_name in header_to_idx:
            idx = header_to_idx[col_name]
            if idx < len(values):
                try:
                    data_dict[col_name].append(float(values[idx]))
                except ValueError:
                    pass  # Skip invalid values


def save_to_json(data, output_path):
    """
    Save the parsed data to a JSON file.
    
    Parameters
    ----------
    data : dict
        Parsed spec file data
    output_path : str
        Path to save the JSON file
    """
    with open(output_path, 'w') as f:
        json.dump(data, f, indent=2)
    print(f"Data saved to {output_path}")


def main(file_path, output_path=None):
    """
    Main function to read a spec file and save as JSON.
    
    Parameters
    ----------
    file_path : str
        Path to the spec file
    output_path : str, optional
        Path to save the JSON file. If not provided, uses the same name as
        the spec file with .json extension
        
    Returns
    -------
    dict
        Parsed spec file data
    """
    data = read_spec_file(file_path)
    
    if output_path is None:
        output_path = file_path.replace('.spec', '.json')
    
    save_to_json(data, output_path)
    
    return data


if __name__ == '__main__':
    # Process multiple spec files
    folder = "/Users/hongxunyang/workplace/lagacy_data/2023_10_esrf/data/sco/"
    file_names = [
        "20231005_SCO_1_00_225706_cal.spec",
        "20231006_SCO_1_00_cal_new.spec",
        "20231008_SCO_1_00_cal.spec",
    ]
    
    for file_name in file_names:
        file_path = os.path.join(folder, file_name)
        print(f"\n{'='*60}")
        print(f"Processing: {file_name}")
        print('='*60)
        
        try:
            data = main(file_path)
            
            # Print summary
            print(f"Number of scans: {len(data['scans'])}")
            for scan in data['scans']:
                print(f"\nScan {scan['scan_number']}:")
                print(f"  Ecalib: {scan['ecalib']} meV/Pixel")
                print(f"  Metadata: {scan['metadata']}")
                print(f"  Data points: {len(scan['data']['Energy'])}")
        except FileNotFoundError:
            print(f"File not found: {file_path}")


""" 
# Side note:

in SCO_1/20231005_SCO_1_00_2023_10_05_225706.spec or json, there are two scan 15, so I deleted the
first one in the json file, but not in the spec file.


"""

