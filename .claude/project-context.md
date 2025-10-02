# Innovation Engine - Project Context for Claude

## ?? Project Overview

**Name:** Innovation Engine  
**Version:** 1.0.0  
**Location:** D:\Innovation-engine  
**Database:** PostgreSQL 15 + pgvector (Local)  

---

## ?? Mission

Build a modular, AI-powered innovation engine with 31 microservices for:
- Collecting diverse "dots" (problems, trends, tech, analogies)
- Connecting dots using Graph + Vector + HRM
- Generating breakthrough ideas via LLM synthesis
- Evaluating ideas with 25+ factors
- Applying creative lenses
- Outputting ranked opportunity cards

---

## ?? Architecture

### Tech Stack
- **Backend:** Python 3.10+ with FastAPI
- **Database:** PostgreSQL 15 + pgvector
- **Cache/Queue:** Redis 7
- **Storage:** MinIO (S3-compatible)
- **LLMs:** Multi-model router

### Directory Structure
```
D:\Innovation-engine\
+-- .vscode\              VS Code settings
+-- .claude\              Context for Claude
+-- contracts\            API contracts
+-- db\                   Database scripts
+-- platform\             Platform services
+-- services\             31 business modules
+-- libs\                 Shared libraries
+-- tests\                Tests
+-- venv\                 Python virtual env
```

---

## ?? Current Status

## ?? Current Status

### ? Completed
- [x] Project structure created (D:\Innovation-engine)
- [x] PostgreSQL 18 installed and configured
- [x] Database `innovation_engine` created
- [x] 23 tables created successfully:
  - sessions, sources, documents
  - problems, trends, tech_updates
  - segments, dots, industries
  - seeds, ideas, idea_variants
  - evaluations, idea_clusters, edges
  - And 10 more...
- [x] Extensions enabled (vector, uuid-ossp, pg_trgm, btree_gin)
- [x] Python virtual environment ready
- [x] VS Code configured
- [x] All dependencies installed

### ? In Progress
- [ ] Module 1: Seed Ingestor (NEXT TASK)
  - [ ] Create service structure
  - [ ] Define API contracts
  - [ ] Implement business logic
  - [ ] Write tests

### ?? Next Steps
1. Build Seed Ingestor service (Day 1)
2. Build Data Searcher service (Day 2)
3. Build Problem Finder service (Day 3)
4. Continue through 31 modules...

---

**Last Updated:** 2025-01-02  4pm
**Database Status:** ?? Ready  
**Tables:** 23 created  
**Ready to Code:** ? YES
---

## ?? Quick Commands

```bash
# Navigate to project
cd D:\Innovation-engine

# Activate virtual environment
venv\Scripts\activate

# Open VS Code
code .
```

**Last Updated:** Thu 10/02/2025  3:27:25.80
