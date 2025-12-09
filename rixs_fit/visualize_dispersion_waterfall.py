"""Visualize RIXS spectra waterfall with magnon energy errorbars."""

import json
import numpy as np
import matplotlib.pyplot as plt
import cmasher as cmr
from pathlib import Path

# Import fitting functions
from rixs_fit.model.my_functions import DHO_broad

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
UNCERTAINTY_THRESHOLD = 0.08  # eV

# =============================================================================
# DESIGN / STYLE CONFIGURATION
# =============================================================================

# Colormap - used for coloring spectra and BZ points
COLORMAP = cmr.neon

# --- Color value function ---
def get_color_value(H, K):
    """Compute color value based on (H, K) coordinates."""
    return np.sqrt(H**2 + K**2)

# --- Waterfall plot settings ---
WATERFALL_LINE_WIDTH = 1.4
WATERFALL_OFFSET_SCALE = 0.6
WATERFALL_OFFSET_SCALE_COMPACT = 0.4

# --- Errorbar settings ---
ERRORBAR_MARKER_SIZE = 2.5
ERRORBAR_CAPSIZE = 2
ERRORBAR_LINEWIDTH = 1.5
ERRORBAR_CAPTHICK = 1.2

# --- Label settings ---
HK_LABEL_FONTSIZE = 9
HK_LABEL_OFFSET_FRAC = 0.02

# --- Axis labels and titles ---
AXIS_LABEL_FONTSIZE = 9
TITLE_FONTSIZE = 10
TICK_FONTSIZE = 8

# --- Brillouin zone plot settings ---
BZ_MARKER_SIZE = 40
BZ_MARKER_EDGE_WIDTH = 0.5
BZ_GRID_ALPHA = 0.3
BZ_SYMMETRY_LINE_ALPHA = 0.5
BZ_SYMMETRY_LINE_WIDTH = 0.5
BZ_PADDING_MIN = 0.05
BZ_PADDING_FRAC = 0.15

# --- Figure sizes ---
FIGSIZE_3PANEL = (12, 8)
FIGSIZE_3PANEL_TALL = (12, 10)
FIGSIZE_GRID_SCALE = (2, 2)

# --- Panel width ratios ---
WIDTH_RATIOS_3PANEL = [1.1, 1.1, 1]
PANEL_WSPACE = 0.05

# --- Energy ranges (eV) ---
ENERGY_FULL_MIN = -0.15
ENERGY_FULL_MAX = 5.0
ENERGY_ZOOM_MIN = -0.15
ENERGY_ZOOM_MAX = 0.5
ENERGY_ZOOM_MAX_L032 = 0.45

# --- Output settings ---
DPI = 200


def load_data():
    """Load the fit results from JSON file."""
    with open(DATA_PATH, "r") as f:
        data = json.load(f)
    return data


def crop_data(energy, intensity, e_min, e_max):
    """Crop energy and intensity arrays to specified energy range."""
    energy = np.array(energy)
    intensity = np.array(intensity)
    mask = (energy >= e_min) & (energy <= e_max)
    return energy[mask], intensity[mask]


def normalize_intensity(intensity, mirror):
    """Normalize intensity by mirror current."""
    return np.array(intensity) / mirror


def get_magnon_peak_position(x0, gamma, e_min=-0.15, e_max=0.5):
    """
    Find the actual peak position of DHO_broad curve.
    
    Parameters:
    -----------
    x0 : float - undamped frequency
    gamma : float - damping
    e_min, e_max : energy range for calculation
    
    Returns:
    --------
    peak_energy : float - energy at maximum of DHO_broad
    """
    e_plot = np.linspace(e_min, e_max, 500)
    curve = DHO_broad(e_plot, x0, 1.0, gamma)
    peak_idx = np.argmax(curve)
    return e_plot[peak_idx]


