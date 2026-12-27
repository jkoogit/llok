-- +goose Up

-- =============================================================================
-- 1P-01: llok 1차 코어 스키마 (데이터 표준정의서 020700 준수)
--
-- 원칙:
--   - UUID v7 PK (앱 계층 채번, PG16 내장 uuidv7() 없음)
--   - 7대 감사 컬럼 + Soft Delete (표준 5.1)
--   - 물리 FK 미사용 (논리 참조만, 표준 원칙 5)
--   - 도메인 접미사 일관성 (표준 2장 19대 접미사)
--   - owner_user_id: 업무 테이블만 (RLS 소유권 격리 키)
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 감사 트리거 함수 (표준 5.1)
-- ---------------------------------------------------------------------------
-- +goose StatementBegin
CREATE OR REPLACE FUNCTION public.fn_audit_update_stamp()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at := CURRENT_TIMESTAMP;
    IF NEW.version = OLD.version THEN
        NEW.version := OLD.version + 1;
    END IF;
    RETURN NEW;
END;
$$ LANGUAGE plpgsql;
-- +goose StatementEnd

-- ---------------------------------------------------------------------------
-- 1. users — 로컬 테스트 사용자 (정체성 테이블, owner_user_id 없음)
-- ---------------------------------------------------------------------------
CREATE TABLE public.users (
    user_id         UUID PRIMARY KEY,
    user_name       VARCHAR(120) NOT NULL,
    user_code       VARCHAR(40)  NOT NULL UNIQUE,
    -- 7대 감사 + Soft Delete
    created_sys     VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at      TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by      VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys     VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at      TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by      VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version         INT          NOT NULL DEFAULT 1,
    deleted_yn      BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at      TIMESTAMPTZ  NULL
);

CREATE INDEX users_deleted_yn_idx ON public.users (deleted_yn) WHERE NOT deleted_yn;

CREATE TRIGGER trg_users_audit BEFORE UPDATE ON public.users
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 2. sys_code_groups — 공통코드 그룹 마스터 (표준 5.2)
-- ---------------------------------------------------------------------------
CREATE TABLE public.sys_code_groups (
    code_group_id           UUID PRIMARY KEY,
    domain_scope_code       VARCHAR(40)  NOT NULL,
    code_group_code         VARCHAR(40)  NOT NULL,
    code_group_name         VARCHAR(120) NOT NULL,
    is_system_readonly_yn   BOOLEAN      NOT NULL DEFAULT FALSE,
    -- 7대 감사 + Soft Delete
    created_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version                 INT          NOT NULL DEFAULT 1,
    deleted_yn              BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at              TIMESTAMPTZ  NULL
);

CREATE UNIQUE INDEX sys_code_groups_code_uq
    ON public.sys_code_groups (domain_scope_code, code_group_code);

CREATE TRIGGER trg_sys_code_groups_audit BEFORE UPDATE ON public.sys_code_groups
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 3. sys_code_details — 공통코드 상세 마스터 (표준 5.2)
-- ---------------------------------------------------------------------------
CREATE TABLE public.sys_code_details (
    code_detail_id          UUID PRIMARY KEY,
    code_group_id           UUID NOT NULL,
    domain_scope_code       VARCHAR(40)  NOT NULL,
    code_detail_code        VARCHAR(40)  NOT NULL,
    code_detail_name        VARCHAR(120) NOT NULL,
    sort_order_count        INT          NOT NULL DEFAULT 0,
    is_system_readonly_yn   BOOLEAN      NOT NULL DEFAULT FALSE,
    -- 7대 감사 + Soft Delete
    created_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version                 INT          NOT NULL DEFAULT 1,
    deleted_yn              BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at              TIMESTAMPTZ  NULL
);

CREATE UNIQUE INDEX sys_code_details_code_uq
    ON public.sys_code_details (domain_scope_code, code_detail_code);

CREATE INDEX sys_code_details_group_idx
    ON public.sys_code_details (code_group_id)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_sys_code_details_audit BEFORE UPDATE ON public.sys_code_details
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 4. storage_file_objects — 파일 원장 (인프라, 표준 5.3 하위 Tier)
--    업무 도메인 ID 없음, sha256_hash 중복 제거
-- ---------------------------------------------------------------------------
CREATE TABLE public.storage_file_objects (
    file_id             UUID PRIMARY KEY,
    sha256_hash         VARCHAR(128) NOT NULL UNIQUE,
    file_size_qty       DECIMAL(12,3) NOT NULL DEFAULT 0,
    media_type_code     VARCHAR(40)  NOT NULL,
    storage_tier_code   VARCHAR(40)  NOT NULL DEFAULT 'ACTIVE',
    storage_url         VARCHAR(500) NULL,
    retention_until_at  TIMESTAMPTZ  NULL,
    -- 7대 감사 + Soft Delete
    created_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version             INT          NOT NULL DEFAULT 1,
    deleted_yn          BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at          TIMESTAMPTZ  NULL
);

