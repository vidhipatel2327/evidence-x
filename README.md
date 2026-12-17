# Evidence X

### File Intelligence Laboratory

Evidence X is a read-only desktop file forensics and binary analysis application built with Python and PySide6. It provides a single investigation workspace for identifying files, verifying file formats, calculating cryptographic fingerprints, inspecting raw bytes, extracting readable strings, analyzing metadata, measuring entropy, detecting suspicious extension mismatches, and exporting forensic reports.

The project was designed around a simple idea: **do not trust a file only because of its name or extension. Inspect the evidence itself.**

Evidence X examines the underlying contents of a file while preserving the original evidence. It combines several common forensic analysis techniques inside a focused graphical interface designed for technical investigation without unnecessary visual clutter.

---

---

## Screenshots

### Investigation Overview

Evidence X provides a centralized read-only investigation workspace with file identification, cryptographic fingerprints, investigation summaries, and forensic findings.

![Evidence X Investigation Overview](screenshots/evidence-x-overview.png)

### Extension Mismatch Detection

Evidence X verifies a file using its binary signature instead of trusting its filename. In this example, a file named `suspicious.txt` is correctly identified as a JPEG image and flagged with an extension mismatch warning.

![Evidence X Extension Mismatch Detection](screenshots/evidence-x-extension-mismatch.png)

### Hex Viewer

The Hex Viewer provides paginated byte-level inspection with hexadecimal and ASCII representations, page navigation, and direct offset jumping.

![Evidence X Hex Viewer](screenshots/evidence-x-hex-viewer.png)

### Strings Analysis

Readable ASCII sequences can be extracted, searched, filtered by minimum length, and traced directly back to their location in the Hex Viewer.

![Evidence X Strings Analysis](screenshots/evidence-x-strings.png)

### Metadata Intelligence

Evidence X extracts filesystem information, image properties, EXIF metadata, XMP metadata, and available location information.

![Evidence X Metadata Analysis](screenshots/evidence-x-metadata.png)

### Entropy Analysis

Evidence X calculates Shannon entropy across the evidence, visualizes the entropy profile, analyzes individual regions, and allows interesting regions to be opened directly in the Hex Viewer.

![Evidence X Entropy Analysis](screenshots/evidence-x-entropy.png)

---

## Table of Contents

