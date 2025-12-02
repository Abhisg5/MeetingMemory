"""
Script to initialize the database with Alembic migrations.
Run this after setting up your database connection.
"""
import subprocess
import sys

def run_migrations():
    """Run Alembic migrations to create database tables."""
    print("Running database migrations...")
    try:
        subprocess.run(["alembic", "upgrade", "head"], check=True)
        print("✓ Database migrations completed successfully!")
        return True
    except subprocess.CalledProcessError as e:
        print(f"✗ Migration failed: {e}")
        return False
    except FileNotFoundError:
        print("✗ Alembic not found. Make sure it's installed: pip install alembic")
        return False

if __name__ == "__main__":
    success = run_migrations()
    sys.exit(0 if success else 1)

