from datetime import datetime
from pathlib import Path

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import (
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)

from evidence_x.analysis.entropy_analyzer import EntropyResult
from evidence_x.analysis.findings_analyzer import ForensicFinding
from evidence_x.analysis.investigation_summary import (
    InvestigationSummary,
)
from evidence_x.analysis.metadata_analyzer import MetadataResult
from evidence_x.models.investigation import InvestigationResult


def export_txt_report(
    output_path: str | Path,
    investigation: InvestigationResult,
    metadata: MetadataResult | None,
    entropy: EntropyResult | None,
    findings: tuple[ForensicFinding, ...],
    summary: InvestigationSummary,
) -> Path:
    """Export a plain-text forensic investigation report."""

    output = Path(output_path)
    generated = datetime.now()

    lines = [
        "EVIDENCE X",
        "FILE INTELLIGENCE LABORATORY",
        "=" * 72,
        "",
        "FORENSIC INVESTIGATION REPORT",
        "",
        f"Generated: {generated:%Y-%m-%d %H:%M:%S}",
        "Mode: Read-only forensic examination",
        "",
        "EVIDENCE",
        "-" * 72,
        f"Filename: {investigation.evidence.name}",
        f"Path: {investigation.evidence.path}",
        f"Size: {_format_size(investigation.evidence.size_bytes)}",
        f"Claimed extension: {investigation.evidence.extension or 'None'}",
        f"Detected format: {investigation.identity.format_name}",
        f"MIME type: {investigation.identity.mime_type}",
        f"Binary signature: {investigation.identity.signature_hex}",
        f"Extension verification: {_extension_status(investigation)}",
        "",
        "CRYPTOGRAPHIC FINGERPRINTS",
        "-" * 72,
        f"SHA-256: {investigation.hashes.sha256}",
        f"SHA-1:   {investigation.hashes.sha1}",
        f"MD5:     {investigation.hashes.md5}",
        "",
        "INVESTIGATION SUMMARY",
        "-" * 72,
        f"Format integrity: {summary.format_integrity}",
        f"Embedded metadata: {summary.embedded_metadata}",
        f"Location data: {summary.location_data}",
        f"Entropy: {summary.entropy}",
        f"Extension anomaly: {summary.extension_anomaly}",
        f"Warnings: {summary.warning_count}",
        "",
    ]

    if metadata is not None:
        lines.extend(_metadata_text(metadata))

    if entropy is not None:
        lines.extend(_entropy_text(entropy))

    lines.extend(
        [
            "FORENSIC FINDINGS",
            "-" * 72,
        ]
    )

    if findings:
        for finding in findings:
            lines.append(f"{finding.title}")
            lines.append(f"  {finding.description}")
            lines.append("")
    else:
        lines.append("No findings were recorded.")
        lines.append("")

    lines.extend(
        [
            "FORENSIC NOTE",
            "-" * 72,
            (
                "Evidence X performs read-only analysis. Entropy, metadata, "
                "file signatures, and other indicators must be interpreted "
                "in context and do not independently establish malicious intent."
            ),
            "",
            "END OF REPORT",
        ]
    )

    output.write_text(
        "\n".join(lines),
        encoding="utf-8",
    )

    return output