CREATE INDEX storage_file_objects_tier_idx
    ON public.storage_file_objects (storage_tier_code)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_storage_file_objects_audit BEFORE UPDATE ON public.storage_file_objects
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 5. captures — 수집항목 (업무 테이블, 표준 5.8 수집 묶음)
--    하루 동안 모은 원천 항목 (사진·문자·통화·링크 등)
-- ---------------------------------------------------------------------------
CREATE TABLE public.captures (
    capture_id          UUID PRIMARY KEY,
    owner_user_id       UUID NOT NULL,
    day_date            DATE NOT NULL,
    source_channel_code VARCHAR(40)  NOT NULL,
    capture_title       VARCHAR(200) NULL,
    body_text           TEXT NULL,
    captured_at         TIMESTAMPTZ NOT NULL DEFAULT CURRENT_TIMESTAMP,
    -- 동기화 메타 (BKL-DATA-003, 1차 최소)
    sync_state_code     VARCHAR(40)  NOT NULL DEFAULT 'SYNCED',
    synced_at           TIMESTAMPTZ  NULL,
    idempotency_hash    VARCHAR(128) NULL,
    -- 7대 감사 + Soft Delete
    created_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version             INT          NOT NULL DEFAULT 1,
    deleted_yn          BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at          TIMESTAMPTZ  NULL
);

-- 타임라인 조회: 소유자+일자+시각 내림차순
CREATE INDEX captures_owner_day_idx
    ON public.captures (owner_user_id, day_date DESC, captured_at DESC)
    WHERE NOT deleted_yn;

-- 채널별 조회
CREATE INDEX captures_owner_channel_idx
    ON public.captures (owner_user_id, source_channel_code)
    WHERE NOT deleted_yn;

-- 멱등성 (중복 수집 방지)
CREATE UNIQUE INDEX captures_idempotency_uq
    ON public.captures (owner_user_id, idempotency_hash)
    WHERE idempotency_hash IS NOT NULL AND NOT deleted_yn;

CREATE TRIGGER trg_captures_audit BEFORE UPDATE ON public.captures
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 6. day_media_attachments — 미디어 첨부 (업무 테이블, 표준 5.3 상위 Tier)
--    사진·동영상 파일과 수집항목의 연결
-- ---------------------------------------------------------------------------
CREATE TABLE public.day_media_attachments (
    attachment_id       UUID PRIMARY KEY,
    owner_user_id       UUID NOT NULL,
    capture_id          UUID NOT NULL,
    file_id             UUID NOT NULL,
    media_type_code     VARCHAR(40)  NOT NULL,
    file_size_qty       DECIMAL(12,3) NOT NULL DEFAULT 0,
    sort_order_count    INT          NOT NULL DEFAULT 0,
    -- 7대 감사 + Soft Delete
    created_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version             INT          NOT NULL DEFAULT 1,
    deleted_yn          BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at          TIMESTAMPTZ  NULL
);

-- 수집항목별 첨부 조회
CREATE INDEX day_media_attachments_capture_idx
    ON public.day_media_attachments (capture_id, sort_order_count)
    WHERE NOT deleted_yn;

-- 소유자별 첨부 조회
CREATE INDEX day_media_attachments_owner_idx
    ON public.day_media_attachments (owner_user_id)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_day_media_attachments_audit BEFORE UPDATE ON public.day_media_attachments
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 7. shared_links — 링크 (업무 테이블, 표준 5.8 수집 묶음)
--    공유받거나 수집한 링크의 상세 정보
-- ---------------------------------------------------------------------------
CREATE TABLE public.shared_links (
    link_id             UUID PRIMARY KEY,
    owner_user_id       UUID NOT NULL,
    capture_id          UUID NOT NULL,
    link_url            VARCHAR(500) NOT NULL,
    link_title          VARCHAR(200) NULL,
    link_description_text TEXT NULL,
    -- 7대 감사 + Soft Delete
    created_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys         VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at          TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by          VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version             INT          NOT NULL DEFAULT 1,
    deleted_yn          BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at          TIMESTAMPTZ  NULL
);

-- 수집항목별 링크 조회 (1:1 또는 1:N)
CREATE INDEX shared_links_capture_idx
    ON public.shared_links (capture_id)
    WHERE NOT deleted_yn;

-- 소유자별 링크 조회
CREATE INDEX shared_links_owner_idx
    ON public.shared_links (owner_user_id)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_shared_links_audit BEFORE UPDATE ON public.shared_links
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 8. snapshots — 스냅샷 (업무 테이블, 표준 5.8 일기·스냅샷 묶음)
--    사용자가 확정한 불변 하루 기록
-- ---------------------------------------------------------------------------
CREATE TABLE public.snapshots (
    snapshot_id             UUID PRIMARY KEY,
    owner_user_id           UUID NOT NULL,
    snapshot_date           DATE NOT NULL,
    snapshot_version_count  INT          NOT NULL DEFAULT 1,
    snapshot_title          VARCHAR(200) NULL,
    snapshot_json           JSONB        NOT NULL DEFAULT '{}',
    summary_text            TEXT NULL,
    -- 7대 감사 + Soft Delete
    created_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version                 INT          NOT NULL DEFAULT 1,
    deleted_yn              BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at              TIMESTAMPTZ  NULL
);

