"""Visualize magnon dispersion as scatter plot: (H,K) colored by magnon energy."""

import json
import numpy as np
import matplotlib.pyplot as plt
from pathlib import Path
import cmasher as cmr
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

# --- Colormap ---
# Use perceptually uniform colormaps for accurate representation
COLORMAP = cmr.tropical  # alternatives: 'cividis', 'plasma', 'inferno'

# --- Marker settings ---
MARKER_SIZE = 60
MARKER_EDGE_COLOR = 'none'
MARKER_EDGE_WIDTH = 0.5
MARKER_ALPHA = 0.9

# --- Colorbar settings ---
COLORBAR_LABEL = r"Magnon Energy $\omega_0$ (eV)"
COLORBAR_LABEL_FONTSIZE = 10
COLORBAR_TICK_FONTSIZE = 9

# --- Special point annotation ---
ANNOTATE_SADDLE_POINT = False
SADDLE_POINT = (0.25, -0.25)
SADDLE_ANNOTATION_OFFSET = (10, 10)
SADDLE_FONTSIZE = 9
SADDLE_COLOR = 'red'

# --- Axis settings ---
AXIS_LABEL_FONTSIZE = 11
TITLE_FONTSIZE = 12
TICK_FONTSIZE = 9

# --- Grid and symmetry lines ---
GRID_ALPHA = 0.3
SYMMETRY_LINE_COLOR = 'gray'
SYMMETRY_LINE_WIDTH = 0.8
SYMMETRY_LINE_ALPHA = 0.5

# --- Axis limits ---
H_RANGE = (0, 0.5)
K_RANGE = (-0.5, 0.05)

# --- Figure size ---
FIGSIZE_SINGLE = (7, 6)
FIGSIZE_MULTI = (14, 5)

# --- Output settings ---
DPI = 200


def load_data():
    """Load the fit results from JSON file."""
    with open(DATA_PATH, "r") as f:
        data = json.load(f)
    return data


def extract_magnon_data(data, L_values=None):
    """
    Extract H, K, magnon_x0 from successful fits.
    
    Parameters:
    -----------
    data : dict - the loaded fit data
    L_values : list or None - specific L values to include, or None for all
    
    Returns:
    --------
    H, K, magnon_energies, L_labels : arrays
    """
    H_list = []
    K_list = []
    magnon_list = []
    L_list = []
    
    for L_key, scans in data.items():
        if L_key == "information":
            continue
        if L_values is not None and L_key not in L_values:
            continue
            
        for scan in scans:
            fit = scan.get("fit_result", {})
            if fit.get("fit_success", False) and fit.get("magnon_x0") is not None:
                # Apply uncertainty mask if enabled
                magnon_unc = fit.get("magnon_x0_uncertainty", 0)
                if ENABLE_UNCERTAINTY_MASK and magnon_unc >= UNCERTAINTY_THRESHOLD:
                    continue  # Skip this data point
                
                # Magnon energy = magnon_x0 - elastic_position
                elastic_pos = fit.get("elastic_position", 0)
                magnon_energy = fit["magnon_x0"] - elastic_pos
                    
                H_list.append(scan["H"])
                K_list.append(scan["K"])
                magnon_list.append(magnon_energy)
                L_list.append(float(L_key))
            
            print("HKL = ", scan["H"], scan["K"], L_key, "magnon_energy = ", magnon_energy)
    
    return np.array(H_list), np.array(K_list), np.array(magnon_list), np.array(L_list)


