# Environment Setup & Reproducibility Guide

## Why Virtual Environments?
- Prevents dependency conflicts across projects.
- Guarantees reproducible builds via pinned `requirements.txt`.
- Isolates Jupyter kernels so notebooks always run against project-specific packages.

## Setup Commands (Project-level `.venv`)
```bash
# 1. Create virtual environment
python -m venv .venv

# 2. Activate virtual environment
# Windows (PowerShell):
.venv\Scripts\Activate.ps1
# Windows (CMD):
.venv\Scripts\activate.bat
# Mac/Linux:
source .venv/bin/activate

# 3. Upgrade pip & install dependencies
python -m pip install --upgrade pip
pip install pandas duckdb pyarrow faker jupyter ipykernel

# 4. Register .venv as a dedicated Jupyter kernel
python -m ipykernel install --user --name=ecom-de-venv --display-name="Python (ecom-de)"

# 5. Freeze exact versions for reproducibility
pip freeze > requirements.txt