def plot_waterfall(ax, scans, e_min, e_max, cmap, norm, show_labels=True, offset_scale=1.0, 
                   align_elastic=False, show_magnon_errorbar=False):
    """
    Plot waterfall spectra on given axis with magnon energy errorbars.
    
    Parameters:
    -----------
    ax : matplotlib axis
    scans : list of scan dictionaries (with fit_result)
    e_min, e_max : energy range
    cmap : colormap
    norm : normalization for colormap
    show_labels : whether to show (H,K) labels
    offset_scale : scale factor for vertical offset between spectra
    align_elastic : if True, shift each spectrum so that max intensity is at E=0
    show_magnon_errorbar : if True, show horizontal errorbar at magnon peak position
    """
    n_scans = len(scans)
    
    # Calculate max intensity for offset scaling
    max_ints = []
    for scan in scans:
        energy, intensity = crop_data(scan["energy"], scan["intensity"], e_min, e_max)
        intensity = normalize_intensity(intensity, scan["mirror"])
        if len(intensity) > 0:
            max_ints.append(np.max(intensity))
    
    if not max_ints:
        return
    
    offset_step = np.mean(max_ints) * offset_scale * WATERFALL_OFFSET_SCALE
    
    for i, scan in enumerate(scans):
        H, K = scan["H"], scan["K"]
        energy, intensity = crop_data(scan["energy"], scan["intensity"], e_min, e_max)
        intensity = normalize_intensity(intensity, scan["mirror"])
        
        if len(energy) == 0:
            continue
        
        # Align elastic line: shift energy so max intensity is at E=0
        energy_shift = 0
        if align_elastic:
            max_idx = np.argmax(intensity)
            energy_shift = energy[max_idx]
            energy = energy - energy_shift
        
        offset = i * offset_step
        color_val = get_color_value(H, K)
        color = cmap(norm(color_val))
        
        # Plot the spectrum
        ax.plot(energy, intensity + offset, color=color, lw=WATERFALL_LINE_WIDTH)
        
        # Show magnon errorbar if requested and fit was successful
        if show_magnon_errorbar and scan.get("fit_result", {}).get("fit_success", False):
            fit = scan["fit_result"]
            mirror = scan["mirror"]
            magnon_x0_unc = fit.get("magnon_x0_uncertainty", 0)
            
            # Apply uncertainty mask if enabled
            if ENABLE_UNCERTAINTY_MASK and magnon_x0_unc >= UNCERTAINTY_THRESHOLD:
                continue  # Skip this data point
            
            try:
                magnon_x0 = fit["magnon_x0"]
                magnon_gamma = fit["magnon_gamma"]
                magnon_intensity = fit["magnon_intensity"]
                elastic_position = fit.get("elastic_position", 0)
                
                # Get the actual peak position of DHO_broad
                magnon_peak_energy = get_magnon_peak_position(magnon_x0, magnon_gamma, e_min, e_max)
                
                # Magnon energy relative to elastic position
                magnon_energy_corrected = magnon_peak_energy - elastic_position
                
                # Apply energy shift if aligning elastic
                magnon_peak_shifted = magnon_energy_corrected - energy_shift
                
                # Calculate the y position (peak of magnon curve)
                e_plot = np.linspace(e_min, e_max, 200)
                magnon_curve = DHO_broad(e_plot, magnon_x0, magnon_intensity, magnon_gamma)
                magnon_curve = magnon_curve / mirror
                peak_y = np.max(magnon_curve) + offset
                
                # Plot horizontal errorbar
                ax.errorbar(magnon_peak_shifted, peak_y, 
                           xerr=magnon_x0_unc, 
                           fmt='o', color=color, 
                           markersize=ERRORBAR_MARKER_SIZE,
                           capsize=ERRORBAR_CAPSIZE,
                           capthick=ERRORBAR_CAPTHICK,
                           elinewidth=ERRORBAR_LINEWIDTH,
                           zorder=10)
                
            except Exception as e:
                # Skip errorbar if there's an error
                pass
        
        if show_labels:
            # Add (H, K) label on the right
            x_pos = e_max - HK_LABEL_OFFSET_FRAC * (e_max - e_min)
            y_pos = intensity[-1] + offset if len(intensity) > 0 else offset
            ax.text(x_pos, y_pos, f"({H:.4f},{K:.4f})", fontsize=HK_LABEL_FONTSIZE, 
                   va='center', ha='right', color=color)
    
    ax.set_xlim(e_min, e_max)
    ax.set_xlabel("Energy (eV)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.set_ylabel("Intensity (a.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.tick_params(labelsize=TICK_FONTSIZE)


def plot_brillouin_zone(ax, scans, cmap, norm):
    """Plot H,K points in Brillouin zone."""
    H_vals = [scan["H"] for scan in scans]
    K_vals = [scan["K"] for scan in scans]
    
    # Color values
    color_vals = [get_color_value(H, K) for H, K in zip(H_vals, K_vals)]
    colors = [cmap(norm(cv)) for cv in color_vals]
    
    ax.scatter(H_vals, K_vals, c=colors, s=BZ_MARKER_SIZE, 
               linewidths=BZ_MARKER_EDGE_WIDTH, zorder=5)
    
    # Determine axis limits based on data with padding
    H_min, H_max = min(H_vals), max(H_vals)
    K_min, K_max = min(K_vals), max(K_vals)
    
    # Add padding
    H_pad = max(BZ_PADDING_MIN, (H_max - H_min) * BZ_PADDING_FRAC)
    K_pad = max(BZ_PADDING_MIN, (K_max - K_min) * BZ_PADDING_FRAC)
    
    # Make symmetric around data center for square aspect
    H_center = (H_max + H_min) / 2
    K_center = (K_max + K_min) / 2
    half_range = max(H_max - H_min, K_max - K_min) / 2 + max(H_pad, K_pad)
    
    ax.set_xlim(H_center - half_range, H_center + half_range)
    ax.set_ylim(K_center - half_range, K_center + half_range)
    ax.set_aspect('equal')
    ax.set_xlabel("H (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.set_ylabel("K (r.l.u.)", fontsize=AXIS_LABEL_FONTSIZE)
    ax.tick_params(labelsize=TICK_FONTSIZE)
    ax.xaxis.tick_top()
    ax.xaxis.set_label_position('top')
    ax.yaxis.set_label_position('right')
    ax.yaxis.tick_right()
    # Add grid
    ax.grid(True, alpha=BZ_GRID_ALPHA, linestyle='--')
    
    # Mark high symmetry lines
    ax.axhline(0, color='gray', lw=BZ_SYMMETRY_LINE_WIDTH, alpha=BZ_SYMMETRY_LINE_ALPHA)
    ax.axvline(0, color='gray', lw=BZ_SYMMETRY_LINE_WIDTH, alpha=BZ_SYMMETRY_LINE_ALPHA)
    
    # Draw diagonal (H=K and H=-K lines)
    lim = max(abs(H_center - half_range), abs(H_center + half_range),
              abs(K_center - half_range), abs(K_center + half_range))
    ax.plot([-lim, lim], [-lim, lim], 'gray', lw=BZ_SYMMETRY_LINE_WIDTH, 
            alpha=BZ_SYMMETRY_LINE_ALPHA, ls='--')
    ax.plot([-lim, lim], [lim, -lim], 'gray', lw=BZ_SYMMETRY_LINE_WIDTH, 
            alpha=BZ_SYMMETRY_LINE_ALPHA, ls='--')


def plot_L029(data):
    """Plot figure for L=0.29 data."""
    scans = data.get("0.29", [])
    # rearrange scans, revert the first 10 scans' order
    scans[0:11] = scans[0:11][::-1]
    if not scans:
        print("No data for L=0.29")
        return
    
    print(f"Plotting L=0.29 with {len(scans)} scans")
    
    # Setup colormap and normalization
    cmap = COLORMAP
    H_vals = [scan["H"] for scan in scans]
    K_vals = [scan["K"] for scan in scans]
    
    color_vals = [get_color_value(H, K) for H, K in zip(H_vals, K_vals)]
    norm = plt.Normalize(vmin=min(color_vals), vmax=max(color_vals))
    
    # Create figure with custom layout
    fig = plt.figure(figsize=FIGSIZE_3PANEL)
    
    # GridSpec: left tall, middle tall, right square
    gs = fig.add_gridspec(1, 3, width_ratios=WIDTH_RATIOS_3PANEL, wspace=PANEL_WSPACE)
    
    ax_left = fig.add_subplot(gs[0])
    ax_mid = fig.add_subplot(gs[1])
    ax_right = fig.add_subplot(gs[2])
    
    # Left axis: full range waterfall (no magnon errorbar)
    plot_waterfall(ax_left, scans, ENERGY_FULL_MIN, ENERGY_FULL_MAX, cmap, norm, 
                   show_labels=True, show_magnon_errorbar=False)
    ax_left.set_title("L = 0.29 (full range)", fontsize=TITLE_FONTSIZE)
    
    # Middle axis: zoomed waterfall with magnon errorbar
    plot_waterfall(ax_mid, scans, ENERGY_ZOOM_MIN, ENERGY_ZOOM_MAX, cmap, norm, 
                   show_labels=True, show_magnon_errorbar=True)
    ax_mid.set_title("L = 0.29 (elastic region)", fontsize=TITLE_FONTSIZE)
    ax_mid.set_ylabel("")
    ax_mid.tick_params(labelleft=False)
    
    # Right axis: Brillouin zone
    plot_brillouin_zone(ax_right, scans, cmap, norm)

    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "L029_spectra_errorbar.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'L029_spectra_errorbar.jpg'}")


def plot_L032(data):
    """Plot figure for L=0.32 data (50 scans, split between left and middle)."""
    scans = data.get("0.32", [])
    if not scans:
        print("No data for L=0.32")
        return
    
    print(f"Plotting L=0.32 with {len(scans)} scans")
    
    # Setup colormap and normalization
    cmap = COLORMAP
    H_vals = [scan["H"] for scan in scans]
    K_vals = [scan["K"] for scan in scans]
    color_vals = [get_color_value(H, K) for H, K in zip(H_vals, K_vals)]
    norm = plt.Normalize(vmin=min(color_vals), vmax=max(color_vals))
    
    # Split scans
    scans_left = scans[:25]
    scans_mid = scans[25:]
    
    # Create figure with custom layout
    fig = plt.figure(figsize=FIGSIZE_3PANEL_TALL)
    
    # GridSpec: left tall, middle tall, right square
    gs = fig.add_gridspec(1, 3, width_ratios=WIDTH_RATIOS_3PANEL, wspace=PANEL_WSPACE)
    
    ax_left = fig.add_subplot(gs[0])
    ax_mid = fig.add_subplot(gs[1])
    ax_right = fig.add_subplot(gs[2])
    
    # Left axis: first 25 scans (zoomed) with magnon errorbar
    plot_waterfall(ax_left, scans_left, ENERGY_ZOOM_MIN, ENERGY_ZOOM_MAX_L032, cmap, norm, 
                   show_labels=True, show_magnon_errorbar=True)
    ax_left.set_title("L = 0.32 (scans 1-25)", fontsize=TITLE_FONTSIZE)
    
    # Middle axis: remaining scans (zoomed, with elastic line alignment) with magnon errorbar
    plot_waterfall(ax_mid, scans_mid, ENERGY_ZOOM_MIN, ENERGY_ZOOM_MAX_L032, cmap, norm, 
                   show_labels=True, align_elastic=True, show_magnon_errorbar=True)
    ax_mid.set_title("L = 0.32 (scans 26-50, aligned)", fontsize=TITLE_FONTSIZE)
    ax_mid.set_ylabel("")
    ax_mid.tick_params(labelleft=False)
    
    # Right axis: Brillouin zone (all scans)
    plot_brillouin_zone(ax_right, scans, cmap, norm)
    ax_right.xaxis.tick_top()
    ax_right.xaxis.set_label_position('top')
    
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "L032_spectra_errorbar.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'L032_spectra_errorbar.jpg'}")


def plot_L038(data):
    """Plot figure for L=0.38 data."""
    scans = data.get("0.38", [])
    scans[0:9] = scans[0:9][::-1]
    if not scans:
        print("No data for L=0.38")
        return
    
    print(f"Plotting L=0.38 with {len(scans)} scans")
    
    # Setup colormap and normalization
    cmap = COLORMAP
    H_vals = [scan["H"] for scan in scans]
    K_vals = [scan["K"] for scan in scans]
    color_vals = [get_color_value(H, K) for H, K in zip(H_vals, K_vals)]
    norm = plt.Normalize(vmin=min(color_vals), vmax=max(color_vals))
    
    # Create figure with custom layout
    fig = plt.figure(figsize=FIGSIZE_3PANEL)
    
    # GridSpec: left tall, middle tall, right square
    gs = fig.add_gridspec(1, 3, width_ratios=WIDTH_RATIOS_3PANEL, wspace=PANEL_WSPACE)
    
    ax_left = fig.add_subplot(gs[0])
    ax_mid = fig.add_subplot(gs[1])
    ax_right = fig.add_subplot(gs[2])
    
    # Left axis: full range waterfall (no magnon errorbar)
    plot_waterfall(ax_left, scans, ENERGY_FULL_MIN, ENERGY_FULL_MAX, cmap, norm, 
                   show_labels=True, show_magnon_errorbar=False)
    ax_left.set_title("L = 0.38 (full range)", fontsize=TITLE_FONTSIZE)
    
    # Middle axis: zoomed waterfall with magnon errorbar
    plot_waterfall(ax_mid, scans, ENERGY_ZOOM_MIN, ENERGY_ZOOM_MAX, cmap, norm, 
                   show_labels=True, show_magnon_errorbar=True)
    ax_mid.set_title("L = 0.38 (elastic region)", fontsize=TITLE_FONTSIZE)
    ax_mid.set_ylabel("")
    ax_mid.tick_params(labelleft=False)
    
    # Right axis: Brillouin zone
    plot_brillouin_zone(ax_right, scans, cmap, norm)
    ax_right.xaxis.tick_top()
    ax_right.xaxis.set_label_position('top')
    
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "L038_spectra_errorbar.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'L038_spectra_errorbar.jpg'}")


