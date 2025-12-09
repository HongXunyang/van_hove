"""Visualize magnon dispersion as 2D contour using Delaunay triangulation."""

import json
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.tri as tri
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
COLORMAP = cmr.tropical  # alternatives: 'cividis', 'plasma', 'inferno', 'RdYlBu_r'

# --- Contour settings ---
N_CONTOUR_LEVELS = 20
CONTOUR_LINE_ALPHA = 0.6
CONTOUR_LINE_WIDTH = 0.5
CONTOUR_LINE_COLOR = 'white'

# --- Scatter overlay (data points) ---
SHOW_DATA_POINTS = True
SCATTER_SIZE = 25
SCATTER_COLOR = 'white'
SCATTER_EDGE_COLOR = 'black'
SCATTER_EDGE_WIDTH = 0.5
SCATTER_ALPHA = 0.8

# --- Colorbar settings ---
COLORBAR_LABEL = r"Magnon Energy $\omega_0$ (eV)"
COLORBAR_LABEL_FONTSIZE = 10
COLORBAR_TICK_FONTSIZE = 9

# --- Axis settings ---
AXIS_LABEL_FONTSIZE = 11
TITLE_FONTSIZE = 12
TICK_FONTSIZE = 9

# --- Grid and symmetry lines ---
SHOW_SYMMETRY_LINES = True
SYMMETRY_LINE_COLOR = 'gray'
SYMMETRY_LINE_WIDTH = 1.0
SYMMETRY_LINE_ALPHA = 0.7
SYMMETRY_LINE_STYLE = '--'

