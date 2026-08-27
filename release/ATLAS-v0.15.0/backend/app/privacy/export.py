"""Customer data portability export generator and credential exclusion engine."""

import json
import hashlib
from typing import Dict, Any, Optional
from datetime import datetime, timezone, timedelta
from sqlalchemy.orm import Session
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.user import User
from app.models.employee import Employee
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.document import Document
from app.models.memory import Memory
from app.models.task import Task
from app.models.privacy import DataExportRecord


class OrganizationDataExportService:
    """Generates structured, data-minimized portability archives for customer organizations."""

    @staticmethod
    def generate_portability_export(
        db: Session,
        organization_id: str,
        requested_by_user_id: Optional[str] = None,
    ) -> Dict[str, Any]:
        org = db.query(Organization).filter(Organization.id == organization_id).first()
        if not org:
            raise ValueError(f"Organization {organization_id} not found.")

        # 1. Memberships (Excluding all passwords and refresh tokens)
        memberships = db.query(Membership).filter(Membership.organization_id == organization_id).all()
        members_data = []
        for m in memberships:
            u = db.query(User).filter(User.id == m.user_id).first()
            if u:
                members_data.append({
                    "user_id": u.id,
                    "email": u.email,
                    "display_name": u.display_name,
                    "role": m.role,
                    "joined_at": m.created_at.isoformat() if m.created_at else None,
                })

        # 2. AI Employees
        employees = db.query(Employee).filter(Employee.organization_id == organization_id).all()
        employees_data = [
            {
                "id": e.id,
                "name": e.name,
                "role": e.role,
                "system_instructions": e.system_instructions,
                "created_at": e.created_at.isoformat() if e.created_at else None,
            }
            for e in employees
        ]

        # 3. Conversations & Messages
        conversations = db.query(Conversation).filter(Conversation.organization_id == organization_id).all()
        conv_data = []
        for c in conversations:
            messages = db.query(Message).filter(Message.conversation_id == c.id).order_by(Message.created_at.asc()).all()
            conv_data.append({
                "id": c.id,
                "employee_id": c.employee_id,
                "created_at": c.created_at.isoformat() if c.created_at else None,
                "messages": [
                    {
                        "role": m.role,
                        "content": m.content,
                        "created_at": m.created_at.isoformat() if m.created_at else None,
                    }
                    for m in messages
                ],
            })

        # 4. Documents Metadata (Excluding raw file blobs)
        documents = db.query(Document).filter(Document.organization_id == organization_id).all()
        docs_data = [
            {
                "id": d.id,
                "filename": d.filename,
                "file_type": d.file_type,
                "chunk_count": d.chunk_count,
                "created_at": d.created_at.isoformat() if d.created_at else None,
            }
            for d in documents
        ]

        # 5. Memories
        memories = db.query(Memory).filter(
            Memory.organization_id == organization_id,
            Memory.status == "ACTIVE",
        ).all()
        mem_data = [
            {
                "id": m.id,
                "employee_id": m.employee_id,
                "memory_type": m.memory_type,
                "content": m.content,
                "importance": m.importance,
                "created_at": m.created_at.isoformat() if m.created_at else None,
            }
            for m in memories
        ]

        # 6. Tasks
        tasks = db.query(Task).filter(Task.organization_id == organization_id).all()
        tasks_data = [
            {
                "id": t.id,
                "title": t.title,
                "description": t.description,
                "status": t.status,
                "created_at": t.created_at.isoformat() if t.created_at else None,
            }
            for t in tasks
        ]

        export_payload = {
            "export_version": "1.0",
            "exported_at": datetime.now(timezone.utc).isoformat(),
            "organization": {
                "id": org.id,
                "name": org.name,
                "slug": org.slug,
                "created_at": org.created_at.isoformat() if org.created_at else None,
            },
            "members": members_data,
            "employees": employees_data,
            "conversations": conv_data,
            "documents_metadata": docs_data,
            "memories": mem_data,
            "tasks": tasks_data,
            "notice": "This export contains customer business data only. Security keys, password hashes, and connector credentials have been omitted.",
        }

        # Serialize and hash
        json_bytes = json.dumps(export_payload, indent=2).encode("utf-8")
        sha256_digest = hashlib.sha256(json_bytes).hexdigest()

        # Record export
        record = DataExportRecord(
            organization_id=organization_id,
            requested_by_user_id=requested_by_user_id,
            status="COMPLETED",
            export_type="FULL_PORTABILITY",
            archive_filename=f"atlas_export_{org.slug}_{datetime.now(timezone.utc).strftime('%Y%m%d_%H%M%S')}.json",
            size_bytes=len(json_bytes),
            sha256=sha256_digest,
            expires_at=datetime.now(timezone.utc) + timedelta(days=7),
        )
        db.add(record)
        db.commit()
        db.refresh(record)

        return {
            "record_id": record.id,
            "filename": record.archive_filename,
            "size_bytes": record.size_bytes,
            "sha256": sha256_digest,
            "payload": export_payload,
        }