def plot_remaining_L(data):
    """Plot remaining L values in a compact grid."""
    # L values to skip (already plotted separately)
    skip_L = {"0.29", "0.32", "0.38", "information"}
    
    # Get remaining L values
    remaining_L = [L for L in data.keys() if L not in skip_L]
    remaining_L = sorted(remaining_L, key=float)
    
    if not remaining_L:
        print("No remaining L values to plot")
        return
    
    print(f"Plotting remaining L values: {remaining_L}")
    
    n_plots = len(remaining_L)
    
    # Determine grid size
    if n_plots <= 4:
        nrows, ncols = 2, 2
    elif n_plots <= 6:
        nrows, ncols = 2, 3
    elif n_plots <= 9:
        nrows, ncols = 3, 3
    else:
        nrows, ncols = 4, 4
    
    # Create figure
    fig, axes = plt.subplots(nrows, ncols, 
                             figsize=(FIGSIZE_GRID_SCALE[0]*ncols, FIGSIZE_GRID_SCALE[1]*nrows))
    axes = np.atleast_2d(axes).flatten()
    
    # Global colormap setup
    all_scans = []
    for L in remaining_L:
        all_scans.extend(data[L])
    
    if all_scans:
        all_color_vals = [get_color_value(s["H"], s["K"]) for s in all_scans]
        global_norm = plt.Normalize(vmin=min(all_color_vals), vmax=max(all_color_vals))
    else:
        global_norm = plt.Normalize(0, 1)
    
    cmap = COLORMAP
    
    for idx, L in enumerate(remaining_L):
        ax = axes[idx]
        scans = data[L]
        
        if not scans:
            ax.set_visible(False)
            continue
        
        # Plot waterfall (zoomed to elastic region) with magnon errorbar
        plot_waterfall(ax, scans, ENERGY_ZOOM_MIN, ENERGY_ZOOM_MAX, cmap, global_norm, 
                      show_labels=True, offset_scale=WATERFALL_OFFSET_SCALE_COMPACT,
                      show_magnon_errorbar=True)
        ax.set_title(f"L = {L} ({len(scans)} scans)", fontsize=TITLE_FONTSIZE - 1)
        
        # Add vertical line at E = 0.19 eV
        ax.axvline(0.19, color='gray', lw=2, ls='-', alpha=0.25, zorder=-10)
        
        # Compact layout: remove inner labels
        row = idx // ncols
        col = idx % ncols
        
        # Only show y-label on leftmost column
        if col != 0:
            ax.set_ylabel("")
            ax.tick_params(labelleft=False)
        
        # Only show x-label on bottom row
        if row != nrows - 1 and idx < len(remaining_L) - ncols:
            ax.set_xlabel("")
            ax.tick_params(labelbottom=False)
    
    # Hide unused axes
    for idx in range(len(remaining_L), len(axes)):
        axes[idx].set_visible(False)
    
    plt.tight_layout()
    fig.savefig(OUTPUT_DIR / "L_remaining_spectra_errorbar.jpg", dpi=DPI, bbox_inches='tight')
    plt.close(fig)
    print(f"  Saved to {OUTPUT_DIR / 'L_remaining_spectra_errorbar.jpg'}")


def main():
    """Main function to generate all visualizations."""
    print("Loading fit results...")
    data = load_data()
    
    # Print summary
    print("\nData summary:")
    for key in data.keys():
        if key != "information":
            n_success = sum(1 for s in data[key] if s.get("fit_result", {}).get("fit_success", False))
            print(f"  L={key}: {len(data[key])} scans ({n_success} successful fits)")
    
    print("\nGenerating figures...")
    
    # Generate individual figures
    plot_L029(data)
    plot_L032(data)
    plot_L038(data)
    plot_remaining_L(data)
    
    print("\nDone!")


if __name__ == "__main__":
    main()