def plot_scatter_single(H, K, magnon_energies, ax=None, title=None, show_colorbar=True):
    """
    Create scatter plot of (H,K) colored by magnon energy.
    
    Parameters:
    -----------
    H, K : arrays - momentum coordinates
    magnon_energies : array - magnon energies for coloring
    ax : matplotlib axis or None
    title : str or None
    show_colorbar : bool
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=FIGSIZE_SINGLE)
    else:
        fig = ax.figure
    
    # Create scatter plot
    scatter = ax.scatter(H, K, c=magnon_energies, cmap=COLORMAP, 
                         s=MARKER_SIZE, edgecolors=MARKER_EDGE_COLOR,
                         linewidths=MARKER_EDGE_WIDTH, alpha=MARKER_ALPHA,
                         zorder=5)
    
    # Colorbar
    if show_colorbar:
        cbar = plt.colorbar(scatter, ax=ax, pad=0.02)
        cbar.set_label(COLORBAR_LABEL, fontsize=COLORBAR_LABEL_FONTSIZE)
        cbar.ax.tick_params(labelsize=COLORBAR_TICK_FONTSIZE)
    
    # Annotate saddle point region
    if ANNOTATE_SADDLE_POINT:
        ax.annotate(f"({SADDLE_POINT[0]}, {SADDLE_POINT[1]})", 
                   xy=SADDLE_POINT, xytext=SADDLE_ANNOTATION_OFFSET,
                   textcoords='offset points', fontsize=SADDLE_FONTSIZE,
                   color=SADDLE_COLOR, fontweight='bold',
                   arrowprops=dict(arrowstyle='->', color=SADDLE_COLOR, lw=1))
    
    # Grid and symmetry lines
    ax.grid(True, alpha=GRID_ALPHA, linestyle='--')
    ax.axhline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
               alpha=SYMMETRY_LINE_ALPHA)
    ax.axvline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
               alpha=SYMMETRY_LINE_ALPHA)
    
    # Draw diagonal lines (H=K and H=-K)
    lim = max(abs(H_RANGE[0]), abs(H_RANGE[1]), abs(K_RANGE[0]), abs(K_RANGE[1]))
    ax.plot([-lim, lim], [-lim, lim], color=SYMMETRY_LINE_COLOR, 
            lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls='--')
    ax.plot([-lim, lim], [lim, -lim], color=SYMMETRY_LINE_COLOR, 
            lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls='--')
    
    # Axis settings
    ax.set_xlim(H_RANGE)
    ax.set_ylim(K_RANGE)
    ax.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.set_ylabel("K (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.tick_params(labelsize=TICK_FONTSIZE)
    ax.set_aspect('equal')
    
    if title:
        ax.set_title(title, fontsize=TITLE_FONTSIZE)
    
    return scatter






def plot_main_L_values(data):
    """Plot scatter for main L values (0.29, 0.32, 0.38) side by side."""
    main_L = ["0.29", "0.32", "0.38"]
    
    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE_MULTI)
    
    # Get global color scale from main L values
    H_all, K_all, magnon_all, _ = extract_magnon_data(data, L_values=main_L)
    if len(magnon_all) > 0:
        vmin, vmax = magnon_all.min(), magnon_all.max()
    else:
        vmin, vmax = 0, 1
    
    for idx, L_key in enumerate(main_L):
        ax = axes[idx]
        H, K, magnon_energies, _ = extract_magnon_data(data, L_values=[L_key])
        
        if len(H) == 0:
            ax.text(0.5, 0.5, f"No data for L={L_key}", ha='center', va='center',
                   transform=ax.transAxes)
            continue
        
        # Create scatter
        scatter = ax.scatter(H, K, c=magnon_energies, cmap=COLORMAP, 
                             s=MARKER_SIZE, edgecolors=MARKER_EDGE_COLOR,
                             linewidths=MARKER_EDGE_WIDTH, alpha=MARKER_ALPHA,
                             vmin=vmin, vmax=vmax, zorder=5)
        
        # Grid and symmetry lines
        ax.grid(True, alpha=GRID_ALPHA, linestyle='--')
        ax.axhline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
                   alpha=SYMMETRY_LINE_ALPHA)
        ax.axvline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
                   alpha=SYMMETRY_LINE_ALPHA)
        
        # Draw diagonal lines
        lim = max(abs(H_RANGE[0]), abs(H_RANGE[1]), abs(K_RANGE[0]), abs(K_RANGE[1]))
        ax.plot([-lim, lim], [-lim, lim], color=SYMMETRY_LINE_COLOR, 
                lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls='--')
        ax.plot([-lim, lim], [lim, -lim], color=SYMMETRY_LINE_COLOR, 
                lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls='--')
        
        # Annotate saddle point
        if ANNOTATE_SADDLE_POINT:
            ax.annotate(f"({SADDLE_POINT[0]}, {SADDLE_POINT[1]})", 
                       xy=SADDLE_POINT, xytext=SADDLE_ANNOTATION_OFFSET,
                       textcoords='offset points', fontsize=SADDLE_FONTSIZE,
                       color=SADDLE_COLOR, fontweight='bold',
                       arrowprops=dict(arrowstyle='->', color=SADDLE_COLOR, lw=1))
        
        # Axis settings
        ax.set_xlim(H_RANGE)
        ax.set_ylim(K_RANGE)
        ax.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
        ax.set_ylabel("K (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
        ax.tick_params(labelsize=TICK_FONTSIZE)
        ax.set_aspect('equal')
        ax.set_title(f"L = {L_key} ({len(H)} points)", fontsize=TITLE_FONTSIZE)
    
    # Add shared colorbar
    fig.subplots_adjust(right=0.88)
    cbar_ax = fig.add_axes([0.90, 0.15, 0.015, 0.7])
    sm = plt.cm.ScalarMappable(cmap=COLORMAP, norm=plt.Normalize(vmin=vmin, vmax=vmax))
    cbar = fig.colorbar(sm, cax=cbar_ax)
    cbar.set_label(COLORBAR_LABEL, fontsize=COLORBAR_LABEL_FONTSIZE)
    cbar.ax.tick_params(labelsize=COLORBAR_TICK_FONTSIZE)
    
    fig.savefig(OUTPUT_DIR / "dispersion_scatter_main_L.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'dispersion_scatter_main_L.jpg'}")


def main():
    """Main function to generate scatter visualizations."""
    print("Loading fit results...")
    data = load_data()
    
    # Print summary
    print("\nData summary:")
    for key in sorted([k for k in data.keys() if k != "information"], key=float):
        n_success = sum(1 for s in data[key] if s.get("fit_result", {}).get("fit_success", False))
        print(f"  L={key}: {len(data[key])} scans ({n_success} successful fits)")
    
    print("\nGenerating scatter plots...")
    
    plot_main_L_values(data)
    
    print("\nDone!")


if __name__ == "__main__":
    main()

