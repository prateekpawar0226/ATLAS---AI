"""Deterministic Synthetic Beta Environment Seeder.
Creates sample organizations, users, AI employees, knowledge handbooks, and tasks
with zero real customer data. Idempotent across multiple runs.
"""

import sys
import os
import uuid

# Add backend directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "backend")))

from app.db.session import SessionLocal, engine, Base
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.user import User
from app.models.employee import Employee
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.task import Task, TaskStep
from app.models.conversation import Conversation
from app.auth.password import get_password_hash


def seed_beta_environment():
    print("=== Seeding ATLAS Synthetic Beta Environment ===")
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()

    try:
        # 1. Seed Organization A: Acme Global Beta
        org_a = db.query(Organization).filter(Organization.slug == "acme-beta").first()
        if not org_a:
            org_a = Organization(
                id=str(uuid.uuid4()),
                name="Acme Global Beta",
                slug="acme-beta",
                status="ACTIVE",
            )
            db.add(org_a)
            db.flush()
            print(f"[+] Created Organization: {org_a.name} ({org_a.id})")
        else:
            print(f"[=] Organization exists: {org_a.name}")

        # 2. Seed Organization B: Initech Labs
        org_b = db.query(Organization).filter(Organization.slug == "initech-labs").first()
        if not org_b:
            org_b = Organization(
                id=str(uuid.uuid4()),
                name="Initech Labs",
                slug="initech-labs",
                status="ACTIVE",
            )
            db.add(org_b)
            db.flush()
            print(f"[+] Created Organization: {org_b.name} ({org_b.id})")
        else:
            print(f"[=] Organization exists: {org_b.name}")

        # 3. Seed Users
        user_a = db.query(User).filter(User.email == "owner@acme-beta.example").first()
        if not user_a:
            user_a = User(
                id=str(uuid.uuid4()),
                email="owner@acme-beta.example",
                password_hash=get_password_hash("BetaTest123!"),
                display_name="Alex Rivera",
                status="ACTIVE",
            )
            db.add(user_a)
            db.flush()
            print(f"[+] Created User: {user_a.email}")

            mem_a = Membership(
                id=str(uuid.uuid4()),
                user_id=user_a.id,
                organization_id=org_a.id,
                role="OWNER",
                status="ACTIVE",
            )
            db.add(mem_a)

        user_b = db.query(User).filter(User.email == "admin@initech.example").first()
        if not user_b:
            user_b = User(
                id=str(uuid.uuid4()),
                email="admin@initech.example",
                password_hash=get_password_hash("InitechTest123!"),
                display_name="Bill Lumbergh",
                status="ACTIVE",
            )
            db.add(user_b)
            db.flush()
            print(f"[+] Created User: {user_b.email}")

            mem_b = Membership(
                id=str(uuid.uuid4()),
                user_id=user_b.id,
                organization_id=org_b.id,
                role="OWNER",
                status="ACTIVE",
            )
            db.add(mem_b)

        # 4. Seed Employees for Acme Beta
        emp_aria = db.query(Employee).filter(
            Employee.organization_id == org_a.id,
            Employee.name == "Aria"
        ).first()

        if not emp_aria:
            emp_aria = Employee(
                id=str(uuid.uuid4()),
                organization_id=org_a.id,
                name="Aria",
                role="HR Specialist",
                system_instructions="You are Aria, an empathetic and precise HR Specialist AI Employee.",
                responsibilities="Help employees with vacation policies, benefits, and standard HR inquiries.",
                status="active",
            )
            db.add(emp_aria)
            db.flush()
            print(f"[+] Created AI Employee: {emp_aria.name} in {org_a.name}")

        emp_nova = db.query(Employee).filter(
            Employee.organization_id == org_a.id,
            Employee.name == "Nova"
        ).first()

        if not emp_nova:
            emp_nova = Employee(
                id=str(uuid.uuid4()),
                organization_id=org_a.id,
                name="Nova",
                role="Customer Support Lead",
                system_instructions="You are Nova, an efficient customer support AI Employee.",
                responsibilities="Assist users with troubleshooting and ticket triaging.",
                status="active",
            )
            db.add(emp_nova)
            db.flush()
            print(f"[+] Created AI Employee: {emp_nova.name} in {org_a.name}")

        # 5. Seed Knowledge Documents
        doc_handbook = db.query(Document).filter(
            Document.organization_id == org_a.id,
            Document.original_filename == "acme_employee_handbook_2026.md"
        ).first()

        if not doc_handbook:
            doc_handbook = Document(
                id=str(uuid.uuid4()),
                organization_id=org_a.id,
                employee_id=emp_aria.id,
                filename=f"doc_{uuid.uuid4().hex[:8]}.md",
                original_filename="acme_employee_handbook_2026.md",
                mime_type="text/markdown",
                file_size=1240,
                checksum="synthetic_beta_checksum_12345",
                status="ready",
            )
            db.add(doc_handbook)
            db.flush()

            chunk1 = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=doc_handbook.id,
                employee_id=emp_aria.id,
                chunk_index=0,
                content="Annual Leave Policy: Full-time employees receive 25 days of paid annual leave each calendar year.",
                token_count=18,
                embedding=[0.01] * 1536,
            )
            db.add(chunk1)
            print(f"[+] Created Knowledge Document: {doc_handbook.original_filename}")

        # 6. Seed Sample Task
        task_sample = db.query(Task).filter(
            Task.organization_id == org_a.id,
            Task.title == "Generate Q3 HR Policy Briefing"
        ).first()

        if not task_sample:
            task_sample = Task(
                id=str(uuid.uuid4()),
                organization_id=org_a.id,
                employee_id=emp_aria.id,
                title="Generate Q3 HR Policy Briefing",
                description="Summarize changes to annual leave and remote work guidelines for all staff.",
                status="COMPLETED",
                priority="MEDIUM",
            )
            db.add(task_sample)
            db.flush()

            step1 = TaskStep(
                id=str(uuid.uuid4()),
                task_id=task_sample.id,
                sequence=1,
                title="Retrieve HR Handbook Guidelines",
                step_type="KNOWLEDGE_SEARCH",
                status="COMPLETED",
                output_reference={"result": "Retrieved 2 policy sections."},
            )
            db.add(step1)
            print(f"[+] Created Sample Task: {task_sample.title}")

        db.commit()
        print("\n[OK] Synthetic Beta Environment Seeding complete!")

    finally:
        db.close()


if __name__ == "__main__":
    seed_beta_environment()
