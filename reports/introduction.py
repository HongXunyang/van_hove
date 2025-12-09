from report_generator import ReportGenerator
from pathlib import Path

# Get the project root directory
PROJECT_ROOT = Path(__file__).parent.parent
FIGURES_DIR = PROJECT_ROOT / "figures" / "data_process"

report = ReportGenerator(
    title="Introduction",
    output_dir="/Users/hongxunyang/Library/CloudStorage/OneDrive-Personal/5_second_website/research/reports/van_hove",
    main_file="van_hove.html",
    filename="introduction",
    is_password=True,
    password="xun",
)

# =============================================================================
# Section 0: Introduction
# =============================================================================
report.add_section(
    identifier="introduction",
    title="Introduction",
    content="""
(To be written)
""",
)

# =============================================================================
# Section 1: Data Preprocessing
# =============================================================================
report.add_section(
    identifier="data_preprocess",
    title="Data Preprocessing",
    content="""
The RIXS data was collected at multiple $L$ values along the $(H, K, L)$ direction in reciprocal space. 
Raw spec files from three measurement sessions (Oct 5, 6, 8, 2023) were converted to JSON format 
and unified into a single dataset organized by $L$ value.

Each scan entry contains:
- Momentum in r.l.u. $(H, K, L)$
- Energy loss spectrum (positive energy = excitations)
- Intensity normalized by mirror current
- Sample position and angle metadata

The energy axis was inverted during preprocessing to follow the standard RIXS convention 
where positive energy corresponds to energy loss.
""",
)

# =============================================================================
# Section 2: RIXS Spectra
# =============================================================================
report.add_section(
    identifier="rixs_spectra",
    title="RIXS Spectra",
    content="""
RIXS spectra measured at different $(H, K)$ points for various $L$ values. 
The spectra are normalized by mirror current and colored by $\\sqrt{H^2 + K^2}$ 
to visualize the momentum dependence.
""",
    figures=[
        (str(FIGURES_DIR / "L029_spectra.png"), "RIXS spectra at L = 0.29. Left: full energy range showing dd-excitations. Middle: elastic region. Right: measured points in the H-K plane."),
        (str(FIGURES_DIR / "L032_spectra.png"), "RIXS spectra at L = 0.32 (50 scans). Left: scans 1-25. Middle: scans 26-50 with elastic line alignment. Right: H-K coverage."),
        (str(FIGURES_DIR / "L038_spectra.png"), "RIXS spectra at L = 0.38. Left: full energy range. Middle: elastic region. Right: H-K plane."),
        (str(FIGURES_DIR / "L_remaining_spectra.png"), "RIXS spectra for remaining L values (L = 0.23 to 0.37). Gray vertical line marks E = 0.19 eV."),
    ],
)

report.generate()
