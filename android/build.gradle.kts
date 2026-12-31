// 루트 프로젝트 빌드 파일 — 플러그인 선언만 (버전은 libs.versions.toml 카탈로그 관리)
plugins {
    alias(libs.plugins.android.application) apply false
    alias(libs.plugins.kotlin.android) apply false
}
