"""Visualize magnon dispersion along high-symmetry directions: H=K and H+K=0.5."""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path

# =============================================================================
# PATHS
# =============================================================================
DATA_PATH = Path(__file__).parent.parent / "data" / "rixs_fit" / "fit_params.json"
OUTPUT_DIR = Path(__file__).parent.parent / "figures" / "rixs_fit"
OUTPUT_DIR.mkdir(parents=True, exist_ok=True)

# =============================================================================
# DATA FILTERING
# =============================================================================

# --- Uncertainty mask ---
# If enabled, only show data points with magnon uncertainty below threshold
ENABLE_UNCERTAINTY_MASK = True
UNCERTAINTY_THRESHOLD = 0.05  # eV

# =============================================================================
# DESIGN / STYLE CONFIGURATION
# =============================================================================

# --- Line selection tolerances ---
# Points are selected if they satisfy |H - K| < HK_TOLERANCE for H=K line
# or |H + K - 0.5| < HK_SUM_TOLERANCE for H+K=0.5 line
HK_TOLERANCE = 0.08  # Relaxed tolerance for H=K line
HK_SUM_TOLERANCE = 0.08  # Relaxed tolerance for H+K line
HK_SUM_VALUE = 0.5  # The value of H+K for the second line

# --- Marker and line settings ---
MARKER_SIZE = 60
MARKER_STYLE = 'o'
LINE_WIDTH = 1.5
LINE_STYLE = '-'
LINE_ALPHA = 0.6

# --- Errorbar settings ---
ERRORBAR_CAPSIZE = 3
ERRORBAR_CAPTHICK = 1.2
ERRORBAR_LINEWIDTH = 1.5
ERRORBAR_ALPHA = 0.8

# --- Colors ---
# Colors for different L values
COLORS_BY_L = {
    "0.29": "#1f77b4",   # blue
    "0.32": "#ff7f0e",   # orange
    "0.38": "#2ca02c",   # green
}
DEFAULT_COLOR = "#7f7f7f"  # gray for other L values

# --- Axis settings ---
AXIS_LABEL_FONTSIZE = 11
TITLE_FONTSIZE = 12
TICK_FONTSIZE = 9
LEGEND_FONTSIZE = 9

# --- Grid settings ---
GRID_ALPHA = 0.3
GRID_STYLE = '--'

# --- Figure size ---
FIGSIZE_SINGLE = (6, 5)
FIGSIZE_DOUBLE = (12, 5)
FIGSIZE_COMBINED = (8, 10)

# --- Output settings ---
DPI = 200


def load_data():
    """Load the fit results from JSON file."""
    with open(DATA_PATH, "r") as f:
        data = json.load(f)
    return data


def extract_magnon_data_with_uncertainty(data, L_values=None):
    """
    Extract H, K, magnon_x0, and uncertainty from successful fits.
    
    Parameters:
    -----------
    data : dict - the loaded fit data
    L_values : list or None - specific L values to include, or None for all
    
    Returns:
    --------
    list of dicts with H, K, magnon_x0, magnon_x0_uncertainty, L
    """
    results = []
    
    for L_key, scans in data.items():
        if L_key == "information":
            continue
        if L_values is not None and L_key not in L_values:
            continue
            
        for scan in scans:
            fit = scan.get("fit_result", {})
            if fit.get("fit_success", False) and fit.get("magnon_x0") is not None:
                magnon_unc = fit.get("magnon_x0_uncertainty", 0)
                
                # Apply uncertainty mask if enabled
                if ENABLE_UNCERTAINTY_MASK and magnon_unc >= UNCERTAINTY_THRESHOLD:
                    continue  # Skip this data point
                
                # Magnon energy = magnon_x0 - elastic_position
                elastic_pos = fit.get("elastic_position", 0)
                magnon_energy = fit["magnon_x0"] - elastic_pos
                    
                results.append({
                    "H": scan["H"],
                    "K": scan["K"],
                    "magnon_x0": magnon_energy,
                    "magnon_x0_uncertainty": magnon_unc,
                    "L": L_key
                })
    
    return results


def filter_HK_diagonal(data_list, tolerance=HK_TOLERANCE):
    """
    Filter data points along H = K diagonal.
    
    Parameters:
    -----------
    data_list : list of dicts with H, K, magnon_x0, etc.
    tolerance : float - how close to H=K line
    
    Returns:
    --------
    filtered list sorted by H
    """
    filtered = [d for d in data_list if abs(d["H"] + d["K"]) < tolerance]
    return sorted(filtered, key=lambda x: x["H"])