def export_pdf_report(
    output_path: str | Path,
    investigation: InvestigationResult,
    metadata: MetadataResult | None,
    entropy: EntropyResult | None,
    findings: tuple[ForensicFinding, ...],
    summary: InvestigationSummary,
) -> Path:
    """Export a professional PDF forensic investigation report."""

    output = Path(output_path)

    document = SimpleDocTemplate(
        str(output),
        pagesize=letter,
        rightMargin=0.65 * inch,
        leftMargin=0.65 * inch,
        topMargin=0.65 * inch,
        bottomMargin=0.65 * inch,
        title="Evidence X Forensic Investigation Report",
        author="Evidence X",
    )

    styles = getSampleStyleSheet()

    title_style = ParagraphStyle(
        "EvidenceXTitle",
        parent=styles["Title"],
        alignment=TA_CENTER,
        fontSize=20,
        leading=24,
        spaceAfter=4,
    )

    subtitle_style = ParagraphStyle(
        "EvidenceXSubtitle",
        parent=styles["Normal"],
        alignment=TA_CENTER,
        fontSize=8,
        textColor=colors.HexColor("#555555"),
        spaceAfter=18,
    )

    heading_style = ParagraphStyle(
        "EvidenceXHeading",
        parent=styles["Heading2"],
        fontSize=11,
        leading=14,
        spaceBefore=10,
        spaceAfter=6,
    )

    normal_style = ParagraphStyle(
        "EvidenceXNormal",
        parent=styles["Normal"],
        fontSize=8.5,
        leading=12,
    )

    finding_style = ParagraphStyle(
        "EvidenceXFinding",
        parent=normal_style,
        leftIndent=8,
        spaceAfter=7,
    )

    story = [
        Paragraph("EVIDENCE X", title_style),
        Paragraph(
            "FILE INTELLIGENCE LABORATORY · READ-ONLY FORENSICS",
            subtitle_style,
        ),
        Paragraph("Forensic Investigation Report", heading_style),
    ]

    generated = datetime.now()

    story.append(
        _make_table(
            [
                ("Generated", f"{generated:%Y-%m-%d %H:%M:%S}"),
                ("Filename", investigation.evidence.name),
                ("Path", str(investigation.evidence.path)),
                ("Size", _format_size(investigation.evidence.size_bytes)),
                (
                    "Claimed extension",
                    investigation.evidence.extension or "None",
                ),
                ("Detected format", investigation.identity.format_name),
                ("MIME type", investigation.identity.mime_type),
                ("Signature", investigation.identity.signature_hex),
                (
                    "Extension verification",
                    _extension_status(investigation),
                ),
            ]
        )
    )

    story.extend(
        [
            Paragraph("Cryptographic Fingerprints", heading_style),
            _make_table(
                [
                    ("SHA-256", investigation.hashes.sha256),
                    ("SHA-1", investigation.hashes.sha1),
                    ("MD5", investigation.hashes.md5),
                ]
            ),
            Paragraph("Investigation Summary", heading_style),
            _make_table(
                [
                    ("Format integrity", summary.format_integrity),
                    ("Embedded metadata", summary.embedded_metadata),
                    ("Location data", summary.location_data),
                    ("Entropy", summary.entropy),
                    ("Extension anomaly", summary.extension_anomaly),
                    ("Warnings", str(summary.warning_count)),
                ]
            ),
        ]
    )

    if metadata is not None:
        story.append(
            Paragraph(
                "Metadata Analysis",
                heading_style,
            )
        )

        metadata_rows = [
            (
                "Created",
                f"{metadata.filesystem.created:%Y-%m-%d %H:%M:%S}",
            ),
            (
                "Modified",
                f"{metadata.filesystem.modified:%Y-%m-%d %H:%M:%S}",
            ),
            (
                "Accessed",
                f"{metadata.filesystem.accessed:%Y-%m-%d %H:%M:%S}",
            ),
        ]

        if metadata.image is not None:
            metadata_rows.extend(
                [
                    ("Image format", metadata.image.format_name),
                    (
                        "Dimensions",
                        f"{metadata.image.width} x {metadata.image.height}",
                    ),
                    ("Color mode", metadata.image.mode),
                ]
            )

        story.append(
            _make_table(metadata_rows)
        )

        if metadata.exif:
            story.append(
                Paragraph(
                    "EXIF",
                    heading_style,
                )
            )
            story.append(
                _make_table(
                    [
                        (entry.name, entry.value)
                        for entry in metadata.exif
                    ]
                )
            )

        if metadata.xmp:
            story.append(
                Paragraph(
                    "XMP",
                    heading_style,
                )
            )
            story.append(
                _make_table(
                    [
                        (entry.name, entry.value)
                        for entry in metadata.xmp
                    ]
                )
            )

        if (
            metadata.gps is not None
            and metadata.gps.latitude is not None
            and metadata.gps.longitude is not None
        ):
            story.append(
                Paragraph(
                    "Location Intelligence",
                    heading_style,
                )
            )
            story.append(
                _make_table(
                    [
                        (
                            "Latitude",
                            f"{metadata.gps.latitude:.6f}",
                        ),
                        (
                            "Longitude",
                            f"{metadata.gps.longitude:.6f}",
                        ),
                    ]
                )
            )

    if entropy is not None:
        story.extend(
            [
                Paragraph(
                    "Entropy Analysis",
                    heading_style,
                ),
                _make_table(
                    [
                        (
                            "Overall entropy",
                            f"{entropy.overall_entropy:.3f} / 8.000",
                        ),
                        (
                            "Classification",
                            entropy.classification,
                        ),
                        (
                            "Block size",
                            _format_size(entropy.block_size),
                        ),
                        (
                            "Regions analyzed",
                            str(len(entropy.regions)),
                        ),
                        (
                            "Highest region",
                            _region_text(entropy.highest_region),
                        ),
                        (
                            "Lowest region",
                            _region_text(entropy.lowest_region),
                        ),
                    ]
                ),
            ]
        )

    story.append(
        Paragraph(
            "Forensic Findings",
            heading_style,
        )
    )

    if findings:
        for finding in findings:
            story.append(
                Paragraph(
                    f"<b>{_escape(finding.title)}</b><br/>"
                    f"{_escape(finding.description)}",
                    finding_style,
                )
            )
    else:
        story.append(
            Paragraph(
                "No findings were recorded.",
                normal_style,
            )
        )

    story.extend(
        [
            Spacer(1, 12),
            Paragraph(
                "<b>Forensic Note</b>",
                heading_style,
            ),
            Paragraph(
                (
                    "Evidence X performs read-only analysis. Entropy, metadata, "
                    "file signatures, and other indicators must be interpreted "
                    "in context and do not independently establish malicious intent."
                ),
                normal_style,
            ),
        ]
    )

    document.build(story)

    return output


