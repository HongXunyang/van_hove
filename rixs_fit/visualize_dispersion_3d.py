"""Visualize magnon dispersion as 3D plot: (H,K) plane with magnon energy as vertical z-axis."""

import json
import numpy as np
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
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
# 3D VIEW SETTINGS (tune these to adjust viewpoint)
# =============================================================================
ELEVATION = 40      # degrees - vertical angle (0=side view, 90=top-down)
AZIMUTH = -82       # degrees - horizontal rotation around z-axis
ROLL = 0            # degrees - rotation around the viewing axis

# =============================================================================
# HIGH-SYMMETRY DIRECTION LINES
# =============================================================================
# --- (H,H) diagonal direction: H + K ≈ 0 ---
SHOW_HH_LINE = True
HH_TOLERANCE = 0.01          # |H + K| threshold for (H,H) direction
HH_LINE_COLOR = '#a3330a'
HH_LINE_WIDTH = 2.0
HH_LINE_ALPHA = 0.8
HH_LINE_STYLE = '-'

# --- (H-K = 0.5) direction ---
SHOW_HK05_LINE = True
HK05_TOLERANCE = 0.01        # |H - K - 0.5| threshold
HK05_LINE_COLOR = '#1376ab'
HK05_LINE_WIDTH = 2.0
HK05_LINE_ALPHA = 0.8
HK05_LINE_STYLE = '-'

# =============================================================================
# DESIGN / STYLE CONFIGURATION
# =============================================================================

# --- Colormap ---
COLORMAP = cmr.tropical  # alternatives: 'cividis', 'plasma', 'inferno'

# --- Stem/line settings ---
STEM_LINEWIDTH = 1.5
STEM_ALPHA = 0.8

# --- Marker settings (top of stems) ---
MARKER_SIZE = 40
MARKER_STYLE = 'o'
MARKER_ALPHA = 0.9

# --- Base marker settings (on HK plane) ---
SHOW_BASE_MARKERS = True
BASE_MARKER_SIZE = 15
BASE_MARKER_COLOR = 'gray'
BASE_MARKER_ALPHA = 0.3

# --- Colorbar settings ---
COLORBAR_LABEL = r"Magnon Energy $\omega_0$ (eV)"
COLORBAR_LABEL_FONTSIZE = 10
COLORBAR_TICK_FONTSIZE = 9

# --- Axis settings ---
AXIS_LABEL_FONTSIZE = 11
TITLE_FONTSIZE = 12
TICK_FONTSIZE = 9

# --- Axis limits ---
H_RANGE = (0, 0.5)
K_RANGE = (-0.5, 0.05)
ENERGY_RANGE = None  # None for auto, or tuple like (0.1, 0.4)

# --- Grid settings ---
SHOW_HK_PLANE_GRID = True
GRID_ALPHA = 0.2

# --- Figure size ---
FIGSIZE_SINGLE = (7, 5)
FIGSIZE_MULTI = (16, 5)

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
    
    return np.array(H_list), np.array(K_list), np.array(magnon_list), np.array(L_list)


