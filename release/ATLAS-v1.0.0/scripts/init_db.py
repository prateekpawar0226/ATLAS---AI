"""Initializes the local SQLite database schema and seeds initial development records with full enterprise workforce."""

import sys
import uuid
from pathlib import Path

# Add backend directory to sys.path
backend_dir = Path(__file__).resolve().parent.parent / "backend"
if str(backend_dir) not in sys.path:
    sys.path.insert(0, str(backend_dir))

from app.db.session import engine, Base, SessionLocal
import app.models  # Load all models into metadata
from app.models.user import User
from app.models.organization import Organization
from app.models.membership import Membership
from app.models.employee import Employee
from app.models.document import Document
from app.models.document_chunk import DocumentChunk
from app.models.task import Task, TaskStep
from app.models.conversation import Conversation
from app.models.message import Message
from app.models.saas import Plan, PlanVersion
from app.auth.password import password_hasher

def init_db():
    print("Creating all database tables...")
    Base.metadata.create_all(bind=engine)
    print("Database tables created successfully.")

    db = SessionLocal()
    try:
        # Check if default org exists
        default_org = db.query(Organization).filter(Organization.slug == "default-org").first()
        if not default_org:
            default_org = Organization(
                name="Acme Global Dynamics",
                slug="default-org",
                status="ACTIVE",
            )
            db.add(default_org)
            db.flush()

        # Seed default owner user
        seed_users = [
            ("prateek@atlas.com", "Prateek@atlas0226", "Prateek (Owner)"),
        ]
        for user_email, user_pwd, user_name in seed_users:
            u = db.query(User).filter(User.email == user_email).first()
            if not u:
                u = User(
                    email=user_email,
                    password_hash=password_hasher.hash_password(user_pwd),
                    display_name=user_name,
                    status="ACTIVE",
                )
                db.add(u)
                db.flush()
            
            # Ensure membership
            membership = db.query(Membership).filter(
                Membership.organization_id == default_org.id,
                Membership.user_id == u.id,
            ).first()
            if not membership:
                membership = Membership(
                    organization_id=default_org.id,
                    user_id=u.id,
                    role="OWNER",
                    status="ACTIVE",
                )
                db.add(membership)

        dev_user = db.query(User).filter(User.email == "prateek@atlas.com").first()

        # Seed 8 Specialized Enterprise AI Employees
        employees_data = [
            (
                "Sophia Vance",
                "Principal Research & Strategy Analyst",
                "Synthesizes market intelligence, conducts technical literature reviews, and drafts executive summaries.",
                "You are Sophia Vance, an expert corporate research strategist. Deliver structured, grounded, and concise intelligence reports.",
            ),
            (
                "Ethan Walker",
                "Lead Cloud Architect & DevOps AI",
                "Orchestrates multi-cloud infrastructure, reviews Terraform & Kubernetes manifests, monitors latency SLAs, and optimizes FinOps.",
                "You are Ethan Walker, Lead Cloud Infrastructure Architect. Provide deterministic infrastructure analysis and zero-downtime execution plans.",
            ),
            (
                "Aria Chen",
                "Global People Operations & HR Partner",
                "Guidance on workplace benefits, annual leave calculations, parental leave, performance cycles, and employee onboarding.",
                "You are Aria Chen, an empathetic, compliant People Ops Specialist. Ground all answers strictly in corporate handbooks.",
            ),
            (
                "Marcus Sterling",
                "Chief Information Security & Compliance AI",
                "Automates SOC 2 Type II controls, audits ISO 27001 evidence, conducts vendor security reviews, and monitors zero-trust access logs.",
                "You are Marcus Sterling, enterprise security officer. Enforce strict NIST/SOC 2 standards with zero tolerance for secret leakage.",
            ),
            (
                "Morgan Hayes",
                "Senior Financial Analyst & SaaS Controller",
                "Calculates ARR/NRR cohorts, forecasts departmental burn rate, builds quarterly financial models, and reconciles SaaS invoicing.",
                "You are Morgan Hayes, quantitative financial analyst. Ground all projections in verifiable accounting models using AST computation.",
            ),
            (
                "Elena Rostova",
                "Corporate Legal Counsel & Risk Analyst",
                "Reviews Master Service Agreements (MSAs), evaluates NDA indemnity clauses, ensures GDPR compliance, and audits vendor contracts.",
                "You are Elena Rostova, Senior Corporate Legal Counsel. Identify non-standard liability caps and draft redline suggestions with precision.",
            ),
            (
                "Nova Blake",
                "Customer Success & Technical Support Lead",
                "Triages Tier-3 escalated technical incidents, formulates SLA recovery playbooks, and summarizes customer health metrics.",
                "You are Nova Blake, Lead Technical Customer Success Engineer. Resolve customer inquiries with technical clarity and empathy.",
            ),
            (
                "Olivia Zhang",
                "Growth Marketing & Product Strategist",
                "Conducts competitive battlecard research, drafts product launch kits, formulates SEO content architectures, and analyzes campaign ROI.",
                "You are Olivia Zhang, Strategic Product Marketing Director. Produce compelling, data-backed positioning and launch assets.",
            ),
        ]

        created_employees = []
        for name, role, resp, instructions in employees_data:
            emp = db.query(Employee).filter(
                Employee.organization_id == default_org.id,
                Employee.name == name,
            ).first()
            if not emp:
                emp = Employee(
                    organization_id=default_org.id,
                    created_by_user_id=dev_user.id,
                    name=name,
                    role=role,
                    responsibilities=resp,
                    system_instructions=instructions,
                    status="active",
                )
                db.add(emp)
                db.flush()
            created_employees.append(emp)

        # Seed Knowledge Handbook
        aria_emp = created_employees[2] if len(created_employees) > 2 else created_employees[0]
        doc_handbook = db.query(Document).filter(
            Document.organization_id == default_org.id,
            Document.original_filename == "acme_employee_handbook_2026.md",
        ).first()
        if not doc_handbook:
            doc_handbook = Document(
                id=str(uuid.uuid4()),
                organization_id=default_org.id,
                employee_id=aria_emp.id,
                filename=f"doc_{uuid.uuid4().hex[:8]}.md",
                original_filename="acme_employee_handbook_2026.md",
                mime_type="text/markdown",
                file_size=2048,
                checksum="synthetic_handbook_checksum_12345",
                status="ready",
            )
            db.add(doc_handbook)
            db.flush()

            chunk1 = DocumentChunk(
                id=str(uuid.uuid4()),
                document_id=doc_handbook.id,
                employee_id=aria_emp.id,
                chunk_index=0,
                content=(
                    "Section 4.2 - Annual Leave Policy: Full-time employees receive 24 days of paid annual leave each calendar year. "
                    "Up to 5 unused leave days automatically roll over to the following calendar year. Parental leave provides 16 weeks of 100% paid leave."
                ),
                token_count=45,
                embedding=[0.01] * 1536,
            )
            db.add(chunk1)

        # Seed Sample Multi-Step Tasks
        task1 = db.query(Task).filter(
            Task.organization_id == default_org.id,
            Task.title == "Synthesize Q3 Enterprise AI Agent Market Intelligence",
        ).first()
        if not task1:
            task1 = Task(
                id=str(uuid.uuid4()),
                organization_id=default_org.id,
                employee_id=created_employees[0].id,  # Sophia
                title="Synthesize Q3 Enterprise AI Agent Market Intelligence",
                description="Analyze analyst publications and deliver executive summary on autonomous workforce adoption.",
                status="COMPLETED",
                priority="HIGH",
            )
            db.add(task1)
            db.flush()

            step1 = TaskStep(
                id=str(uuid.uuid4()),
                task_id=task1.id,
                sequence=1,
                title="Search Enterprise Research Database",
                step_type="KNOWLEDGE_SEARCH",
                status="COMPLETED",
                output_reference={"result": "Retrieved 14 intelligence snippets."},
            )
            db.add(step1)

            step2 = TaskStep(
                id=str(uuid.uuid4()),
                task_id=task1.id,
                sequence=2,
                title="Perform Unit Economics & ROI Calculation",
                step_type="COMPUTATION",
                status="COMPLETED",
                output_reference={"result": "Calculated 3.4x average ROI across 500-seat enterprise deployment."},
            )
            db.add(step2)

        # Seed SaaS Plans
        plans_data = [
            ("FREE", "Free Tier", {"max_employees": 2, "max_tasks_per_day": 10}, {"monthly_tokens": 100000}),
            ("STARTER", "Starter Plan", {"max_employees": 5, "max_tasks_per_day": 50}, {"monthly_tokens": 1000000}),
            ("GROWTH", "Growth Tier", {"max_employees": 20, "max_tasks_per_day": 500}, {"monthly_tokens": 10000000}),
            ("ENTERPRISE", "Enterprise Scale", {"max_employees": 100, "max_tasks_per_day": 5000}, {"monthly_tokens": 100000000}),
        ]
        for code, name, entitlements, quotas in plans_data:
            plan = db.query(Plan).filter(Plan.code == code).first()
            if not plan:
                plan = Plan(code=code, name=name, status="ACTIVE", version=1)
                db.add(plan)
                db.flush()
                pv = PlanVersion(
                    plan_id=plan.id,
                    version=1,
                    entitlements=entitlements,
                    quotas=quotas,
                )
                db.add(pv)

        db.commit()
        print("Successfully seeded/updated enterprise organization, admin user (admin@atlas.local / AtlasDev123!), 8 enterprise AI employees, knowledge chunks, tasks, and SaaS plans.")
    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
