#!/usr/bin/env python3
"""
Standalone script to run the RIXS fitting.
Run from project root: python3 rixs_fit/run_fit.py
"""

import sys
from pathlib import Path

# Add project root to path
project_root = Path(__file__).parent.parent
sys.path.insert(0, str(project_root))

from rixs_fit.model.model import fit_all_spectra

if __name__ == "__main__":
    data_path = project_root / "data" / "raw" / "unified_data.json"
    output_path = project_root / "data" / "rixs_fit" / "fit_params.json"
    
    print(f"Data path: {data_path}")
    print(f"Output path: {output_path}")
    
    fit_all_spectra(data_path, output_path, verbose=True)

