-- ============================================================================
-- Innovation Engine - Foundation Schema
-- Version: V001
-- Description: Core tables for seeds, ideas, problems, trends, evaluation
-- ============================================================================

-- Enable required extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS vector;
CREATE EXTENSION IF NOT EXISTS pg_trgm;
CREATE EXTENSION IF NOT EXISTS btree_gin;

-- ============================================================================
-- FOUNDATION: Sessions & Provenance
-- ============================================================================

CREATE TABLE IF NOT EXISTS sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    client_id UUID,
    industry TEXT,
    goals JSONB,
    constraints JSONB,
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS sources (
    source_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    title TEXT,
    url TEXT,
    kind TEXT,
    content_hash TEXT,
    fetched_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS documents (
    document_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id) ON DELETE SET NULL,
    source_id UUID REFERENCES sources(source_id),
    url TEXT,
    content_ref TEXT,
    captured_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- DOTS: Problems, Trends, Tech
-- ============================================================================

CREATE TABLE IF NOT EXISTS problems (
    problem_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    description TEXT NOT NULL,
    problem_type TEXT,
    severity INT CHECK (severity BETWEEN 1 AND 10),
    affected_segments TEXT[],
    value_inr NUMERIC,
    evidence JSONB,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS trends (
    trend_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    name TEXT NOT NULL,
    description TEXT,
    trend_type TEXT,
    maturity TEXT,
    adoption_stage TEXT,
    citations JSONB,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS tech_updates (
    tech_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    name TEXT NOT NULL,
    description TEXT,
    category TEXT,
    trl INT,
    maturity_stage TEXT,
    citations JSONB,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- TAXONOMY
-- ============================================================================

CREATE TABLE IF NOT EXISTS segments (
    segment_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,
    kind TEXT,
    psychographic_tags TEXT[],
    meta JSONB
);

CREATE TABLE IF NOT EXISTS dots (
    dot_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    dot_type TEXT NOT NULL,
    canonical TEXT NOT NULL,
    aliases TEXT[],
    description TEXT,
    meta JSONB,
    embedding VECTOR(1536)
);

CREATE INDEX IF NOT EXISTS dots_type_canonical_idx ON dots(dot_type, canonical);

CREATE TABLE IF NOT EXISTS industries (
    industry_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT UNIQUE NOT NULL,
    sector TEXT,
    naics_code TEXT,
    meta JSONB
);

-- ============================================================================
-- SEEDS
-- ============================================================================

CREATE TABLE IF NOT EXISTS seeds (
    seed_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    intent TEXT,
    constraints JSONB,
    what JSONB,
    where_play JSONB,
    when_play JSONB,
    how_play JSONB,
    why_goal TEXT,
    which_dots JSONB,
    team_size TEXT,
    scores JSONB,
    provenance JSONB,
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- IDEAS
-- ============================================================================

CREATE TABLE IF NOT EXISTS ideas (
    idea_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    seed_id UUID REFERENCES seeds(seed_id),
    name TEXT NOT NULL,
    description TEXT NOT NULL,
    industry TEXT,
    niche TEXT,
    self_use_mode TEXT CHECK (self_use_mode IN ('self','b2b','b2c','b2b2c','hybrid')),
    ai_enabled BOOLEAN DEFAULT FALSE,
    ai_native_score NUMERIC,
    adoption_stage TEXT CHECK (adoption_stage IN ('emerging','scaling','mainstream','declining')),
    psychographic_tags TEXT[],
    opportunity_index NUMERIC,
    reference_examples JSONB,
    visual_assets JSONB,
    components JSONB,
    tags TEXT[],
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now(),
    updated_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- IDEA RELATIONSHIPS
-- ============================================================================

CREATE TABLE IF NOT EXISTS idea_problems (
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    problem_id UUID REFERENCES problems(problem_id) ON DELETE CASCADE,
    PRIMARY KEY (idea_id, problem_id)
);

CREATE TABLE IF NOT EXISTS idea_trends (
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    trend_id UUID REFERENCES trends(trend_id) ON DELETE CASCADE,
    PRIMARY KEY (idea_id, trend_id)
);

CREATE TABLE IF NOT EXISTS idea_techupdates (
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    tech_id UUID REFERENCES tech_updates(tech_id) ON DELETE CASCADE,
    PRIMARY KEY (idea_id, tech_id)
);

CREATE TABLE IF NOT EXISTS idea_segments (
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    segment_id UUID REFERENCES segments(segment_id) ON DELETE CASCADE,
    PRIMARY KEY (idea_id, segment_id)
);

CREATE TABLE IF NOT EXISTS idea_dots (
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    dot_id UUID REFERENCES dots(dot_id) ON DELETE CASCADE,
    weight NUMERIC DEFAULT 1.0,
    note TEXT,
    PRIMARY KEY (idea_id, dot_id)
);

-- ============================================================================
-- IDEA VARIANTS
-- ============================================================================

CREATE TABLE IF NOT EXISTS idea_variants (
    variant_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    lens_type TEXT,
    params JSONB,
    text TEXT,
    citations JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- EVALUATIONS
-- ============================================================================

CREATE TABLE IF NOT EXISTS evaluations (
    eval_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    idea_id UUID REFERENCES ideas(idea_id) ON DELETE CASCADE,
    rubric JSONB,
    scores JSONB,
    rank INT,
    ai_native BOOLEAN,
    strengths TEXT[],
    weaknesses TEXT[],
    opportunities TEXT[],
    threats TEXT[],
    inverse_feedback TEXT,
    devils_advocate TEXT,
    vc_feedback TEXT,
    trace_id UUID,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- IDEA CLUSTERS
-- ============================================================================

CREATE TABLE IF NOT EXISTS idea_clusters (
    cluster_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    member_ids UUID[],
    canonical_id UUID,
    method TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- GRAPH EDGES
-- ============================================================================

CREATE TABLE IF NOT EXISTS edges (
    edge_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    src_type TEXT NOT NULL,
    src_id UUID NOT NULL,
    dst_type TEXT NOT NULL,
    dst_id UUID NOT NULL,
    relation TEXT NOT NULL,
    weight NUMERIC DEFAULT 1.0,
    evidence JSONB,
    confidence NUMERIC,
    created_by TEXT,
    reviewed BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS edges_src_idx ON edges(src_type, src_id);
CREATE INDEX IF NOT EXISTS edges_dst_idx ON edges(dst_type, dst_id);
CREATE INDEX IF NOT EXISTS edges_relation_idx ON edges(relation);

-- ============================================================================
-- LEARNING: Success & Failure Stories
-- ============================================================================

CREATE TABLE IF NOT EXISTS failure_stories (
    failure_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    reason_codes TEXT[],
    lessons JSONB,
    related_dots UUID[],
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS success_stories (
    success_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    description TEXT,
    why_succeeded TEXT,
    key_factors JSONB,
    related_dots UUID[],
    embedding VECTOR(1536),
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- CONSTRAINTS
-- ============================================================================

CREATE TABLE IF NOT EXISTS constraint_profiles (
    profile_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name TEXT NOT NULL,
    rules JSONB,
    created_by UUID,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE TABLE IF NOT EXISTS constraint_runs (
    run_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_id UUID REFERENCES sessions(session_id),
    profile_id UUID REFERENCES constraint_profiles(profile_id),
    result JSONB,
    created_at TIMESTAMPTZ DEFAULT now()
);

-- ============================================================================
-- EVENTS & TELEMETRY
-- ============================================================================

CREATE TABLE IF NOT EXISTS events (
    event_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    event_type TEXT NOT NULL,
    session_id UUID,
    trace_id UUID,
    payload JSONB,
    schema_version TEXT,
    created_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX IF NOT EXISTS events_type_time_idx ON events(event_type, created_at DESC);
CREATE INDEX IF NOT EXISTS events_trace_idx ON events(trace_id);

-- ============================================================================
-- VECTOR INDICES
-- ============================================================================

CREATE INDEX IF NOT EXISTS problems_embedding_idx 
    ON problems USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

CREATE INDEX IF NOT EXISTS trends_embedding_idx 
    ON trends USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

CREATE INDEX IF NOT EXISTS tech_embedding_idx 
    ON tech_updates USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

CREATE INDEX IF NOT EXISTS ideas_embedding_idx 
    ON ideas USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

CREATE INDEX IF NOT EXISTS seeds_embedding_idx 
    ON seeds USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

CREATE INDEX IF NOT EXISTS dots_embedding_idx 
    ON dots USING ivfflat (embedding vector_cosine_ops) WITH (lists=200);

-- ============================================================================
-- FULL TEXT SEARCH
-- ============================================================================

ALTER TABLE problems ADD COLUMN IF NOT EXISTS tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('english', coalesce(description, ''))) STORED;
CREATE INDEX IF NOT EXISTS problems_tsv_idx ON problems USING GIN (tsv);

ALTER TABLE ideas ADD COLUMN IF NOT EXISTS tsv tsvector
    GENERATED ALWAYS AS (to_tsvector('english', coalesce(name, '') || ' ' || coalesce(description, ''))) STORED;
CREATE INDEX IF NOT EXISTS ideas_tsv_idx ON ideas USING GIN (tsv);

-- ============================================================================
-- COMPLETION
-- ============================================================================

DO $$
BEGIN
    RAISE NOTICE '? Foundation schema created successfully';
    RAISE NOTICE '? Total tables created: 23';
    RAISE NOTICE '? Vector indices created: 6';
    RAISE NOTICE '? Full-text search enabled: 2 tables';
END $$;