def _metadata_text(
    metadata: MetadataResult,
) -> list[str]:
    lines = [
        "METADATA ANALYSIS",
        "-" * 72,
        (
            "Created: "
            f"{metadata.filesystem.created:%Y-%m-%d %H:%M:%S}"
        ),
        (
            "Modified: "
            f"{metadata.filesystem.modified:%Y-%m-%d %H:%M:%S}"
        ),
        (
            "Accessed: "
            f"{metadata.filesystem.accessed:%Y-%m-%d %H:%M:%S}"
        ),
    ]

    if metadata.image is not None:
        lines.extend(
            [
                f"Image format: {metadata.image.format_name}",
                (
                    "Dimensions: "
                    f"{metadata.image.width} x {metadata.image.height}"
                ),
                f"Color mode: {metadata.image.mode}",
            ]
        )

    if metadata.exif:
        lines.append("")
        lines.append("EXIF:")

        for entry in metadata.exif:
            lines.append(
                f"  {entry.name}: {entry.value}"
            )

    if metadata.xmp:
        lines.append("")
        lines.append("XMP:")

        for entry in metadata.xmp:
            lines.append(
                f"  {entry.name}: {entry.value}"
            )

    if (
        metadata.gps is not None
        and metadata.gps.latitude is not None
        and metadata.gps.longitude is not None
    ):
        lines.extend(
            [
                "",
                "LOCATION:",
                (
                    "  Latitude: "
                    f"{metadata.gps.latitude:.6f}"
                ),
                (
                    "  Longitude: "
                    f"{metadata.gps.longitude:.6f}"
                ),
            ]
        )

    lines.append("")

    return lines


def _entropy_text(
    entropy: EntropyResult,
) -> list[str]:
    return [
        "ENTROPY ANALYSIS",
        "-" * 72,
        (
            "Overall entropy: "
            f"{entropy.overall_entropy:.3f} / 8.000"
        ),
        f"Classification: {entropy.classification}",
        f"Block size: {_format_size(entropy.block_size)}",
        f"Regions analyzed: {len(entropy.regions)}",
        (
            "Highest region: "
            f"{_region_text(entropy.highest_region)}"
        ),
        (
            "Lowest region: "
            f"{_region_text(entropy.lowest_region)}"
        ),
        "",
    ]


def _make_table(
    rows: list[tuple[str, str]],
) -> Table:
    data = []

    for name, value in rows:
        data.append(
            [
                Paragraph(
                    f"<b>{_escape(str(name))}</b>"
                ),
                Paragraph(
                    _escape(str(value))
                ),
            ]
        )

    table = Table(
        data,
        colWidths=[
            1.55 * inch,
            5.0 * inch,
        ],
        hAlign="LEFT",
    )

    table.setStyle(
        TableStyle(
            [
                (
                    "VALIGN",
                    (0, 0),
                    (-1, -1),
                    "TOP",
                ),
                (
                    "GRID",
                    (0, 0),
                    (-1, -1),
                    0.35,
                    colors.HexColor("#D8D8D8"),
                ),
                (
                    "BACKGROUND",
                    (0, 0),
                    (0, -1),
                    colors.HexColor("#F2F2F2"),
                ),
                (
                    "LEFTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "RIGHTPADDING",
                    (0, 0),
                    (-1, -1),
                    6,
                ),
                (
                    "TOPPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
                (
                    "BOTTOMPADDING",
                    (0, 0),
                    (-1, -1),
                    5,
                ),
            ]
        )
    )

    return table


def _extension_status(
    investigation: InvestigationResult,
) -> str:
    if investigation.extension_match is True:
        return "VERIFIED"

    if investigation.extension_match is False:
        return "MISMATCH"

    return "UNVERIFIED"


def _region_text(region) -> str:
    if region is None:
        return "None"

    return (
        f"{region.entropy:.3f} "
        f"at 0x{region.offset:08X}"
    )


def _format_size(size_bytes: int) -> str:
    size = float(size_bytes)

    for unit in (
        "B",
        "KB",
        "MB",
        "GB",
        "TB",
    ):
        if size < 1024 or unit == "TB":
            return f"{size:.2f} {unit}"

        size /= 1024

    return f"{size_bytes} B"


def _escape(value: str) -> str:
    return (
        value.replace("&", "&amp;")
        .replace("<", "&lt;")
        .replace(">", "&gt;")
    )