- [Screenshots](#screenshots)
- [Overview](#overview)
- [Why Evidence X](#why-evidence-x)
- [Key Features](#key-features)
- [Application Interface](#application-interface)
- [Investigation Workflow](#investigation-workflow)
- [File Identification](#file-identification)
- [Extension Verification](#extension-verification)
- [Cryptographic Fingerprints](#cryptographic-fingerprints)
- [Hex Viewer](#hex-viewer)
- [Strings Analysis](#strings-analysis)
- [Metadata Analysis](#metadata-analysis)
- [EXIF and XMP Analysis](#exif-and-xmp-analysis)
- [Location Intelligence](#location-intelligence)
- [Entropy Analysis](#entropy-analysis)
- [Investigation Summary](#investigation-summary)
- [Forensic Findings](#forensic-findings)
- [Report Export](#report-export)
- [Drag and Drop](#drag-and-drop)
- [Read-Only Design](#read-only-design)
- [Supported File Identification](#supported-file-identification)
- [Technology Stack](#technology-stack)
- [Project Architecture](#project-architecture)
- [Installation](#installation)
- [Running Evidence X](#running-evidence-x)
- [Running the Tests](#running-the-tests)
- [Example Investigation](#example-investigation)
- [Understanding Entropy](#understanding-entropy)
- [Security and Forensic Considerations](#security-and-forensic-considerations)
- [Current Limitations](#current-limitations)
- [Design Philosophy](#design-philosophy)
- [Future Possibilities](#future-possibilities)
- [Development](#development)
- [License](#license)

---

# Overview

Evidence X provides a desktop environment for examining files without modifying the original evidence.

When a file is loaded, Evidence X begins by examining its binary signature rather than simply trusting the filename extension. It then calculates cryptographic hashes and creates an investigation that can be explored through five primary analysis views:

1. **Overview**
2. **Hex**
3. **Strings**
4. **Metadata**
5. **Entropy**

Additional forensic findings are generated as deeper analyses are performed.

The application can analyze normal files as well as files whose extensions do not match their actual contents.

For example, a JPEG image renamed:

```text
suspicious.txt
```

can still be identified as a JPEG because Evidence X examines its binary signature.

The application can then report:

```text
EXTENSION MISMATCH

File claims .txt, but its contents identify as JPEG Image.
```

This demonstrates one of the core principles behind Evidence X:

> File extensions are labels. Binary evidence provides stronger information about what a file actually contains.

---

# Why Evidence X

Many operating systems determine how to display or open a file largely from its filename extension.

However, renaming:

```text
photo.jpg
```

to:

```text
document.txt
```

does not transform the underlying JPEG data into text.

The bytes remain the same.

Evidence X investigates those bytes.

The project brings several useful forensic techniques together in one interface so an investigator can move naturally from basic file identification into deeper inspection.

A typical investigation might involve:

```text
File
  ↓
Binary Signature
  ↓
Format Verification
  ↓
Cryptographic Hashing
  ↓
Hex Inspection
  ↓
String Extraction
  ↓
Metadata Analysis
  ↓
Entropy Analysis
  ↓
Forensic Findings
  ↓
Investigation Report
```

---

# Key Features

Evidence X currently provides:

- Binary file-signature identification
- Claimed-extension verification
- Extension mismatch detection
- SHA-256 hashing
- SHA-1 hashing
- MD5 hashing
- Copyable cryptographic fingerprints
- Paginated hexadecimal inspection
- Direct offset navigation
- Editable page navigation
- ASCII representation of binary data
- Printable ASCII string extraction
- String search
- Configurable minimum string length
- Strings-to-Hex navigation
- Filesystem metadata analysis
- Image-property extraction
- EXIF metadata extraction
- XMP metadata extraction
- GPS metadata detection
- Entropy calculation
- Regional entropy analysis
- Entropy visualization
- Entropy-to-Hex navigation
- Investigation Summary
- Dynamic forensic findings
- Suspicious extension warnings
- Drag-and-drop evidence loading
- PDF forensic report export
- TXT forensic report export
- Read-only evidence workflow
- Cached investigation views for faster navigation
- Automated test coverage for the core analysis components

---

# Application Interface

Evidence X uses a restrained dark forensic interface intended to keep attention on the evidence.

The main workspace is divided into three primary areas.

### Investigation Navigation

The left side provides access to:

```text
Overview
Hex
Strings
Metadata
Entropy
```

### Analysis Workspace

The center of the application contains the currently selected investigation tool.

### Findings

The right side contains:

- Investigation Summary
- File-identification findings
- Extension verification
- Integrity status
- Metadata findings
- XMP findings
- Context findings
- Entropy findings
- Warnings and anomalies

A status bar at the bottom displays the current analysis state and active evidence.

---

# Investigation Workflow

Evidence can be loaded in two ways.

### File Selection

Click:

```text
SELECT EVIDENCE
```

and choose a local file.

### Drag and Drop

A file can also be dragged directly from the operating system into Evidence X.

Evidence X then performs the initial investigation and displays the Overview.

The original file is not intentionally modified during analysis.

---

# File Identification

Evidence X examines the beginning of the file for known binary signatures, sometimes called **magic bytes**.

Examples include signatures such as:

```text
PNG
89 50 4E 47 0D 0A 1A 0A
```

and:

```text
JPEG
FF D8 FF
```

A file's detected format is determined from its contents rather than solely from its extension.

The Overview displays:

- Filename
- Claimed extension
- File size
- Detected format
- MIME type
- Binary signature
- Verification status

---

# Extension Verification

After detecting the actual format, Evidence X compares the detected format with the file's claimed extension.

A normal file may display:

```text
FORMAT VERIFIED
```

while a renamed or disguised file may display:

```text
MISMATCH DETECTED
```

For example:

```text
Filename: suspicious.txt
Extension: .txt

Detected format: JPEG Image
MIME: image/jpeg
Signature: FF D8 FF

Status: MISMATCH
```

The Findings panel also generates an extension mismatch warning.

This does not automatically mean a file is malicious. There are legitimate reasons for extension mismatches, but the discrepancy is useful forensic information.

---

# Cryptographic Fingerprints

Evidence X calculates three hashes for loaded evidence:

### SHA-256

SHA-256 produces a 256-bit cryptographic fingerprint.

It is the primary modern hash displayed by Evidence X.

### SHA-1

SHA-1 is also calculated for compatibility with workflows and historical forensic records that may reference SHA-1 values.

### MD5

MD5 is included because it remains common in legacy forensic databases and file-identification workflows.

MD5 and SHA-1 should not be treated as collision-resistant modern security primitives.

### Why hashes matter

A cryptographic hash can be used to:

- Identify a file
- Compare evidence
- Detect later changes
- Reference evidence in reports
- Verify that two copies contain identical bytes

Evidence X provides a **COPY** button beside each hash.

After copying, the button temporarily displays:

```text
COPIED ✓
```

---

# Hex Viewer

The Hex Viewer provides byte-level inspection of evidence.

Each row displays:

```text
OFFSET    HEX BYTES                         ASCII
```

The hexadecimal representation shows the actual byte values, while the ASCII representation makes printable characters easier to recognize.

### Pagination

Large files are divided into manageable pages rather than attempting to display the entire file simultaneously.

Users can:

- Move to the previous page
- Move to the next page
- Enter a specific page number

### Offset Navigation

Users can enter an offset such as:

```text
0x10000
```

and navigate directly to that region.

This is especially useful when another Evidence X module identifies an interesting location inside a file.

---

# Strings Analysis

Binary files frequently contain readable text mixed with non-printable data.

Evidence X scans evidence for printable ASCII sequences and displays:

```text
OFFSET
LENGTH
STRING
```

The offset shows where the string occurs inside the file.

### Search

Extracted strings can be filtered using the search field.

This can help locate terms such as:

```text
http
password
Adobe
XML
Screenshot
UserComment
```

depending on the file being investigated.

### Minimum Length

Users can change the minimum extracted string length.

Larger minimum values reduce short, noisy strings and emphasize longer readable sequences.

### Strings to Hex

String offsets are interactive.

Selecting an offset opens the Hex Viewer at the corresponding location so the surrounding bytes can be inspected.

This creates a workflow such as:

```text
Interesting String
      ↓
String Offset
      ↓
Hex Viewer
      ↓
Raw surrounding bytes
```

---

# Metadata Analysis

The Metadata view organizes information recovered from the filesystem and supported embedded metadata.

Depending on the evidence type, the view may include:

### Filesystem Metadata

- Created time
- Modified time
- Accessed time
- File size

### Image Properties

For supported images:

- Image format
- Dimensions
- Width
- Height
- Color mode

### Embedded EXIF

When present, standard EXIF fields are extracted and displayed.

### XMP Metadata

Evidence X can also recover structured XMP information from supported image files.

---

# EXIF and XMP Analysis

EXIF and XMP are different metadata systems that may provide useful contextual information.

## EXIF

EXIF data may include information such as:

- Resolution
- Camera properties
- Image dimensions
- Timestamps
- GPS information

The exact fields depend on the file.

## XMP

Adobe's Extensible Metadata Platform can store additional structured information.

Evidence X parses supported embedded XMP packets and displays recovered fields separately.

An example investigation recovered:

```text
Pixel X Dimension    2940
Pixel Y Dimension    1912
User Comment         Screenshot
xmptk                XMP Core 6.0.0
```

Evidence X can also use selected metadata values to create higher-level forensic findings.

For example, an XMP user comment containing:

```text
Screenshot
```

can produce an **IMAGE CONTEXT** finding.

---

# Location Intelligence

When GPS coordinates are available through supported EXIF metadata, Evidence X can extract latitude and longitude.

If coordinates are present, the investigation may generate a warning because location metadata can contain privacy-sensitive information.

If GPS data is absent, the Metadata view reports that no coordinates were recovered.

Evidence X does not infer a location when no embedded coordinates exist.

---

# Entropy Analysis

Evidence X calculates Shannon entropy to estimate the statistical randomness of file data.

Entropy values range approximately from:

```text
0.0
```

to:

```text
8.0
```

for byte-oriented data.

Higher entropy indicates a more even distribution of byte values.

Evidence X displays:

- Overall entropy
- Classification
- Highest-entropy region
- Lowest-entropy region
- Entropy profile graph
- Regional analysis

Example:

```text
OVERALL ENTROPY
7.869 / 8.000

CLASSIFICATION
VERY HIGH
```

### Regional Analysis

Rather than only calculating one value for the entire file, Evidence X divides evidence into blocks and calculates entropy for individual regions.

Each region includes:

```text
OFFSET
SIZE
ENTROPY
ASSESSMENT
ACTION
```

Possible assessments include:

```text
LOW
MODERATE
HIGH
VERY HIGH
```

### Entropy to Hex

Each entropy region includes:

```text
VIEW HEX
```

Selecting it opens the Hex Viewer directly at that region.

This allows investigators to move from statistical analysis to byte-level inspection.

---

# Investigation Summary

The Findings panel includes a concise Investigation Summary.

It may display information such as:

```text
Format integrity      VERIFIED
Metadata              PRESENT
Location              NONE
Entropy               VERY HIGH
Extension anomaly     NONE

0 WARNINGS
```

For mismatched evidence it may instead show:

```text
Format integrity      MISMATCH
Extension anomaly     DETECTED

1 WARNING
```

The summary intentionally avoids presenting a fake "malware score."

Evidence X reports observable forensic characteristics rather than claiming that a file is malicious based on limited indicators.

---

# Forensic Findings

Evidence X generates findings as analysis progresses.

Core findings may include:

```text
FILE IDENTIFIED
EXTENSION VERIFIED
INTEGRITY CAPTURED
```

Metadata analysis may add:

```text
EMBEDDED METADATA
XMP DETECTED
IMAGE CONTEXT
GPS METADATA PRESENT
```

Entropy analysis may add:

```text
HIGH ENTROPY
VERY HIGH ENTROPY
```

Extension mismatches generate:

```text
EXTENSION MISMATCH
```

Findings are designed to summarize observations rather than automatically label evidence as malicious.

---

# Report Export

Evidence X can export the investigation using:

```text
EXPORT REPORT
```

Two report formats are supported.

## PDF Report

The PDF report provides a structured forensic document containing available information such as:

- Report generation time
- Evidence filename
- Evidence path
- File size
- Claimed extension
- Detected format
- MIME type
- Binary signature
- Extension verification
- SHA-256
- SHA-1
- MD5
- Investigation Summary
- Filesystem metadata
- Image properties
- EXIF
- XMP
- Location information when available
- Entropy analysis
- Highest and lowest entropy regions
- Forensic findings
- Read-only forensic disclaimer

## TXT Report

A plain-text version is also available for technical workflows, terminals, simple archival, and systems where PDF output is unnecessary.

If Metadata or Entropy has not yet been manually opened when the user exports a report, Evidence X performs the required analysis before generating the report so the exported investigation is complete.

---

# Drag and Drop

Evidence X supports drag-and-drop evidence loading.

A local file can be dragged from the operating system directly into the application.

When accepted, the file is passed through the same investigation pipeline used by the normal file-selection workflow.

Only local files are accepted by the drag-and-drop handler.

---

# Read-Only Design

Evidence X is designed around read-only examination.

Analysis modules inspect evidence without intentionally rewriting the original file.

Operations include:

- Reading bytes
- Calculating hashes
- Extracting strings
- Reading metadata
- Calculating entropy
- Generating separate reports

The original evidence is not intentionally edited by these operations.

This design is important for forensic-style workflows where preserving evidence is a primary concern.

Evidence X is an educational and portfolio-oriented forensic analysis tool and is not a substitute for a validated forensic suite used under formal evidentiary procedures.

---

# Supported File Identification

Evidence X identifies supported formats through known binary signatures.

Support depends on the signatures implemented in the file-identification module.

Files with unknown signatures can still be investigated.

For an unknown file, Evidence X can continue to provide capabilities such as:

- File size
- Hashes
- Hex inspection
- String extraction
- Filesystem metadata
- Entropy analysis

The Overview will indicate that the format is unknown or unverified rather than pretending to know the file type.

This allows Evidence X to remain useful for arbitrary binary evidence.

---

# Technology Stack

Evidence X is built primarily with:

### Python

Core application language and forensic analysis logic.

### PySide6

Qt-based desktop graphical user interface.

### Pillow

Image parsing and supported EXIF/image metadata analysis.

### ReportLab

PDF forensic report generation.

### pytest

Automated testing of analysis and reporting components.

### Standard Library

Several forensic operations rely on Python's standard library, including functionality for:

- Hashing
- Binary file access
- Dataclasses
- Filesystem operations
- XML parsing
- Regular expressions
- Date/time handling

---

# Project Architecture

Evidence X separates forensic logic from the graphical interface.

A simplified project structure is:

```text
evidence-x/
│
├── src/
│   └── evidence_x/
│       │
│       ├── analysis/
│       │   ├── entropy_analyzer.py
│       │   ├── file_identity.py
│       │   ├── findings_analyzer.py
│       │   ├── hashing.py
│       │   ├── investigation_summary.py
│       │   ├── metadata_analyzer.py
│       │   └── strings_analyzer.py
│       │
│       ├── core/
│       │   └── investigator.py
│       │
│       ├── models/
│       │   ├── evidence.py
│       │   └── investigation.py
│       │
│       ├── reporting/
│       │   ├── __init__.py
│       │   └── report_generator.py
│       │
│       ├── ui/
│       │   ├── main_window.py
│       │   │
│       │   └── widgets/
│       │       ├── entropy_view.py
│       │       ├── evidence_card.py
│       │       ├── finding_card.py
│       │       ├── hash_row.py
│       │       ├── hex_view.py
│       │       ├── metadata_view.py
│       │       └── strings_view.py
│       │
│       └── main.py
│
├── tests/
│   ├── test_entropy_analyzer.py
│   ├── test_evidence.py
│   ├── test_file_identity.py
│   ├── test_findings_analyzer.py
│   ├── test_hashing.py
│   ├── test_hex_viewer.py
│   ├── test_investigation_summary.py
│   ├── test_investigator.py
│   ├── test_metadata_analyzer.py
│   ├── test_report_generator.py
│   └── test_strings_analyzer.py
│
├── pyproject.toml
└── README.md
```

The separation makes it possible to test forensic logic independently from the GUI.

---

# Installation

## Requirements

Recommended:

```text
Python 3.13+
```

A virtual environment is strongly recommended.

## 1. Clone the repository

```bash
git clone https://github.com/vidhipatel2327/evidence-x.git
```

Move into the project:

```bash
cd evidence-x
```

## 2. Create a virtual environment

macOS/Linux:

```bash
python3 -m venv .venv
```

Activate it:

```bash
source .venv/bin/activate
```

Windows PowerShell:

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

## 3. Install the project

Because Evidence X uses a `src` project layout, installing the project in editable mode is recommended:

```bash
python -m pip install --upgrade pip
python -m pip install -e .
```

This installs Evidence X and its declared dependencies from `pyproject.toml`.

---

# Running Evidence X

After installation, launch the application using the project's configured entry point if available:

```bash
evidence-x
```

During development, Evidence X can also be launched from the repository with:

```bash
PYTHONPATH=src python -m evidence_x.main
```

On Windows PowerShell, the equivalent development command is:

```powershell
$env:PYTHONPATH="src"
python -m evidence_x.main
```

The graphical Evidence X workspace should open.

---

# Running the Tests

Evidence X includes an automated pytest suite covering major analysis and reporting components.

Install development/test dependencies if needed and run:

```bash
python -m pytest
```

At the completion of the current development version, the project contains:

```text
33 passing tests
```

Tests cover areas including:

- Evidence modeling
- File identification
- Cryptographic hashing
- Investigation orchestration
- Hex-viewer behavior
- String extraction
- Metadata extraction
- XMP parsing
- Entropy analysis
- Findings generation
- Investigation summaries
- TXT report generation
- PDF report generation

A successful test run should complete without failures.

---

# Example Investigation

Consider a file named:

```text
suspicious.txt
```

Suppose the first bytes are:

```text
FF D8 FF
```

Evidence X recognizes this as a JPEG signature.

The investigation may display:

```text
FILE IDENTITY

Filename       suspicious.txt
Extension      .txt
Size           20.90 MB
```

while Format Verification displays:

```text
Detected       JPEG Image
MIME           image/jpeg
Signature      FF D8 FF
Status         MISMATCH
```

The Findings panel then reports:

```text
EXTENSION MISMATCH

File claims .txt, but its contents identify as JPEG Image.
```

The investigator can continue examining:

- Raw bytes
- Extracted strings
- Metadata
- XMP
- Entropy
- Hashes

and export the investigation afterward.

This is a good example of why Evidence X does not rely solely on filenames.

---

# Understanding Entropy

Entropy is useful, but it must be interpreted carefully.

Very high entropy may appear in:

- Compressed images
- ZIP archives
- Compressed executables
- Encrypted data
- Already-compressed media
- Densely encoded binary formats

Therefore:

```text
VERY HIGH ENTROPY
```

does **not** mean:

```text
MALWARE
```

Evidence X intentionally communicates this distinction in both the interface and exported report.

Entropy is an investigative signal, not a verdict.

---

# Security and Forensic Considerations

Evidence X is designed to inspect files, not execute them.

Users should still handle unknown evidence carefully.

Recommended practices include:

- Do not manually execute suspicious evidence.
- Use isolated analysis environments when working with genuinely untrusted files.
- Treat filenames and extensions as untrusted labels.
- Record hashes before and after evidence transfers when integrity matters.
- Interpret metadata in context.
- Remember that metadata can be edited or removed.
- Remember that hashes establish byte-level identity, not whether a file is safe.
- Remember that entropy is statistical information, not malware detection.

Evidence X does not claim to determine whether a file is malicious.

---

# Current Limitations

Evidence X is intentionally focused.

Current limitations include:

- It is not an antivirus engine.
- It does not execute or sandbox evidence.
- It does not perform behavioral malware analysis.
- It does not automatically reverse-engineer executables.
- It does not query external threat-intelligence services.
- File-signature recognition is limited to formats implemented by the project.
- Metadata availability depends on the evidence format and what information is embedded.
- High entropy alone cannot determine whether data is encrypted, compressed, packed, or malicious.
- Read-only application behavior does not by itself provide the formal guarantees of a hardware forensic write blocker.
- The project is not intended to replace validated commercial or law-enforcement forensic software.

These limitations are deliberate. Evidence X focuses on transparent local file intelligence rather than pretending to provide capabilities it does not have.

---

# Design Philosophy

Evidence X intentionally uses a restrained interface.

The application avoids excessive animations, gradients, bright colors, or decorative visual elements that could distract from forensic information.

The visual hierarchy uses color primarily to communicate meaning:

- **Teal** — verified states, successful analysis, navigation, and actions
- **Amber** — warnings and anomalies
- **White / light gray** — primary evidence information
- **Muted gray** — secondary information
- **Dark surfaces** — investigation workspace

The goal is not to make the interface visually loud.

The goal is to make important evidence easy to notice.

---

# Future Possibilities

Evidence X is currently feature-complete for its intended portfolio scope.

Possible future research or development directions could include:

- Additional file signatures
- Additional metadata formats
- PE executable structure inspection
- ELF binary structure inspection
- Archive inspection
- Embedded-file detection
- Hash-set comparison
- YARA integration
- Optional threat-intelligence integrations
- Case management
- Evidence collections
- Report customization
- Additional report branding
- Cross-platform packaging

These are potential extensions rather than requirements for the current application.

---

# Development

Evidence X was developed incrementally, with major capabilities separated into individual modules and commits.

The project emphasizes:

- Clear separation between UI and analysis logic
- Read-only evidence handling
- Testable forensic components
- Reusable analysis modules
- Transparent findings
- No unsupported malware claims
- Practical navigation between different representations of the same evidence
- A professional desktop workflow

The Git history documents the progression from the initial application shell through the forensic workspace, file identification, Hex Viewer, Strings analysis, Metadata, Entropy, findings intelligence, and report generation.

---

# License

This project is intended for educational, portfolio, research, and defensive file-analysis purposes.

If a formal open-source license is added to the repository, the terms of that license will govern redistribution and modification.

---

## Final Note

Evidence X is built around one principle:

> **Inspect what the file actually contains, not only what its filename claims it contains.**

The application combines binary signatures, cryptographic fingerprints, byte inspection, readable strings, metadata, entropy, and structured findings into a single read-only investigation workflow.