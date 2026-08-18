"""Tenant-safe unified global search service."""

from typing import List, Dict, Any
from sqlalchemy.orm import Session
from sqlalchemy import or_

from app.models.employee import Employee
from app.models.task import Task
from app.models.document import Document
from app.models.connector import ConnectorConnection
from app.models.insight import Insight


class GlobalSearchService:
    """Unified global search across authorized organization resources."""

    @classmethod
    def search_tenant_resources(
        cls,
        db: Session,
        organization_id: str,
        query: str,
        limit: int = 20,
    ) -> List[Dict[str, Any]]:
        """Search across all tenant-scoped resources, strictly excluding cross-tenant data."""
        if not query or not query.strip():
            return []

        q = f"%{query.strip()}%"
        results: List[Dict[str, Any]] = []

        # 1. AI Employees
        employees = (
            db.query(Employee)
            .filter(
                Employee.organization_id == organization_id,
                or_(
                    Employee.name.ilike(q),
                    Employee.role.ilike(q),
                    Employee.responsibilities.ilike(q),
                ),
            )
            .limit(limit)
            .all()
        )
        for emp in employees:
            results.append({
                "type": "EMPLOYEE",
                "id": emp.id,
                "title": emp.name,
                "subtitle": emp.role,
                "description": emp.responsibilities[:120] + "..." if len(emp.responsibilities or "") > 120 else emp.responsibilities,
                "url": f"/employees?id={emp.id}",
                "status": emp.status,
            })

        # 2. Tasks
        tasks = (
            db.query(Task)
            .filter(
                Task.organization_id == organization_id,
                or_(
                    Task.title.ilike(q),
                    Task.description.ilike(q),
                ),
            )
            .limit(limit)
            .all()
        )
        for t in tasks:
            results.append({
                "type": "TASK",
                "id": t.id,
                "title": t.title,
                "subtitle": f"Status: {t.status}",
                "description": t.description[:120] + "..." if len(t.description or "") > 120 else t.description,
                "url": f"/tasks?id={t.id}",
                "status": t.status,
            })

        # 3. Documents & Knowledge
        documents = (
            db.query(Document)
            .filter(
                Document.organization_id == organization_id,
                or_(
                    Document.original_filename.ilike(q),
                    Document.mime_type.ilike(q),
                ),
            )
            .limit(limit)
            .all()
        )
        for doc in documents:
            results.append({
                "type": "DOCUMENT",
                "id": doc.id,
                "title": doc.original_filename,
                "subtitle": f"Format: {doc.mime_type}",
                "description": f"Uploaded knowledge document ({doc.mime_type})",
                "url": f"/knowledge?id={doc.id}",
                "status": doc.status,
            })

        # 4. Connectors
        connectors = (
            db.query(ConnectorConnection)
            .filter(
                ConnectorConnection.organization_id == organization_id,
                or_(
                    ConnectorConnection.display_name.ilike(q),
                    ConnectorConnection.connector_type.ilike(q),
                ),
            )
            .limit(limit)
            .all()
        )
        for c in connectors:
            results.append({
                "type": "CONNECTOR",
                "id": c.id,
                "title": c.display_name or c.connector_type,
                "subtitle": f"Type: {c.connector_type}",
                "description": f"Status: {c.status} (Health: {c.health_status})",
                "url": f"/connectors?id={c.id}",
                "status": c.status,
            })

        # 5. Organizational Insights
        insights = (
            db.query(Insight)
            .filter(
                Insight.organization_id == organization_id,
                or_(
                    Insight.title.ilike(q),
                    Insight.description.ilike(q),
                ),
            )
            .limit(limit)
            .all()
        )
        for ins in insights:
            results.append({
                "type": "INSIGHT",
                "id": ins.id,
                "title": ins.title,
                "subtitle": f"Severity: {ins.severity}",
                "description": ins.description[:120] + "..." if len(ins.description or "") > 120 else ins.description,
                "url": f"/analytics?insight={ins.id}",
                "status": ins.status,
            })

        return results[:limit]
