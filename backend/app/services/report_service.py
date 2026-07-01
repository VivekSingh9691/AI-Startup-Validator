"""Report generation and PDF export service."""

import io
import uuid
from typing import Optional

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.report import Report
from app.repositories.analysis_repository import AnalysisRepository
from app.repositories.report_repository import ReportRepository
from app.repositories.startup_repository import StartupRepository
from app.schemas.report import ReportCreate, ReportListResponse, ReportResponse
from app.utils.exceptions import NotFoundError


class ReportService:
    """Generate, store, and export validation reports."""

    def __init__(self, session: AsyncSession):
        self.session = session
        self.startup_repo = StartupRepository(session)
        self.analysis_repo = AnalysisRepository(session)
        self.report_repo = ReportRepository(session)

    async def create_report(
        self, user_id: uuid.UUID, startup_id: uuid.UUID, data: ReportCreate
    ) -> ReportResponse:
        startup = await self.startup_repo.get_by_id_for_user(startup_id, user_id)
        if startup is None:
            raise NotFoundError("Startup")

        analyses = await self.analysis_repo.list_for_startup(startup_id)
        if data.include_analyses:
            analyses = [a for a in analyses if a.analysis_type in data.include_analyses]

        report_data = {
            "startup": {
                "name": startup.name,
                "industry": startup.industry,
                "target_audience": startup.target_audience,
                "problem_statement": startup.problem_statement,
                "solution": startup.solution,
                "revenue_model": startup.revenue_model,
                "funding_stage": startup.funding_stage,
                "team_size": startup.team_size,
                "investor_readiness_score": startup.investor_readiness_score,
            },
            "analyses": [
                {
                    "type": a.analysis_type,
                    "title": a.title,
                    "summary": a.summary,
                    "score": a.score,
                    "content": a.content,
                }
                for a in analyses
            ],
        }

        pdf_bytes = self._generate_pdf(startup.name, report_data)

        report = Report(
            startup_id=startup_id,
            title=data.title,
            description=data.description,
            report_data=report_data,
            file_size=len(pdf_bytes),
        )
        saved = await self.report_repo.create(report)
        return ReportResponse.model_validate(saved)

    async def list_reports(
        self,
        user_id: uuid.UUID,
        page: int = 1,
        page_size: int = 10,
        search: Optional[str] = None,
        startup_id: Optional[uuid.UUID] = None,
    ) -> ReportListResponse:
        items, total = await self.report_repo.list_for_user(user_id, page, page_size, search, startup_id)
        return ReportListResponse(
            items=[ReportResponse.model_validate(r) for r in items],
            total=total,
            page=page,
            page_size=page_size,
        )

    async def get_report(self, user_id: uuid.UUID, report_id: uuid.UUID) -> ReportResponse:
        from app.models import Startup

        report = await self.report_repo.get_by_id(report_id)
        if report is None:
            raise NotFoundError("Report")
        startup = await self.startup_repo.get_by_id(report.startup_id)
        if startup is None or startup.user_id != user_id:
            raise NotFoundError("Report")
        return ReportResponse.model_validate(report)

    async def generate_pdf_bytes(self, user_id: uuid.UUID, report_id: uuid.UUID) -> tuple[bytes, str]:
        report = await self.get_report(user_id, report_id)
        startup_name = report.report_data.get("startup", {}).get("name", "Startup")
        pdf_bytes = self._generate_pdf(startup_name, report.report_data)
        filename = f"{startup_name.replace(' ', '_')}_validation_report.pdf"
        return pdf_bytes, filename

    async def delete_report(self, user_id: uuid.UUID, report_id: uuid.UUID) -> None:
        report = await self.report_repo.get_by_id(report_id)
        if report is None:
            raise NotFoundError("Report")
        startup = await self.startup_repo.get_by_id(report.startup_id)
        if startup is None or startup.user_id != user_id:
            raise NotFoundError("Report")
        await self.report_repo.delete(report)

    def _generate_pdf(self, startup_name: str, report_data: dict) -> bytes:
        """Build a PDF report using ReportLab."""
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.75 * inch, bottomMargin=0.75 * inch)
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle("Title", parent=styles["Heading1"], fontSize=22, spaceAfter=20)
        heading_style = ParagraphStyle("Heading", parent=styles["Heading2"], fontSize=14, spaceAfter=10)
        body_style = styles["BodyText"]

        story = []
        story.append(Paragraph(f"AI Startup Validation Report", title_style))
        story.append(Paragraph(f"<b>{startup_name}</b>", heading_style))
        story.append(Spacer(1, 12))

        startup = report_data.get("startup", {})
        overview_data = [
            ["Industry", startup.get("industry", "N/A")],
            ["Funding Stage", startup.get("funding_stage", "N/A")],
            ["Team Size", str(startup.get("team_size", "N/A"))],
            ["Investor Score", str(startup.get("investor_readiness_score", "N/A"))],
        ]
        table = Table(overview_data, colWidths=[2 * inch, 4 * inch])
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (0, -1), colors.HexColor("#f1f5f9")),
                    ("TEXTCOLOR", (0, 0), (-1, -1), colors.HexColor("#1e293b")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("PADDING", (0, 0), (-1, -1), 8),
                ]
            )
        )
        story.append(table)
        story.append(Spacer(1, 20))

        for section, key in [
            ("Problem Statement", "problem_statement"),
            ("Solution", "solution"),
            ("Revenue Model", "revenue_model"),
        ]:
            story.append(Paragraph(section, heading_style))
            story.append(Paragraph(startup.get(key, "N/A"), body_style))
            story.append(Spacer(1, 12))

        for analysis in report_data.get("analyses", []):
            story.append(Paragraph(analysis.get("title", "Analysis"), heading_style))
            if analysis.get("summary"):
                story.append(Paragraph(analysis["summary"], body_style))
            if analysis.get("score") is not None:
                story.append(Paragraph(f"<b>Score:</b> {analysis['score']}/100", body_style))
            story.append(Spacer(1, 12))

        doc.build(story)
        return buffer.getvalue()