# --- Special point annotation ---
ANNOTATE_SADDLE_POINT = False
SADDLE_POINT = (0.25, -0.25)
SADDLE_ANNOTATION_OFFSET = (15, 15)
SADDLE_FONTSIZE = 10
SADDLE_COLOR = 'red'
SADDLE_MARKER_SIZE = 100
SADDLE_MARKER = 'x'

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
    H, K, magnon_energies : arrays
    """
    H_list = []
    K_list = []
    magnon_list = []
    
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
    
    return np.array(H_list), np.array(K_list), np.array(magnon_list)


def plot_tricontour(H, K, magnon_energies, ax=None, title=None, show_colorbar=True,
                    vmin=None, vmax=None):
    """
    Create triangulated contour plot of magnon energy.
    
    Parameters:
    -----------
    H, K : arrays - momentum coordinates
    magnon_energies : array - magnon energies for coloring
    ax : matplotlib axis or None
    title : str or None
    show_colorbar : bool
    vmin, vmax : float or None - color scale limits
    
    Returns:
    --------
    tricontourf object
    """
    if ax is None:
        fig, ax = plt.subplots(figsize=FIGSIZE_SINGLE)
    else:
        fig = ax.figure
    
    # Set color scale
    if vmin is None:
        vmin = magnon_energies.min()
    if vmax is None:
        vmax = magnon_energies.max()
    
    # Create Delaunay triangulation
    triang = tri.Triangulation(H, K)
    
    # Create filled contour
    levels = np.linspace(vmin, vmax, N_CONTOUR_LEVELS)
    tcf = ax.tricontourf(triang, magnon_energies, levels=levels, cmap=COLORMAP,
                         extend='both')
    
    # Add contour lines
    ax.tricontour(triang, magnon_energies, levels=levels, colors=CONTOUR_LINE_COLOR,
                  alpha=CONTOUR_LINE_ALPHA, linewidths=CONTOUR_LINE_WIDTH)
    
    # Overlay data points
    if SHOW_DATA_POINTS:
        ax.scatter(H, K, s=SCATTER_SIZE, c=SCATTER_COLOR, 
                   edgecolors=SCATTER_EDGE_COLOR, linewidths=SCATTER_EDGE_WIDTH,
                   alpha=SCATTER_ALPHA, zorder=5)
    
    # Colorbar
    if show_colorbar:
        cbar = plt.colorbar(tcf, ax=ax, pad=0.02)
        cbar.set_label(COLORBAR_LABEL, fontsize=COLORBAR_LABEL_FONTSIZE)
        cbar.ax.tick_params(labelsize=COLORBAR_TICK_FONTSIZE)
    
    # Symmetry lines
    if SHOW_SYMMETRY_LINES:
        lim = max(abs(H_RANGE[0]), abs(H_RANGE[1]), abs(K_RANGE[0]), abs(K_RANGE[1]))
        ax.axhline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
                   alpha=SYMMETRY_LINE_ALPHA, ls=SYMMETRY_LINE_STYLE)
        ax.axvline(0, color=SYMMETRY_LINE_COLOR, lw=SYMMETRY_LINE_WIDTH, 
                   alpha=SYMMETRY_LINE_ALPHA, ls=SYMMETRY_LINE_STYLE)
        ax.plot([-lim, lim], [-lim, lim], color=SYMMETRY_LINE_COLOR, 
                lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls=SYMMETRY_LINE_STYLE)
        ax.plot([-lim, lim], [lim, -lim], color=SYMMETRY_LINE_COLOR, 
                lw=SYMMETRY_LINE_WIDTH, alpha=SYMMETRY_LINE_ALPHA, ls=SYMMETRY_LINE_STYLE)
    
    # Annotate saddle point
    if ANNOTATE_SADDLE_POINT:
        ax.scatter([SADDLE_POINT[0]], [SADDLE_POINT[1]], s=SADDLE_MARKER_SIZE,
                   marker=SADDLE_MARKER, c=SADDLE_COLOR, linewidths=2, zorder=10)
        ax.annotate(f"({SADDLE_POINT[0]}, {SADDLE_POINT[1]})", 
                   xy=SADDLE_POINT, xytext=SADDLE_ANNOTATION_OFFSET,
                   textcoords='offset points', fontsize=SADDLE_FONTSIZE,
                   color=SADDLE_COLOR, fontweight='bold')
    
    # Axis settings
    ax.set_xlim(H_RANGE)
    ax.set_ylim(K_RANGE)
    ax.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.set_ylabel("K (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.tick_params(labelsize=TICK_FONTSIZE)
    ax.set_aspect('equal')
    
    if title:
        ax.set_title(title, fontsize=TITLE_FONTSIZE)
    
    return tcf




def plot_main_L_values(data):
    """Plot tricontour for main L values (0.29, 0.32, 0.38) side by side."""
    main_L = ["0.29", "0.32", "0.38"]
    
    fig, axes = plt.subplots(1, 3, figsize=FIGSIZE_MULTI)
    
    # Get global color scale from all main L values
    H_all, K_all, magnon_all = extract_magnon_data(data, L_values=main_L)
    if len(magnon_all) > 0:
        vmin, vmax = magnon_all.min(), magnon_all.max()
    else:
        vmin, vmax = 0, 1
    
    tcf_last = None
    for idx, L_key in enumerate(main_L):
        ax = axes[idx]
        H, K, magnon_energies = extract_magnon_data(data, L_values=[L_key])
        
        if len(H) < 3:
            ax.text(0.5, 0.5, f"Not enough data\nfor L={L_key}", 
                   ha='center', va='center', transform=ax.transAxes)
            ax.set_aspect('equal')
            continue
        
        tcf_last = plot_tricontour(H, K, magnon_energies, ax=ax, 
                                    title=f"L = {L_key} ({len(H)} points)",
                                    show_colorbar=False, vmin=vmin, vmax=vmax)
    
    # Add shared colorbar
    if tcf_last is not None:
        fig.subplots_adjust(right=0.88)
        cbar_ax = fig.add_axes([0.90, 0.15, 0.015, 0.7])
        cbar = fig.colorbar(tcf_last, cax=cbar_ax)
        cbar.set_label(COLORBAR_LABEL, fontsize=COLORBAR_LABEL_FONTSIZE)
        cbar.ax.tick_params(labelsize=COLORBAR_TICK_FONTSIZE)
    
    fig.savefig(OUTPUT_DIR / "dispersion_tricontour_main_L.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'dispersion_tricontour_main_L.jpg'}")




def main():
    """Main function to generate tricontour visualizations."""
    print("Loading fit results...")
    data = load_data()
    
    # Print summary
    print("\nData summary:")
    for key in sorted([k for k in data.keys() if k != "information"], key=float):
        H, K, magnon = extract_magnon_data(data, L_values=[key])
        print(f"  L={key}: {len(H)} points with successful fits")
    
    print("\nGenerating tricontour plots...")
    
    plot_main_L_values(data)
    
    print("\nDone!")


if __name__ == "__main__":
    main()

