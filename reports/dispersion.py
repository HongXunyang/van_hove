from report_generator import ReportGenerator
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures" / "rixs_fit"

report = ReportGenerator(
    title="Magnon Dispersion Analysis",
    output_dir="/Users/hongxunyang/Library/CloudStorage/OneDrive-Personal/5_second_website/research/reports/van_hove",
    main_file="van_hove.html",
    filename="dispersion",
    is_password=True,
    password="xun",
)

# =============================================================================
# Section 1: Waterfall Spectra with Magnon Markers
# =============================================================================
report.add_section(
    identifier="waterfall_spectra",
    title="Waterfall Spectra with Magnon Markers",
    content="""
RIXS spectra are displayed as waterfall plots with fitted magnon peak positions marked by errorbars.
Each spectrum is colored according to its position in the Brillouin zone using \\(\\sqrt{H^2 + K^2}\\) as the color value.

### Data Filtering

Only data points with magnon energy uncertainty below 0.08 eV are shown.

### Magnon Peak Position

The displayed magnon peak position is determined by finding the maximum of the DHO (Damped Harmonic Oscillator) 
broadened curve, which accounts for the instrumental resolution convolution.
""",
    figures=[
        (str(FIGURES_DIR / "L029_spectra_errorbar.jpg"), "RIXS spectra at L = 0.29 with magnon peak errorbars. Left: full energy range. Middle: elastic region with magnon markers. Right: measured points in H-K plane."),
        (str(FIGURES_DIR / "L032_spectra_errorbar.jpg"), "RIXS spectra at L = 0.32 (50 scans split into two panels) with magnon peak errorbars."),
        (str(FIGURES_DIR / "L038_spectra_errorbar.jpg"), "RIXS spectra at L = 0.38 with magnon peak errorbars."),
        (str(FIGURES_DIR / "L_remaining_spectra_errorbar.jpg"), "RIXS spectra for remaining L values with magnon peak errorbars."),
    ],
)

# =============================================================================
# Section 2: 2D Scatter Plot
# =============================================================================
report.add_section(
    identifier="scatter_plot",
    title="2D Scatter Plot in H-K Plane",
    content="""
The magnon dispersion is visualized as a scatter plot in the H-K momentum plane, 
with each point colored by its magnon energy \\(\\omega_0\\).

### Data Selection

- Only fits with uncertainty \\(\\sigma_{\\omega_0} < 0.05\\) eV are included
- Magnon energy is computed as \\(\\omega_0 = E_{\\text{magnon}} - E_{\\text{elastic}}\\)

### Color Scale

Points are colored using a perceptually uniform colormap (tropical), 
where warmer colors indicate higher magnon energies.
""",
    figures=[
        (str(FIGURES_DIR / "dispersion_scatter_main_L.jpg"), "Magnon energy scatter plot in H-K plane for L = 0.29, 0.32, and 0.38. Color indicates magnon energy."),
    ],
)

# =============================================================================
# Section 3: 1D Dispersion Along High-Symmetry Directions
# =============================================================================
report.add_section(
    identifier="dispersion_1d",
    title="1D Dispersion Along High-Symmetry Directions",
    content="""
The magnon dispersion is extracted along two high-symmetry directions in the Brillouin zone:

### Direction 1: H + K = 0 (Diagonal)

Points satisfying \\(|H + K| < 0.08\\) are selected along the zone diagonal.

### Direction 2: H - K = 0.5

Points satisfying \\(|H - K - 0.5| < 0.08\\) are selected along this perpendicular cut.

### Error Bars

Vertical error bars represent the uncertainty in the fitted magnon frequency \\(\\omega_0\\).
""",
    figures=[
        (str(FIGURES_DIR / "dispersion_1d_main_L.jpg"), "1D magnon dispersion along high-symmetry directions. Top row: H + K = 0 diagonal. Bottom row: H - K = 0.5 direction. Columns show L = 0.29, 0.32, and 0.38."),
    ],
)

# =============================================================================
# Section 4: 3D Visualization
# =============================================================================
report.add_section(
    identifier="dispersion_3d",
    title="3D Magnon Dispersion Surface",
    content="""
The magnon dispersion is visualized in 3D with:
- **X-Y plane**: Momentum coordinates (H, K) in reciprocal lattice units
- **Z-axis**: Magnon energy \\(\\omega_0\\) in eV

### Visualization Features

- **Vertical stems**: Lines from the H-K plane to the magnon energy height
- **Color coding**: Points colored by magnon energy using the same colormap
- **High-symmetry lines**: 
  - Orange line: H + K ≈ 0 direction
  - Blue line: H - K = 0.5 direction

### Data Filtering

Only fits with uncertainty \\(\\sigma_{\\omega_0} < 0.05\\) eV are displayed.
""",
    figures=[
        (str(FIGURES_DIR / "dispersion_3d_L029.jpg"), "3D magnon dispersion for L = 0.29."),
        (str(FIGURES_DIR / "dispersion_3d_L032.jpg"), "3D magnon dispersion for L = 0.32."),
        (str(FIGURES_DIR / "dispersion_3d_L038.jpg"), "3D magnon dispersion for L = 0.38."),
    ],
)

report.generate()

