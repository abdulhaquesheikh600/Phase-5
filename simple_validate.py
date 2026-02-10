"""
Simple validation script to check the existence of key components
"""
import os
import sys

def validate_project_structure():
    """Validate the project structure and key components"""
    
    print("Validating AI Todo Chatbot Project Structure...\n")
    
    # Define expected files and directories
    expected_paths = [
        # Backend
        "backend/src/main.py",
        "backend/src/mcp_server/server.py",
        "backend/src/ai_chatbot/chatbot.py",
        "backend/src/models/user.py",
        "backend/src/models/todo.py",
        "backend/src/models/conversation.py",
        "backend/src/api/routes/chat.py",
        "backend/src/core/config.py",
        "backend/src/core/security.py",
        "backend/requirements.txt",
        "backend/.env.example",
        "backend/alembic.ini",
        "backend/alembic/env.py",
        
        # Frontend
        "frontend/package.json",
        "frontend/components/ChatWidget.jsx",
        "frontend/services/api-client.js",
        "frontend/app/page.js",
        "frontend/.env.example",
        
        # Documentation
        "README.md"
    ]
    
    print("Checking for required files and directories:")
    all_present = True
    
    for path in expected_paths:
        full_path = os.path.join(os.getcwd(), path)
        if os.path.exists(full_path):
            print(f"   [OK] {path}")
        else:
            print(f"   [MISSING] {path}")
            all_present = False

    print(f"\nProject structure validation: {'PASS' if all_present else 'FAIL'}")

    # Check for the generated migration
    migration_dir = os.path.join(os.getcwd(), "backend", "alembic", "versions")
    if os.path.exists(migration_dir):
        migrations = [f for f in os.listdir(migration_dir) if f.endswith(".py")]
        if migrations:
            print(f"\n[OK] Database migrations found: {len(migrations)} migration(s)")
        else:
            print("\n[MISSING] No database migrations found")
    else:
        print("\n[MISSING] Migration directory not found")

    print("\nValidation completed!")

if __name__ == "__main__":
    validate_project_structure()