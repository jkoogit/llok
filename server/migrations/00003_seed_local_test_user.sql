-- +goose Up

-- =============================================================================
-- 1P-01: 시드 데이터 (로컬 테스트 사용자 + 최소 공통코드)
--
-- 1차는 고정 로컬 테스트 사용자 1명 (보스 인터뷰 Q3 확정).
-- UUID v7은 앱 계층 채번이 원칙이나, 시드는 마이그레이션(ops_migrator_dev)에서
-- gen_random_uuid()로 생성한다 (PG13+ 내장, v4지만 시드용 허용).
-- =============================================================================

-- ---------------------------------------------------------------------------
-- 로컬 테스트 사용자 (1차 고정)
-- ---------------------------------------------------------------------------
INSERT INTO public.users (user_id, user_name, user_code, created_sys, created_by, updated_sys, updated_by)
VALUES (
    gen_random_uuid(),
    '로컬 테스트 사용자',
    'LOCAL_TEST',
    'MIGRATION',
    'SYSTEM',
    'MIGRATION',
    'SYSTEM'
)
ON CONFLICT (user_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 그룹 (표준 5.2 domain_scope_code)
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_groups (code_group_id, domain_scope_code, code_group_code, code_group_name, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), 'COLLECT',  'SOURCE_CHANNEL', '수집 출처 채널',     TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'COLLECT',  'MEDIA_TYPE',     '미디어 유형',         TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'TIMELINE', 'CATEGORY',       '타임라인 카테고리',   TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'AI',       'AI_MODE',        'AI 모드',             TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'AI',       'JOB_STATUS',     'AI 작업 상태',        TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'SYNC',     'SYNC_STATE',     '동기화 상태',         TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), 'STORAGE',  'STORAGE_TIER',   '저장 티어',           TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_group_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — 수집 출처 채널
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'PHOTO',          '사진',           10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'VIDEO',          '동영상',         20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'SMS',           '문자',           30, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'CALL',           '통화',           40, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'CALL_RECORDING', '통화녹음',       50, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'MAIL',           '메일',           60, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'SNS',            'SNS',            70, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'YOUTUBE',        '유튜브',         80, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='SOURCE_CHANNEL'), 'COLLECT', 'LINK',           '링크',           90, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — 미디어 유형
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='MEDIA_TYPE'), 'COLLECT', 'IMAGE', '사진', 10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='COLLECT' AND code_group_code='MEDIA_TYPE'), 'COLLECT', 'VIDEO', '동영상', 20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — AI 모드
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='AI_MODE'), 'AI', 'LOMO', '로모', 10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='AI_MODE'), 'AI', 'BYOK', 'BYOK', 20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='AI_MODE'), 'AI', 'NONE', '없음', 30, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — AI 작업 상태
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='JOB_STATUS'), 'AI', 'QUEUED',  '대기',   10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='JOB_STATUS'), 'AI', 'RUNNING', '실행중', 20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='JOB_STATUS'), 'AI', 'DONE',    '완료',   30, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='AI' AND code_group_code='JOB_STATUS'), 'AI', 'FAILED',  '실패',   40, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — 동기화 상태
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='SYNC' AND code_group_code='SYNC_STATE'), 'SYNC', 'PENDING', '대기',     10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='SYNC' AND code_group_code='SYNC_STATE'), 'SYNC', 'SYNCING', '동기화중', 20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='SYNC' AND code_group_code='SYNC_STATE'), 'SYNC', 'SYNCED',  '완료',     30, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='SYNC' AND code_group_code='SYNC_STATE'), 'SYNC', 'FAILED',  '실패',     40, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- ---------------------------------------------------------------------------
-- 공통코드 상세 — 저장 티어
-- ---------------------------------------------------------------------------
INSERT INTO public.sys_code_details (code_detail_id, code_group_id, domain_scope_code, code_detail_code, code_detail_name, sort_order_count, is_system_readonly_yn, created_sys, created_by, updated_sys, updated_by)
VALUES
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='STORAGE' AND code_group_code='STORAGE_TIER'), 'STORAGE', 'ACTIVE',   '활성',   10, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM'),
    (gen_random_uuid(), (SELECT code_group_id FROM public.sys_code_groups WHERE domain_scope_code='STORAGE' AND code_group_code='STORAGE_TIER'), 'STORAGE', 'ARCHIVED', '보관',   20, TRUE, 'MIGRATION', 'SYSTEM', 'MIGRATION', 'SYSTEM')
ON CONFLICT (domain_scope_code, code_detail_code) DO NOTHING;

-- +goose Down

DELETE FROM public.sys_code_details
    WHERE domain_scope_code IN ('COLLECT', 'AI', 'SYNC', 'STORAGE')
      AND is_system_readonly_yn = TRUE;

DELETE FROM public.sys_code_groups
    WHERE domain_scope_code IN ('COLLECT', 'TIMELINE', 'AI', 'SYNC', 'STORAGE')
      AND is_system_readonly_yn = TRUE;

DELETE FROM public.users
    WHERE user_code = 'LOCAL_TEST';