-- 소유자+일자별 스냅샷 조회 (최신 버전)
CREATE INDEX snapshots_owner_date_idx
    ON public.snapshots (owner_user_id, snapshot_date DESC, snapshot_version_count DESC)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_snapshots_audit BEFORE UPDATE ON public.snapshots
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 9. snapshot_versions — 스냅샷 버전 (업무 테이블, 불변 누적)
--    같은 날 재저장 시 버전별 이력 (v1..vN)
-- ---------------------------------------------------------------------------
CREATE TABLE public.snapshot_versions (
    snapshot_version_id     UUID PRIMARY KEY,
    owner_user_id           UUID NOT NULL,
    snapshot_id             UUID NOT NULL,
    snapshot_version_count  INT          NOT NULL,
    snapshot_json           JSONB        NOT NULL DEFAULT '{}',
    summary_text            TEXT NULL,
    -- 7대 감사 + Soft Delete
    created_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys             VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at              TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by              VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version                 INT          NOT NULL DEFAULT 1,
    deleted_yn              BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at              TIMESTAMPTZ  NULL
);

-- 스냅샷별 버전 조회
CREATE INDEX snapshot_versions_snapshot_idx
    ON public.snapshot_versions (snapshot_id, snapshot_version_count DESC)
    WHERE NOT deleted_yn;

CREATE UNIQUE INDEX snapshot_versions_uq
    ON public.snapshot_versions (snapshot_id, snapshot_version_count)
    WHERE NOT deleted_yn;

CREATE TRIGGER trg_snapshot_versions_audit BEFORE UPDATE ON public.snapshot_versions
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- ---------------------------------------------------------------------------
-- 10. ai_generation_jobs — AI 생성 작업 (업무 테이블, 표준 5.5·5.8 AI 묶음)
--     로모 초안 생성 작업 (모드·상태·시도·토큰)
-- ---------------------------------------------------------------------------
CREATE TABLE public.ai_generation_jobs (
    ai_job_id             UUID PRIMARY KEY,
    owner_user_id         UUID NOT NULL,
    ai_mode_code          VARCHAR(40)  NOT NULL,
    job_status_code       VARCHAR(40)  NOT NULL DEFAULT 'QUEUED',
    attempt_count         INT          NOT NULL DEFAULT 0,
    input_summary_hash    VARCHAR(128) NULL,
    output_text           TEXT NULL,
    token_count           INT          NOT NULL DEFAULT 0,
    error_code            VARCHAR(40)  NULL,
    -- 7대 감사 + Soft Delete
    created_sys           VARCHAR(50)  NOT NULL DEFAULT 'API',
    created_at            TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    created_by            VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    updated_sys           VARCHAR(50)  NOT NULL DEFAULT 'API',
    updated_at            TIMESTAMPTZ  NOT NULL DEFAULT CURRENT_TIMESTAMP,
    updated_by            VARCHAR(100) NOT NULL DEFAULT 'SYSTEM',
    version               INT          NOT NULL DEFAULT 1,
    deleted_yn            BOOLEAN      NOT NULL DEFAULT FALSE,
    deleted_at            TIMESTAMPTZ  NULL
);

-- 소유자별 작업 조회 (최신순)
CREATE INDEX ai_generation_jobs_owner_idx
    ON public.ai_generation_jobs (owner_user_id, created_at DESC)
    WHERE NOT deleted_yn;

-- 상태별 조회 (폴링용)
CREATE INDEX ai_generation_jobs_status_idx
    ON public.ai_generation_jobs (job_status_code)
    WHERE NOT deleted_yn AND job_status_code IN ('QUEUED', 'RUNNING');

CREATE TRIGGER trg_ai_generation_jobs_audit BEFORE UPDATE ON public.ai_generation_jobs
    FOR EACH ROW EXECUTE FUNCTION public.fn_audit_update_stamp();

-- +goose Down

DROP TABLE IF EXISTS public.ai_generation_jobs;
DROP TABLE IF EXISTS public.snapshot_versions;
DROP TABLE IF EXISTS public.snapshots;
DROP TABLE IF EXISTS public.shared_links;
DROP TABLE IF EXISTS public.day_media_attachments;
DROP TABLE IF EXISTS public.captures;
DROP TABLE IF EXISTS public.storage_file_objects;
DROP TABLE IF EXISTS public.sys_code_details;
DROP TABLE IF EXISTS public.sys_code_groups;
DROP TABLE IF EXISTS public.users;

DROP FUNCTION IF EXISTS public.fn_audit_update_stamp();