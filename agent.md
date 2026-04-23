# Agent Guidance for CHM Project

This project focuses on converting Markdown manuals into CHM (Compiled HTML Help) files.

## Required Tools

The following tools are required for the conversion process:
- **Pandoc**: Used to convert Markdown to HTML.
- **HTML Help Workshop**: Used to compile HTML and project files into a CHM file.

## Installation Guide

If these tools are not already installed on the system, installers are provided in the `installer\` directory:

1. **Pandoc**: `installer\pandoc-3.9.0.2-windows-x86_64.msi`
   - Run this installer to enable Markdown to HTML conversion.
2. **HTML Help Workshop**: `installer\htmlhelp.exe`
   - Run this installer to provide the `hhc.exe` compiler.

### Installation via CLI
You can use `run_shell_command` to execute these installers if needed:
- `msiexec /i installer\pandoc-3.9.0.2-windows-x86_64.msi /quiet /qn` (for Pandoc)
- `installer\htmlhelp.exe /Q` (Check specific silent flags for HTML Help Workshop as it is an older installer).

## Workflow
Use the `doc-to-chm` skill to manage the conversion process. Ensure the paths to `pandoc` and `hhc.exe` are correctly configured in your environment or used directly from their installation paths.