def filter_HK_sum(data_list, sum_value=HK_SUM_VALUE, tolerance=HK_SUM_TOLERANCE):
    """
    Filter data points along H + K = sum_value line.
    
    Parameters:
    -----------
    data_list : list of dicts with H, K, magnon_x0, etc.
    sum_value : float - target value of H + K
    tolerance : float - how close to H+K=sum_value line
    
    Returns:
    --------
    filtered list sorted by H
    """
    filtered = [d for d in data_list if abs(d["H"] - d["K"] - sum_value) < tolerance]
    return sorted(filtered, key=lambda x: x["H"])


def get_color_for_L(L_key):
    """Get color for a given L value."""
    return COLORS_BY_L.get(L_key, DEFAULT_COLOR)


def plot_main_L_values(data):
    """Plot 1D dispersion for main L values (0.29, 0.32, 0.38) separately."""
    main_L = ["0.29", "0.32", "0.38"]
    
    all_data = extract_magnon_data_with_uncertainty(data, L_values=main_L)
    
    # Create figure with 2 rows (H=K and H+K=0.5) x 3 columns (L values)
    fig, axes = plt.subplots(2, 3, figsize=(12, 8))
    
    for idx, L_key in enumerate(main_L):
        L_data = [d for d in all_data if d["L"] == L_key]
        color = get_color_for_L(L_key)
        
        # Top row: H = K diagonal
        ax_top = axes[0, idx]
        diagonal = filter_HK_diagonal(L_data)
        if diagonal:
            H = np.array([d["H"] for d in diagonal])
            magnon = np.array([d["magnon_x0"] for d in diagonal])
            uncertainty = np.array([d["magnon_x0_uncertainty"] for d in diagonal])
            
            ax_top.errorbar(H, magnon, yerr=uncertainty, fmt=MARKER_STYLE,
                           color=color, markersize=np.sqrt(MARKER_SIZE),
                           capsize=ERRORBAR_CAPSIZE, capthick=ERRORBAR_CAPTHICK,
                           elinewidth=ERRORBAR_LINEWIDTH, alpha=ERRORBAR_ALPHA)

        
        ax_top.set_title(f"L = {L_key}, H=K ({len(diagonal)} pts)", fontsize=TITLE_FONTSIZE - 1)
        ax_top.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE - 1)
        ax_top.set_ylabel(r"$\omega_0$ (eV)", fontsize=AXIS_LABEL_FONTSIZE - 1)
        ax_top.tick_params(labelsize=TICK_FONTSIZE - 1)
        ax_top.grid(True, alpha=GRID_ALPHA, ls=GRID_STYLE)
        
        # Bottom row: H + K = 0.5
        ax_bot = axes[1, idx]
        sum_line = filter_HK_sum(L_data)
        if sum_line:
            H = np.array([d["H"] for d in sum_line])
            magnon = np.array([d["magnon_x0"] for d in sum_line])
            uncertainty = np.array([d["magnon_x0_uncertainty"] for d in sum_line])
            
            ax_bot.errorbar(H, magnon, yerr=uncertainty, fmt=MARKER_STYLE,
                           color=color, markersize=np.sqrt(MARKER_SIZE),
                           capsize=ERRORBAR_CAPSIZE, capthick=ERRORBAR_CAPTHICK,
                           elinewidth=ERRORBAR_LINEWIDTH, alpha=ERRORBAR_ALPHA)

        
        ax_bot.set_title(f"L = {L_key}, H+K={HK_SUM_VALUE} ({len(sum_line)} pts)", fontsize=TITLE_FONTSIZE - 1)
        ax_bot.set_xlabel(f"H (K={HK_SUM_VALUE}-H)", fontsize=AXIS_LABEL_FONTSIZE - 1)
        ax_bot.set_ylabel(r"$\omega_0$ (eV)", fontsize=AXIS_LABEL_FONTSIZE - 1)
        ax_bot.tick_params(labelsize=TICK_FONTSIZE - 1)
        ax_bot.grid(True, alpha=GRID_ALPHA, ls=GRID_STYLE)
    
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "dispersion_1d_main_L.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'dispersion_1d_main_L.jpg'}")


def main():
    """Main function to generate 1D dispersion visualizations."""
    print("Loading fit results...")
    data = load_data()
    
    # Print summary for main L values
    main_L = ["0.29", "0.32", "0.38"]
    all_data = extract_magnon_data_with_uncertainty(data, L_values=main_L)
    diagonal = filter_HK_diagonal(all_data)
    sum_line = filter_HK_sum(all_data)
    
    print(f"\nData summary (L = 0.29, 0.32, 0.38):")
    print(f"  Total successful fits: {len(all_data)}")
    print(f"  Points along H=K (±{HK_TOLERANCE}): {len(diagonal)}")
    print(f"  Points along H+K={HK_SUM_VALUE} (±{HK_SUM_TOLERANCE}): {len(sum_line)}")
    
    print("\nGenerating 1D dispersion plots...")
    
    plot_main_L_values(data)
    
    print("\nDone!")


if __name__ == "__main__":
    main()

