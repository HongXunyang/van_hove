from report_generator import ReportGenerator
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures" / "rixs_fit"

report = ReportGenerator(
    title="RIXS Fit",
    output_dir="/Users/hongxunyang/Library/CloudStorage/OneDrive-Personal/5_second_website/research/reports/van_hove",
    main_file="van_hove.html",
    filename="rixs_fit",
    is_password=True,
    password="xun",
)

# =============================================================================
# Section 1: Fitting Model
# =============================================================================
report.add_section(
    identifier="fitting_model",
    title="Fitting Model",
    content="""
The RIXS spectra are fitted with a combined model consisting of four components:

$$
I(E) = I_{\\text{elastic}}(E) + I_{\\text{phonon}}(E) + I_{\\text{magnon}}(E) + I_{\\text{background}}(E)
$$

### 1. Elastic Peak (Gaussian)

The elastic line is modeled as a Gaussian centered near \\(E = 0\\):

$$
I_{\\text{elastic}}(E) = A_{\\text{el}} \\exp\\left( -\\frac{(E - E_{\\text{el}})^2}{2\\sigma_{\\text{el}}^2} \\right)
$$

where \\(\\sigma = \\text{FWHM} / (2\\sqrt{2\\ln 2})\\).

**Parameters:**
- \\(E_{\\text{el}}\\): Elastic peak position, range \\([-0.02, 0.02]\\) eV
- \\(A_{\\text{el}}\\): Elastic amplitude, range \\([0, \\infty)\\)
- FWHM: Elastic peak width, range \\([0.03, 0.05]\\) eV

### 2. Phonon Peak (Gaussian)

A secondary Gaussian peak for the phonon contribution:

$$
I_{\\text{phonon}}(E) = A_{\\text{ph}} \\exp\\left( -\\frac{(E - E_{\\text{ph}})^2}{2\\sigma_{\\text{ph}}^2} \\right)
$$

**Parameters:**
- \\(E_{\\text{ph}}\\): Phonon peak position (hard bound), range \\([0.04, 0.08]\\) eV
- \\(A_{\\text{ph}}\\): Phonon amplitude, range \\([0, \\infty)\\)
- FWHM: Phonon peak width, range \\([0.03, 0.05]\\) eV

### 3. Magnon (Damped Harmonic Oscillator)

The magnon excitation is modeled using a Damped Harmonic Oscillator (DHO) profile convolved with instrumental resolution:

$$
\\chi''(E) = \\frac{A \\gamma^2 \\omega_0 \\cdot E}{(E^2 - \\omega_0^2)^2 + (E\\gamma)^2} \\cdot [n_B(E) + 1]
$$

where \\(n_B(E) = 1/(e^{E/k_BT} - 1)\\) is the Bose factor. The DHO is then convolved with a Gaussian of FWHM = 39.5 meV (instrumental resolution).

**Parameters:**
- \\(\\omega_0\\): Undamped magnon frequency, range \\([0.08, 0.45]\\) eV
- \\(A\\): Magnon amplitude, range \\([0, \\infty)\\)
- \\(\\gamma\\): Damping term, range \\([0.01, 0.5]\\) eV

### 4. Background (Quadratic)

A quadratic background centered at \\(E_c\\):

$$
I_{\\text{bg}}(E) = \\begin{cases}
A_{\\text{bg}} - \\frac{A_{\\text{bg}}}{E_c^2}(E - E_c)^2 & E > 0 \\\\
0 & E \\leq 0
\\end{cases}
$$

**Parameters:**
- \\(E_c\\): Background center, range \\([0.1, 1.0]\\) eV
- \\(A_{\\text{bg}}\\): Background amplitude, range \\([0, 0.02]\\)

### Fitting Procedure

- **Energy range**: \\([-0.01, 0.45]\\) eV
- **Method**: `scipy.optimize.curve_fit` with bounds
- **Uncertainties**: Standard deviation from covariance matrix diagonal
""",
)

# =============================================================================
# Section 2: Fit Results
# =============================================================================
report.add_section(
    identifier="fit_results",
    title="Fit Results",
    content="""
The fitted spectra with decomposed components. The magnon contribution is shown in color (matching the spectrum), 
while elastic, phonon, and background contributions are shown in light gray. 
Down-pointing arrows mark the fitted magnon peak positions.
""",
    figures=[
        (str(FIGURES_DIR / "L029_spectra.jpg"), "Fitted RIXS spectra at L = 0.29. Left: full energy range. Middle: elastic region with fit components. Right: measured points in the H-K plane."),
        (str(FIGURES_DIR / "L032_spectra.jpg"), "Fitted RIXS spectra at L = 0.32 (50 scans). Both left and middle panels show zoomed elastic region with magnon fits."),
        (str(FIGURES_DIR / "L038_spectra.jpg"), "Fitted RIXS spectra at L = 0.38. Left: full energy range. Middle: elastic region with fit components. Right: H-K plane."),
        (str(FIGURES_DIR / "L_remaining_spectra.jpg"), "Fitted RIXS spectra for remaining L values (L = 0.23 to 0.37) with magnon peak markers."),
    ],
)

report.generate()

