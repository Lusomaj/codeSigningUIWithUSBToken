# Create a virtual environment
python -m venv venv
.\venv\Scripts\Activate.ps1

# Install dependencies
pip install -r requirements.txt

# Run PyInstaller
pyinstaller --noconfirm --onedir --windowed --name "CodeSigner" main.py

Write-Host "Build complete! Check the 'dist/CodeSigner' folder."
