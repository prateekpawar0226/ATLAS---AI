"""Initializes the local SQLite database schema and seeds initial development records."""

import sys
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

            # Seed default admin/dev user
            dev_user = User(
                email="admin@atlas.local",
                password_hash=password_hasher.hash_password("AtlasDev123!"),
                display_name="Dev Admin",
                status="ACTIVE",
            )
            db.add(dev_user)
            db.flush()

            # Add membership
            membership = Membership(
                organization_id=default_org.id,
                user_id=dev_user.id,
                role="OWNER",
                status="ACTIVE",
            )
            db.add(membership)

            # Seed demo AI employee
            demo_emp = Employee(
                organization_id=default_org.id,
                created_by_user_id=dev_user.id,
                name="Sophia Vance",
                role="Research & Strategy Analyst",
                responsibilities="Synthesizes market intelligence, conducts technical literature reviews, and drafts executive summaries.",
                system_instructions="You are Sophia Vance, an expert corporate research strategist. Deliver structured, grounded, and concise intelligence reports.",
                status="active",
            )
            db.add(demo_emp)

            # Seed SaaS Plans
            plans_data = [
                ("FREE", "Free Tier", {"max_employees": 2, "max_tasks_per_day": 10}, {"monthly_tokens": 100000}),
                ("STARTER", "Starter Plan", {"max_employees": 5, "max_tasks_per_day": 50}, {"monthly_tokens": 1000000}),
                ("GROWTH", "Growth Tier", {"max_employees": 20, "max_tasks_per_day": 500}, {"monthly_tokens": 10000000}),
                ("ENTERPRISE", "Enterprise Scale", {"max_employees": 100, "max_tasks_per_day": 5000}, {"monthly_tokens": 100000000}),
            ]
            for code, name, entitlements, quotas in plans_data:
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
            print("Successfully seeded initial organization, admin user (admin@atlas.local / AtlasDev123!), sample AI employee, and SaaS plans.")
        else:
            print("Database already initialized with default organization.")
    except Exception as e:
        db.rollback()
        print(f"Error during seeding: {e}")
    finally:
        db.close()

if __name__ == "__main__":
    init_db()
