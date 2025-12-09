"""
After reading the spec files using read_spec.py, we need to unify the raw data into a single json
file. The unified data is organized by the value of L, making it easy to access all scans with
a specific L value.

Note: The energy values are multiplied by -1 during unification to convert from energy loss 
convention (negative = energy gain) to the standard RIXS convention where positive energy 
corresponds to energy loss (excitations).
"""

import json
import os
from pathlib import Path
from collections import defaultdict


def load_raw_json_files(raw_dir: str) -> list[dict]:
    """Load all JSON files from the raw data directory."""
    json_files = []
    for filename in sorted(os.listdir(raw_dir)):
        if filename.endswith('.json') and not filename.startswith('unified'):
            filepath = os.path.join(raw_dir, filename)
            with open(filepath, 'r') as f:
                data = json.load(f)
                json_files.append(data)
    return json_files


def process_scan(scan: dict, file_name: str) -> dict:
    """
    Process a single scan and extract the relevant data in the unified format.
    
    Args:
        scan: The scan dictionary from the raw JSON file
        file_name: The original file name for metadata
    
    Returns:
        A dictionary with the unified format:
        {
            "H": float,
            "K": float, 
            "L": float,
            "energy": list,
            "intensity": list (SPC data),
            "mirror": float (first value from Mirror current / 1e6),
            "meta_data": dict (xsam, ysam, zsam, th, phi, chi, rtth, scan_number, file_name, ecalib)
        }
    """
    metadata = scan['metadata']
    data = scan['data']
    
    # Extract the main data fields
    # Note: Energy is multiplied by -1 to convert to standard RIXS convention
    # (positive energy = energy loss / excitations)
    unified_entry = {
        "H": metadata['H'],
        "K": metadata['K'],
        "L": metadata['L'],
        "energy": [-e for e in data['Energy']],  # Multiply by -1
        "intensity": data['SPC'],
        "mirror": data['Mirror current / 1e6'][0],  # First value only
        "meta_data": {
            "xsam": metadata['xsam'],
            "ysam": metadata['ysam'],
            "zsam": metadata['zsam'],
            "th": metadata['th'],
            "phi": metadata['phi'],
            "chi": metadata['chi'],
            "rtth": metadata['rtth'],
            "scan_number": scan['scan_number'],
            "file_name": file_name,
            "ecalib": scan['ecalib']
        }
    }
    
    return unified_entry


def unify_raw_data(raw_dir: str, output_file: str) -> dict:
    """
    Unify all raw JSON files into a single dictionary organized by L value.
    
    Args:
        raw_dir: Path to the directory containing raw JSON files
        output_file: Path to save the unified JSON file
    
    Returns:
        The unified data dictionary
    """
    # Load all JSON files
    json_files = load_raw_json_files(raw_dir)
    
    # Organize data by L value
    unified_data = defaultdict(list)
    
    # Track seen (file_name, scan_number) pairs for deduplication
    seen_scans = set()
    duplicate_count = 0
    
    for file_data in json_files:
        file_name = file_data['file_name']
        
        for scan in file_data['scans']:
            # Check for duplicates based on file_name and scan_number
            scan_key = (file_name, scan['scan_number'])
            if scan_key in seen_scans:
                duplicate_count += 1
                continue
            seen_scans.add(scan_key)
            
            # Process the scan
            processed = process_scan(scan, file_name)
            
            # Use L value as the key (converted to string)
            l_value = str(processed['L'])
            unified_data[l_value].append(processed)
    
    # Convert to regular dict and add information header
    result = {
        "information": "Access data via the value of L. Each L key contains a list of scans with that L value.",
        **dict(sorted(unified_data.items(), key=lambda x: float(x[0])))
    }
    
    # Save to file
    with open(output_file, 'w') as f:
        json.dump(result, f, indent=2)
    
    print(f"Unified data saved to: {output_file}")
    print(f"Total L values: {len(unified_data)}")
    print(f"L values: {sorted(unified_data.keys(), key=float)}")
    if duplicate_count > 0:
        print(f"Skipped {duplicate_count} duplicate scan(s)")
    
    # Print summary
    print("\nSummary of scans per L value:")
    for l_val in sorted(unified_data.keys(), key=float):
        print(f"  L={l_val}: {len(unified_data[l_val])} scans")
    
    return result


if __name__ == "__main__":
    # Define paths
    script_dir = Path(__file__).parent
    raw_dir = script_dir.parent / "data" / "raw"
    output_file = raw_dir / "unified_data.json"
    
    # Run unification
    unified = unify_raw_data(str(raw_dir), str(output_file))
