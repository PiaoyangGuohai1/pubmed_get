# PubMedGet Windows Packaging Guide

This directory contains the tooling required to bundle the project into a
standalone Windows application using [PyInstaller](https://pyinstaller.org/).

## Prerequisites

* Windows 10 or later.
* Python 3.10 or newer installed and available on the `PATH`.
* Sufficient privileges to install Python packages into the current environment.

## Build Steps

1. Open **PowerShell** and navigate to the repository root.
2. Execute the build script:

   ```powershell
   powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1
   ```

   The script installs dependencies (unless `-SkipDependencyInstall` is
   provided), runs PyInstaller with the bundled `pubmed_get.spec`, and produces
   the distributable files under `dist\PubMedGet`.

3. (Optional) Skip dependency installation if you manage the environment
   yourself:

   ```powershell
   powershell -ExecutionPolicy Bypass -File packaging\windows\build.ps1 -SkipDependencyInstall
   ```

## Resulting Distribution

The build output directory `dist\PubMedGet` contains:

* `PubMedGet.exe` – the command-line entry point that mirrors `python -m script.main`.
* A `data` folder copied next to the executable, ensuring read/write access for
  bundled CSV files.

To verify the executable, open a PowerShell window inside `dist\PubMedGet` and
run:

```powershell
./PubMedGet.exe -h
```

The standard command-line options and workflows described in the main
`README.md` apply to the packaged binary.

