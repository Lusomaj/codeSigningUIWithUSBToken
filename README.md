# Unified Code-Signing Dashboard

A unified, Python-based GUI dashboard for securely code-signing Windows Executables (`.exe`) and Java Archives (`.jar`). Developed specifically for easy and safe code-signing using native tools, with built-in hardware token support, hash validation, and signature verification.

**Developer:** Joseph Lusoma

## Features

- **Multi-Format Support:** Seamlessly supports both `.exe` and `.jar` signing.
- **Safe Copy Signing:** Automatically creates a backup of the target file appended with `_signed_YYYYMMDD` (e.g. `app_signed_20260617.exe`). The original file is never modified or overwritten.
- **Automated SHA-256 Hashing:** Automatically calculates and displays the SHA-256 hash of the final signed binary, allowing you to easily copy it for Software Integrity Certificates.
- **Hardware Token Integration:** Out-of-the-box support for SafeNet eTokens via PKCS11 for secure `.jar` signing.
- **Built-in Validation & Verification:** 
  - Compare the newly generated hash against an expected hash.
  - Automatically runs native verification (`signtool verify /pa` or `jarsigner -verify`) to ensure the digital signature is completely valid and trusted.
- **Customizable Tool Paths:** Specify a custom path to your `signtool.exe` or `jarsigner.exe` directly in the UI.

## Prerequisites

- **Python 3.11+**
- **Windows SDK:** Required for `signtool.exe` (if signing `.exe` files).
- **Java Development Kit (JDK):** Required for `jarsigner.exe` (if signing `.jar` files).
- **SafeNet Authentication Client:** Required if you are signing `.jar` files with an eToken (utilizes `eTPKCS11.dll`).

## Setup & Installation

1. **Clone the repository:**
   ```cmd
   git clone <repository-url>
   cd APP_Signing_Tool
   ```

2. **Install Python Dependencies:**
   ```cmd
   pip install -r requirements.txt
   ```

## Usage

You can run the application directly via Python:
```cmd
python main.py
```

### Signing an Application
1. Click **Browse** and select your target `.exe` or `.jar` file.
2. Ensure the **Timestamp URL** is correct (defaults to `http://timestamp.digicert.com`).
3. If signing a `.jar` file, enter your **Certificate Alias**.
4. Verify the **Signer Path** points to your installation of `signtool.exe`.
5. Click **Sign Application**. A signed copy of your app will be created, and its new SHA-256 hash will be displayed.

### Verifying a Signature
1. Select the signed file you want to verify.
2. (Optional) Paste the expected hash into the **Expected Hash** field.
3. Click **Verify App & Hash**. The console will output the native verification logs and confirm if the signature is valid and untampered.

## Building the Executable

To compile the application into a standalone `.exe` that doesn't require Python to be installed:

Run the included PowerShell build script:
```powershell
.\build.ps1
```
This script will automatically set up a virtual environment, install dependencies, and run PyInstaller. The final executable will be located in `dist/CodeSigner/CodeSigner.exe`.

## License
Copyright © Interswitch EA. All Rights Reserved.
