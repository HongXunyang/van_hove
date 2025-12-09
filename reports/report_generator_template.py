"""
=============================================================================
Report Generator Template & Instructions
=============================================================================

This template demonstrates how to use the ReportGenerator class to create
HTML reports with sections, figures, and parameters.

Usage:
    1. Import ReportGenerator
    2. Initialize with title, output directory, and optional settings
    3. Add sections with content (markdown), figures, and parameters
    4. Call generate() to create the HTML report

"""

from report_generator import ReportGenerator
from pathlib import Path

# =============================================================================
# INITIALIZATION
# =============================================================================

report = ReportGenerator(
    # Required: Title displayed at the top of the report
    title="My Report Title",
    
    # Required: Directory where the HTML report will be saved
    output_dir="/path/to/output/directory",
    
    # Optional: Name of the main index file (table of contents)
    # Default: uses config default
    main_file="index.html",
    
    # Optional: Output filename (without .html extension)
    # Default: generated from title (e.g., "my_report_title.html")
    filename="my_report",
    
    # Optional: Enable password protection for the reports
    is_password=False,
    
    # Optional: Password for accessing reports (if is_password=True)
    password="your_password",
)

# =============================================================================
# ADDING SECTIONS
# =============================================================================

# Basic section with markdown content
report.add_section(
    # Unique identifier for the section (used internally)
    identifier="section_1",
    
    # Title displayed as section header
    title="Section Title",
    
    # Content in MARKDOWN format
    # Supports:
    #   - Standard markdown syntax (headers, bold, italic, lists, etc.)
    #   - LaTeX math: inline $E = mc^2$ or block $$E = mc^2$$
    content="""
This is the section content in **markdown** format.

You can include:
- Bullet points
- **Bold** and *italic* text
- LaTeX math: $E = mc^2$

Block equations:
$$
\\chi(q, \\omega) = \\frac{1}{N} \\sum_{k} \\frac{f(\\epsilon_k) - f(\\epsilon_{k+q})}{\\omega + \\epsilon_k - \\epsilon_{k+q} + i\\eta}
$$
""",
)

# Section with figures
report.add_section(
    identifier="section_with_figures",
    title="Results with Figures",
    content="""
Here are the main results of the analysis.
""",
    # Figures can be specified as:
    #   1. Just the path: "path/to/figure.png"
    #   2. Tuple with caption: ("path/to/figure.png", "Figure caption")
    figures=[
        ("path/to/figure1.png", "Figure 1: Description of the first figure."),
        ("path/to/figure2.png", "Figure 2: Description of the second figure."),
        "path/to/figure3.png",  # Without caption
    ],
)

# Section with parameters table
report.add_section(
    identifier="section_with_params",
    title="Simulation Parameters",
    content="""
The following parameters were used in the simulation.
""",
    # Parameters are displayed as a table
    parameters={
        "Temperature": "300 K",
        "Lattice constant": "3.905 Å",
        "Exchange coupling J": "120 meV",
        "Number of sites": 1000,
        "Convergence threshold": 1e-6,
    },
)

# Section with everything
report.add_section(
    identifier="full_section",
    title="Complete Section Example",
    content="""
This section demonstrates all features combined.

### Subsection
With nested content and math: $\\hbar\\omega = 190$ meV.
""",
    figures=[
        ("path/to/dispersion.png", "Magnon dispersion relation"),
    ],
    parameters={
        "q-point": "(0.25, -0.25, 0.32)",
        "Energy resolution": "40 meV",
    },
)

# =============================================================================
# GENERATE THE REPORT
# =============================================================================

report.generate()

# =============================================================================
# OPTIONAL: UPDATE TODO LIST
# =============================================================================

# You can also maintain a todo list that appears on the main index page
report.update_todo_list(
    identifier="task_1",
    content="Fit the magnon dispersion",
    is_check=False,  # False = not done, True = completed
)

report.update_todo_list(
    identifier="task_2", 
    content="Compare with theory",
    is_check=True,  # Mark as completed
)

# =============================================================================
# TIPS & BEST PRACTICES
# =============================================================================

"""
1. FIGURE PATHS:
   - Use absolute paths or Path objects for reliability
   - Supported formats: PNG, JPG, SVG, etc.
   - Figures are embedded as base64 in the HTML (no external dependencies)

2. MARKDOWN CONTENT:
   - Content is automatically converted to HTML
   - Leading whitespace is stripped, so you can use triple-quoted strings
   - LaTeX requires double backslashes in Python strings: \\frac, \\sum, etc.

3. SECTION IDENTIFIERS:
   - Must be unique within a report
   - Used for internal linking and organization

4. MULTIPLE REPORTS:
   - Multiple reports can share the same output_dir
   - They will all appear in the main index file
   - Each report should have a unique filename

5. PASSWORD PROTECTION:
   - Creates a login page when is_password=True
   - Simple client-side protection (not cryptographically secure)

6. PARAMETERS:
   - Parameters are displayed in the content section (not as a separate table by default)
   - Use for displaying simulation/experimental parameters
"""

