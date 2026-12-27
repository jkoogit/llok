-- +goose Up

-- =============================================================================
-- 1P-01: RLS 정책 (데이터 표준정의서 5.4)
--
-- 원칙:
--   - 업무 테이블(owner_user_id 보유)만 RLS 활성화
--   - 앱 런타임 역할(app_user_dev)은 테이블 소유자가 아니므로 정책 강제
--   - ops_migrator_dev는 소유자로서 RLS 우회 (마이그레이션·운영용)
--   - 세션 변수 app.current_user_id 기준 격리
--   - 설정이 비면 아무 행도 보이지 않음 (안전한 기본값)
-- =============================================================================

-- ---------------------------------------------------------------------------
-- captures RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.captures ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_captures_owner_select ON public.captures
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_captures_owner_modify ON public.captures
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- ---------------------------------------------------------------------------
-- day_media_attachments RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.day_media_attachments ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_day_media_attachments_owner_select ON public.day_media_attachments
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_day_media_attachments_owner_modify ON public.day_media_attachments
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- ---------------------------------------------------------------------------
-- shared_links RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.shared_links ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_shared_links_owner_select ON public.shared_links
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_shared_links_owner_modify ON public.shared_links
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- ---------------------------------------------------------------------------
-- snapshots RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.snapshots ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_snapshots_owner_select ON public.snapshots
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_snapshots_owner_modify ON public.snapshots
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- ---------------------------------------------------------------------------
-- snapshot_versions RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.snapshot_versions ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_snapshot_versions_owner_select ON public.snapshot_versions
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_snapshot_versions_owner_modify ON public.snapshot_versions
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- ---------------------------------------------------------------------------
-- ai_generation_jobs RLS
-- ---------------------------------------------------------------------------
ALTER TABLE public.ai_generation_jobs ENABLE ROW LEVEL SECURITY;

CREATE POLICY pol_ai_generation_jobs_owner_select ON public.ai_generation_jobs
    FOR SELECT TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

CREATE POLICY pol_ai_generation_jobs_owner_modify ON public.ai_generation_jobs
    FOR ALL TO app_user_dev
    USING (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid)
    WITH CHECK (owner_user_id = NULLIF(current_setting('app.current_user_id', true), '')::uuid);

-- +goose Down

-- captures
DROP POLICY IF EXISTS pol_captures_owner_select ON public.captures;
DROP POLICY IF EXISTS pol_captures_owner_modify ON public.captures;
ALTER TABLE public.captures DISABLE ROW LEVEL SECURITY;

-- day_media_attachments
DROP POLICY IF EXISTS pol_day_media_attachments_owner_select ON public.day_media_attachments;
DROP POLICY IF EXISTS pol_day_media_attachments_owner_modify ON public.day_media_attachments;
ALTER TABLE public.day_media_attachments DISABLE ROW LEVEL SECURITY;

-- shared_links
DROP POLICY IF EXISTS pol_shared_links_owner_select ON public.shared_links;
DROP POLICY IF EXISTS pol_shared_links_owner_modify ON public.shared_links;
ALTER TABLE public.shared_links DISABLE ROW LEVEL SECURITY;

-- snapshots
DROP POLICY IF EXISTS pol_snapshots_owner_select ON public.snapshots;
DROP POLICY IF EXISTS pol_snapshots_owner_modify ON public.snapshots;
ALTER TABLE public.snapshots DISABLE ROW LEVEL SECURITY;

-- snapshot_versions
DROP POLICY IF EXISTS pol_snapshot_versions_owner_select ON public.snapshot_versions;
DROP POLICY IF EXISTS pol_snapshot_versions_owner_modify ON public.snapshot_versions;
ALTER TABLE public.snapshot_versions DISABLE ROW LEVEL SECURITY;

-- ai_generation_jobs
DROP POLICY IF EXISTS pol_ai_generation_jobs_owner_select ON public.ai_generation_jobs;
DROP POLICY IF EXISTS pol_ai_generation_jobs_owner_modify ON public.ai_generation_jobs;
ALTER TABLE public.ai_generation_jobs DISABLE ROW LEVEL SECURITY;