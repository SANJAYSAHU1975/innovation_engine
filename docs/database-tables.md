# Innovation Engine - Database Tables

## Overview
- **Database:** innovation_engine
- **Total Tables:** 23
- **PostgreSQL Version:** 18
- **Extensions:** vector, uuid-ossp, pg_trgm, btree_gin

---

## Foundation Tables (3)

### sessions
Tracks user sessions with goals and constraints
- `session_id` (PK) - UUID
- `client_id` - UUID
- `industry` - TEXT
- `goals` - JSONB
- `constraints` - JSONB
- `created_at`, `updated_at` - TIMESTAMPTZ

### sources
External data sources and references
- `source_id` (PK) - UUID
- `title`, `url`, `kind` - TEXT
- `content_hash` - TEXT (for deduplication)
- `fetched_at` - TIMESTAMPTZ

### documents
Uploaded files and documents
- `document_id` (PK) - UUID
- `session_id` (FK) - UUID
- `source_id` (FK) - UUID
- `url`, `content_ref` - TEXT
- `captured_at` - TIMESTAMPTZ

---

## Dots Layer (6 tables)

### problems
Current and future problems to solve
- `problem_id` (PK) - UUID
- `description` - TEXT
- `problem_type` - TEXT (current|future|2nd_order)
- `severity` - INT (1-10)
- `embedding` - VECTOR(1536)
- Vector index: problems_embedding_idx

### trends
Market trends and movements
- `trend_id` (PK) - UUID
- `name`, `description` - TEXT
- `trend_type` - TEXT (mega|macro|micro|niche)
- `maturity`, `adoption_stage` - TEXT
- `embedding` - VECTOR(1536)
- Vector index: trends_embedding_idx

### tech_updates
Technology developments
- `tech_id` (PK) - UUID
- `name`, `description`, `category` - TEXT
- `trl` - INT (Technology Readiness Level 1-9)
- `embedding` - VECTOR(1536)
- Vector index: tech_embedding_idx

### segments
Customer segments
- `segment_id` (PK) - UUID
- `name` - TEXT UNIQUE
- `kind` - TEXT (consumer|prosumer|smb|enterprise|gov)
- `psychographic_tags` - TEXT[]

### dots
Canonical dot taxonomy
- `dot_id` (PK) - UUID
- `dot_type` - TEXT (tech|trend|arbitrage|regulatory...)
- `canonical` - TEXT
- `aliases` - TEXT[]
- `embedding` - VECTOR(1536)

### industries
Industry classifications
- `industry_id` (PK) - UUID
- `name` - TEXT UNIQUE
- `sector`, `naics_code` - TEXT

---

## Seeds & Ideas (8 tables)

### seeds
User inputs and auto-generated seeds
- `seed_id` (PK) - UUID
- `intent`, `why_goal` - TEXT
- `constraints` - JSONB
- `what`, `where_play`, `when_play`, `how_play`, `which_dots` - JSONB
- `embedding` - VECTOR(1536)

### ideas
Generated ideas
- `idea_id` (PK) - UUID
- `name`, `description` - TEXT
- `industry`, `niche` - TEXT
- `ai_enabled` - BOOLEAN
- `adoption_stage` - TEXT
- `embedding` - VECTOR(1536)
- Full-text search: ideas_tsv_idx

### idea_variants
Lens-applied variations
- `variant_id` (PK) - UUID
- `idea_id` (FK) - UUID
- `lens_type` - TEXT (first_principles|inverse|2nd_order...)
- `text`, `citations` - JSONB

### Relationship Tables
- **idea_problems** - Links ideas ? problems
- **idea_trends** - Links ideas ? trends
- **idea_techupdates** - Links ideas ? tech
- **idea_segments** - Links ideas ? segments
- **idea_dots** - Links ideas ? dots (with weight)

---

## Evaluation & Graph (4 tables)

### evaluations
Scored and ranked ideas
- `eval_id` (PK) - UUID
- `idea_id` (FK) - UUID
- `rubric`, `scores` - JSONB
- `rank` - INT
- `ai_native` - BOOLEAN
- `strengths`, `weaknesses`, `opportunities`, `threats` - TEXT[]

### idea_clusters
Grouped similar ideas
- `cluster_id` (PK) - UUID
- `member_ids` - UUID[]
- `canonical_id` - UUID
- `method` - TEXT

### edges
Graph relationships
- `edge_id` (PK) - UUID
- `src_type`, `src_id` - TEXT, UUID
- `dst_type`, `dst_id` - TEXT, UUID
- `relation` - TEXT (SOLVES|TARGETS|INFLUENCES...)
- `weight`, `confidence` - NUMERIC
- Indices: edges_src_idx, edges_dst_idx, edges_relation_idx

### events
Telemetry and event log
- `event_id` (PK) - UUID
- `event_type` - TEXT
- `trace_id`, `session_id` - UUID
- `payload` - JSONB
- Indices: events_type_time_idx, events_trace_idx

---

## Learning (2 tables)

### failure_stories
Why companies failed
- `failure_id` (PK) - UUID
- `name`, `description` - TEXT
- `reason_codes` - TEXT[]
- `lessons` - JSONB
- `embedding` - VECTOR(1536)

### success_stories
Why companies succeeded
- `success_id` (PK) - UUID
- `name`, `description`, `why_succeeded` - TEXT
- `key_factors` - JSONB
- `embedding` - VECTOR(1536)

---

## Constraints (2 tables)

### constraint_profiles
User constraint templates
- `profile_id` (PK) - UUID
- `name` - TEXT (e.g., "Solo Hustle", "SMB Team")
- `rules` - JSONB

### constraint_runs
Feasibility analysis results
- `run_id` (PK) - UUID
- `session_id` (FK), `profile_id` (FK) - UUID
- `result` - JSONB

---

## Key Features

### Vector Search
- 6 tables with vector embeddings (1536 dimensions)
- ivfflat indices for fast similarity search
- Cosine similarity operations

### Full-Text Search
- problems.tsv - Auto-generated from description
- ideas.tsv - Auto-generated from name + description
- GIN indices for fast text search

### Graph Capabilities
- edges table supports multi-type graph
- Flexible src/dst typing
- Weighted relationships
- Provenance tracking (created_by)

---

**Last Updated:** 2025-01-02  
**Total Tables:** 23  
**Total Indices:** 15+ (vector, text, foreign keys)