# Step1: Import deps
from langchain_core.tools import tool
from datetime import datetime
from pathlib import Path
import subprocess
import shutil

@tool
def render_latex_pdf(latex_content: str) -> str:
    """Render a LaTeX document to PDF using MiKTeX (pdflatex).

    Args:
        latex_content: The LaTeX document content as a string

    Returns:
        Path to the generated PDF document
    """

    # Check if pdflatex is installed
    if shutil.which("pdflatex") is None:
        raise RuntimeError(
            "pdflatex is not installed or not added to PATH. Install MiKTeX and restart VS Code."
        )

    try:
        # Step2: Create output directory
        output_dir = Path("output").absolute()
        output_dir.mkdir(exist_ok=True)

        # Step3: Setup filenames
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        tex_filename = f"paper_{timestamp}.tex"
        pdf_filename = f"paper_{timestamp}.pdf"

        tex_file = output_dir / tex_filename
        tex_file.write_text(latex_content, encoding="utf-8")

        # Step4: Run pdflatex (twice for references)
        for _ in range(2):
            result = subprocess.run(
                ["pdflatex", "-interaction=nonstopmode", tex_filename],
                cwd=output_dir,
                capture_output=True,
                text=True,
            )

            if result.returncode != 0:
                raise RuntimeError(
                    f"LaTeX compilation failed:\n{result.stderr}"
                )

        final_pdf = output_dir / pdf_filename

        if not final_pdf.exists():
            raise FileNotFoundError("PDF file was not generated.")

        print(f"Successfully generated PDF at {final_pdf}")
        return str(final_pdf)

    except Exception as e:
        print(f"Error rendering LaTeX: {str(e)}")
        raise