def plot_3d_stems(H, K, magnon_energies, ax=None, title=None, show_colorbar=True,
                  vmin=None, vmax=None):
    """
    Create 3D stem plot with vertical lines from HK plane to magnon energy.
    
    Parameters:
    -----------
    H, K : arrays - momentum coordinates
    magnon_energies : array - magnon energies for z-axis
    ax : matplotlib 3D axis or None
    title : str or None
    show_colorbar : bool
    vmin, vmax : float or None - color scale limits
    """
    if ax is None:
        fig = plt.figure(figsize=FIGSIZE_SINGLE)
        ax = fig.add_subplot(111, projection='3d')
    else:
        fig = ax.figure
    
    # Determine color scale
    if vmin is None:
        vmin = magnon_energies.min()
    if vmax is None:
        vmax = magnon_energies.max()
    
    # Normalize colors
    norm = plt.Normalize(vmin=vmin, vmax=vmax)
    cmap = COLORMAP
    colors = cmap(norm(magnon_energies))
    
    # Determine z_base (bottom of stems)
    if ENERGY_RANGE is not None:
        z_base = ENERGY_RANGE[0]
    else:
        z_base = magnon_energies.min() * 0.9
    
    # Draw vertical stems
    for i in range(len(H)):
        ax.plot([H[i], H[i]], [K[i], K[i]], [z_base, magnon_energies[i]],
                color=colors[i], linewidth=STEM_LINEWIDTH, alpha=STEM_ALPHA)
    
    # Draw base markers on HK plane
    if SHOW_BASE_MARKERS:
        ax.scatter(H, K, np.full_like(H, z_base), 
                   s=BASE_MARKER_SIZE, c=BASE_MARKER_COLOR, 
                   alpha=BASE_MARKER_ALPHA, marker='.')
    
    # Draw markers at top of stems
    scatter = ax.scatter(H, K, magnon_energies, c=magnon_energies, cmap=cmap,
                         s=MARKER_SIZE, marker=MARKER_STYLE, alpha=MARKER_ALPHA,
                         vmin=vmin, vmax=vmax, edgecolors='none')
    
    # Draw line connecting (H,H) direction points (H + K ≈ 0)
    if SHOW_HH_LINE:
        # Find points along diagonal where |H + K| < tolerance
        hh_mask = np.abs(H + K) < HH_TOLERANCE
        if np.sum(hh_mask) > 1:
            H_hh = H[hh_mask]
            K_hh = K[hh_mask]
            E_hh = magnon_energies[hh_mask]
            # Sort by H for proper line connection
            sort_idx = np.argsort(H_hh)
            H_hh = H_hh[sort_idx]
            K_hh = K_hh[sort_idx]
            E_hh = E_hh[sort_idx]
            # Draw line connecting points at magnon energy level
            ax.plot(H_hh, K_hh, E_hh, color=HH_LINE_COLOR, 
                    linewidth=HH_LINE_WIDTH, alpha=HH_LINE_ALPHA,
                    linestyle=HH_LINE_STYLE, zorder=10)
    
    # Draw line connecting (H - K = 0.5) direction points
    if SHOW_HK05_LINE:
        # Find points where |H - K - 0.5| < tolerance
        hk05_mask = np.abs(H - K - 0.5) < HK05_TOLERANCE
        if np.sum(hk05_mask) > 1:
            H_hk05 = H[hk05_mask]
            K_hk05 = K[hk05_mask]
            E_hk05 = magnon_energies[hk05_mask]
            # Sort by H for proper line connection
            sort_idx = np.argsort(H_hk05)
            H_hk05 = H_hk05[sort_idx]
            K_hk05 = K_hk05[sort_idx]
            E_hk05 = E_hk05[sort_idx]
            # Draw line connecting points at magnon energy level
            ax.plot(H_hk05, K_hk05, E_hk05, color=HK05_LINE_COLOR, 
                    linewidth=HK05_LINE_WIDTH, alpha=HK05_LINE_ALPHA,
                    linestyle=HK05_LINE_STYLE, zorder=10)
    
    # Colorbar 
    if show_colorbar:
        cbar = fig.colorbar(scatter, ax=ax, pad=0.1, shrink=0.7)
        cbar.set_label(COLORBAR_LABEL, fontsize=COLORBAR_LABEL_FONTSIZE)
        cbar.ax.tick_params(labelsize=COLORBAR_TICK_FONTSIZE)
    
    # Set axis limits
    ax.set_xlim(H_RANGE)
    ax.set_ylim(K_RANGE)
    if ENERGY_RANGE is not None:
        ax.set_zlim(ENERGY_RANGE)
    
    # Labels
    ax.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE, labelpad=10)
    ax.set_ylabel("K (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE, labelpad=10)
    ax.set_zlabel("Magnon Energy (eV)", fontsize=AXIS_LABEL_FONTSIZE, labelpad=10)
    ax.tick_params(labelsize=TICK_FONTSIZE)
    
    # Set viewing angle
    ax.view_init(elev=ELEVATION, azim=AZIMUTH, roll=ROLL)
    
    # Grid on HK plane
    if SHOW_HK_PLANE_GRID:
        ax.xaxis.pane.fill = False
        ax.yaxis.pane.fill = False
        ax.zaxis.pane.fill = False
        ax.xaxis.pane.set_edgecolor('gray')
        ax.yaxis.pane.set_edgecolor('gray')
        ax.zaxis.pane.set_edgecolor('gray')
        ax.grid(True, alpha=GRID_ALPHA)
    
    if title:
        ax.set_title(title, fontsize=TITLE_FONTSIZE, pad=15)
    
    return scatter


def plot_single_L(data, L_key):
    """Plot 3D stems for a single L value."""
    H, K, magnon_energies, _ = extract_magnon_data(data, L_values=[L_key])
    
    if len(H) == 0:
        print(f"  No data for L={L_key}")
        return
    
    fig = plt.figure(figsize=FIGSIZE_SINGLE)
    ax = fig.add_subplot(111, projection='3d')
    
    plot_3d_stems(H, K, magnon_energies, ax=ax, 
                  title=f"Magnon Dispersion (L = {L_key}, {len(H)} points)")
    
    fig.tight_layout()
    output_path = OUTPUT_DIR / f"dispersion_3d_L{L_key.replace('.', '')}.jpg"
    fig.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {output_path}")


def plot_main_L_values(data):
    """Plot 3D stems for main L values (0.29, 0.32, 0.38) side by side."""
    main_L = ["0.29", "0.32", "0.38"]
    
    fig = plt.figure(figsize=FIGSIZE_MULTI)
    
    # Get global color scale from main L values
    H_all, K_all, magnon_all, _ = extract_magnon_data(data, L_values=main_L)
    if len(magnon_all) > 0:
        vmin, vmax = magnon_all.min(), magnon_all.max()
    else:
        vmin, vmax = 0, 1
    
    for idx, L_key in enumerate(main_L):
        ax = fig.add_subplot(1, 3, idx + 1, projection='3d')
        H, K, magnon_energies, _ = extract_magnon_data(data, L_values=[L_key])
        
        if len(H) == 0:
            ax.text2D(0.5, 0.5, f"No data for L={L_key}", ha='center', va='center',
                      transform=ax.transAxes)
            continue
        
        # Show colorbar only for the last subplot
        show_cbar = (idx == 2)
        plot_3d_stems(H, K, magnon_energies, ax=ax,
                      title=f"L = {L_key} ({len(H)} pts)",
                      show_colorbar=show_cbar, vmin=vmin, vmax=vmax)
    
    fig.tight_layout()
    output_path = OUTPUT_DIR / "dispersion_3d_main_L.jpg"
    fig.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {output_path}")


def plot_combined(data):
    """Plot all data combined in a single 3D plot."""
    H, K, magnon_energies, L_values = extract_magnon_data(data)
    
    if len(H) == 0:
        print("  No data available")
        return
    
    fig = plt.figure(figsize=FIGSIZE_SINGLE)
    ax = fig.add_subplot(111, projection='3d')
    
    plot_3d_stems(H, K, magnon_energies, ax=ax,
                  title=f"Magnon Dispersion (All L values, {len(H)} points)")
    
    fig.tight_layout()
    output_path = OUTPUT_DIR / "dispersion_3d_combined.jpg"
    fig.savefig(output_path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {output_path}")


def main():
    """Main function to generate 3D visualizations."""
    print("Loading fit results...")
    data = load_data()
    
    # Print summary
    print("\nData summary:")
    for key in sorted([k for k in data.keys() if k != "information"], key=float):
        n_success = sum(1 for s in data[key] if s.get("fit_result", {}).get("fit_success", False))
        print(f"  L={key}: {len(data[key])} scans ({n_success} successful fits)")
    
    print("\nGenerating 3D plots...")
    
    # Plot main L values side by side
    plot_main_L_values(data)
    
    # Plot combined
    plot_combined(data)
    
    # Plot individual L values
    main_L = ["0.29", "0.32", "0.38"]
    for L_key in main_L:
        plot_single_L(data, L_key)
    
    print("\nDone!")


if __name__ == "__main__":
    main()

