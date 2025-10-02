# Innovation Engine

AI-powered modular innovation and idea generation platform.

## ?? Quick Start

```bash
# Activate virtual environment
activate.bat

# Open VS Code
start-vscode.bat

# Or manually
cd D:\Innovation-engine
code .
```

## ?? Project Structure

- **contracts/** - API contracts and schemas
- **db/** - Database migrations and scripts  
- **platform/** - Platform services (gateways, orchestrator)
- **services/** - 31 business logic modules
- **libs/** - Shared libraries
- **tests/** - Test suites

## ??? Database Setup

1. Ensure PostgreSQL is running
2. Run: `scripts\init-db.bat`
3. Run migrations from `db\migrations\`

## ??? Development

1. Activate environment: `activate.bat`
2. Open VS Code: `code .`
3. Install extensions (VS Code will prompt)
4. Start developing

## ?? Documentation

- Architecture: `docs\architecture\`
- API Docs: `docs\api\`
- Context: `.claude\project-context.md`

## ?? Resources

- PostgreSQL: https://www.postgresql.org/
- FastAPI: https://fastapi.tiangolo.com/
- pgvector: https://github.com/pgvector/pgvector

---

**Created:** Thu 10/02/2025  3:28:53.13  
**Location:** D:\Innovation-engine
"# innovation_engine" 
