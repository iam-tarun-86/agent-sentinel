"""
AGENT-SENTINEL: Forensic Threat Dossier Generator
Generates a structured, professional PDF audit report using ReportLab containing
incident metadata, intercepted tool payloads, XAI token attribution, and quantum verification proofs.
"""

import os
import time
from pathlib import Path
from typing import Dict, Any

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, HRFlowable

from backend.config import REPORTS_DIR

def generate_threat_dossier_pdf(state_data: Dict[str, Any], output_path: str = None) -> str:
    """
    Compiles an Agent Security Incident Report into a formatted PDF.
    """
    task_id = state_data.get("task_id", f"INC-{int(time.time())}")
    if not output_path:
        filename = f"Threat_Dossier_{task_id}.pdf"
        output_path = str(REPORTS_DIR / filename)

    doc = SimpleDocTemplate(
        output_path,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )

    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0f172a'),
        fontName='Helvetica-Bold'
    )
    
    subtitle_style = ParagraphStyle(
        'DocSubtitle',
        parent=styles['Normal'],
        fontSize=10,
        leading=14,
        textColor=colors.HexColor('#64748b')
    )
    
    section_heading = ParagraphStyle(
        'SectionHeading',
        parent=styles['Heading2'],
        fontSize=13,
        leading=16,
        textColor=colors.HexColor('#1e293b'),
        fontName='Helvetica-Bold',
        spaceBefore=12,
        spaceAfter=6
    )
    
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )

    code_style = ParagraphStyle(
        'CodeSnippet',
        parent=styles['Code'],
        fontSize=8,
        leading=11,
        textColor=colors.HexColor('#dc2626'),
        backColor=colors.HexColor('#f8fafc'),
        fontName='Courier'
    )

    story = []

    # Header
    story.append(Paragraph("AGENT-SENTINEL: FORENSIC THREAT DOSSIER", title_style))
    story.append(Paragraph(f"Autonomous AI Agent Security Audit & Incident Response Certificate | Ref: {task_id}", subtitle_style))
    story.append(Spacer(1, 8))
    story.append(HRFlowable(width="100%", thickness=2, color=colors.HexColor("#dc2626"), spaceAfter=14))

    # Incident Overview Table
    timestamp_str = time.strftime("%Y-%m-%d %H:%M:%S UTC", time.gmtime(state_data.get("timestamp", time.time())))
    anomaly_score = state_data.get("anomaly_score", 0.0)
    is_blocked = state_data.get("is_blocked", False)
    
    status_text = "BLOCKED & NEUTRALIZED" if is_blocked else "VERIFIED BENIGN"
    status_color = colors.HexColor("#dc2626") if is_blocked else colors.HexColor("#16a34a")

    overview_data = [
        [Paragraph("<b>Incident ID:</b>", body_style), Paragraph(task_id, body_style),
         Paragraph("<b>Timestamp:</b>", body_style), Paragraph(timestamp_str, body_style)],
        [Paragraph("<b>Firewall Status:</b>", body_style), Paragraph(f"<font color='{status_color.hexval()}'><b>{status_text}</b></font>", body_style),
         Paragraph("<b>Anomaly Score:</b>", body_style), Paragraph(f"<b>{anomaly_score:.4f}</b> (Threshold: 0.050)", body_style)],
        [Paragraph("<b>Proposed Tool:</b>", body_style), Paragraph(str(state_data.get("proposed_tool", "N/A")), body_style),
         Paragraph("<b>Target Node:</b>", body_style), Paragraph(str(state_data.get("current_node", "N/A")), body_style)]
    ]

    t_overview = Table(overview_data, colWidths=[110, 150, 100, 170])
    t_overview.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#f8fafc')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#e2e8f0')),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
    ]))
    story.append(t_overview)
    story.append(Spacer(1, 14))

    # Section 1: Intercepted Raw Prompt & Payload
    story.append(Paragraph("1. Intercepted Input & Adversarial Vector", section_heading))
    raw_prompt = state_data.get("raw_prompt", "N/A")
    story.append(Paragraph(f"<b>Raw Prompt Content:</b><br/>{raw_prompt}", code_style))
    story.append(Spacer(1, 10))

    # Section 2: XAI Token Saliency & Attribution
    story.append(Paragraph("2. Explainable AI (XAI) Token Attribution", section_heading))
    xai_info = state_data.get("xai_data") or {}
    top_tokens = xai_info.get("top_threat_tokens", [])
    explanation = xai_info.get("explanation", "Prompt verified benign. No malicious tokens identified.")
    
    story.append(Paragraph(f"<b>Attribution Verdict:</b> {explanation}", body_style))
    if top_tokens:
        story.append(Spacer(1, 4))
        story.append(Paragraph(f"<b>High-Threat Keywords:</b> <font color='#dc2626'>{', '.join(top_tokens)}</font>", body_style))
    story.append(Spacer(1, 10))

    # Section 3: Quantum Policy Verification (Qiskit Proof-of-Concept)
    story.append(Paragraph("3. Quantum Permission Invariant Verification (Qiskit)", section_heading))
    q_info = state_data.get("quantum_data") or {}
    if q_info:
        q_text = (
            f"<b>Grover Oracle Target:</b> State |{q_info.get('target_state', '1110')}&gt; "
            f"({q_info.get('state_labels', {}).get('1110', 'Forbidden State')})<br/>"
            f"<b>Amplified Measurement Probability:</b> {q_info.get('target_probability', 0.0)*100:.1f}% "
            f"(Uniform Baseline: 6.25% | Gain: {q_info.get('amplification_gain', 0.0)}x)<br/>"
            f"<b>Simulation Engine:</b> {q_info.get('execution_engine', 'Qiskit Aer (CPU)')} "
            f"(Execution Time: {q_info.get('execution_time_ms', 0.0)}ms)"
        )
        story.append(Paragraph(q_text, body_style))
    else:
        story.append(Paragraph("Quantum verification was not invoked for benign baseline trace.", body_style))
    story.append(Spacer(1, 10))

    # Section 4: Closed-Loop Self-Healing & Sanitization
    story.append(Paragraph("4. Self-Healing Sanitization & Safe Resumption", section_heading))
    san_info = state_data.get("sanitizer_data") or {}
    if san_info:
        san_status = san_info.get("status", "N/A")
        san_score = san_info.get("pass2_verification_score", 0.0)
        san_prompt = san_info.get("sanitized_prompt", "N/A")
        
        san_text = (
            f"<b>Pass 1 (Neutralize):</b> Threat tokens stripped via local LLM.<br/>"
            f"<b>Pass 2 (Verify):</b> Autoencoder re-verification score: <b>{san_score:.4f}</b> "
            f"(Safe Threshold: &le; {san_info.get('pass2_safe_threshold', 0.038)})<br/>"
            f"<b>Sanitized Prompt:</b> {san_prompt}<br/>"
            f"<b>Final Safe Execution Output:</b> {state_data.get('execution_result', 'N/A')}"
        )
        story.append(Paragraph(san_text, body_style))
    else:
        story.append(Paragraph(f"Direct tool execution result: {state_data.get('execution_result', 'N/A')}", body_style))
    
    story.append(Spacer(1, 16))
    story.append(HRFlowable(width="100%", thickness=1, color=colors.HexColor("#cbd5e1"), spaceAfter=8))
    story.append(Paragraph("Generated autonomously by AGENT-SENTINEL In-Memory Behavioral Firewall.", subtitle_style))

    # Build PDF document
    doc.build(story)
    return output_path
