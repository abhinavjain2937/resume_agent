# resume_agent
# ResumeAgent

A grounded, modular AI resume engineering system that analyzes job descriptions, matches verified candidate evidence, generates ATS-friendly LaTeX resumes, and validates output through bounded critic loops.

## Setup (Windows 11 / PowerShell)

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -e ".[dev]"