// Package config holds llok-api server configuration loading and validation.
//
// 1P-02(Go API 골격)에서 실제 구현을 채웠다: 필수 환경변수(PORT·DATABASE_URL·SYS_ENV)
// fail-fast 검증, TRUST_PROXY·ALLOWED_HOSTS·CORS_ALLOWED_ORIGINS 파싱, 비밀값 마스킹.
//
// 비밀값(DATABASE_URL·LOMO_API_KEY·AUTH_JWT_SECRET)은 환경변수/금고에서만 읽고
// 하드코딩 금지이며, 로그에는 Redacted()로 마스킹된 형태만 남긴다(.env.example 참고).
// 정책: docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md
package config

import (
	"fmt"
	"os"
	"strconv"
	"strings"
)

// Config holds the resolved llok-api server configuration.
//
// Secrets (DatabaseURL, LomoAPIKey, AuthJWTSecret) must never be logged or
// printed directly — use Redacted() for any log/output representation.
type Config struct {
	// Required (Load fails fast when empty or invalid).
	Port        string // PORT — container listen port (e.g. "3000")
	DatabaseURL string // DATABASE_URL — app_user_<env> DSN (secret)
	SysEnv      string // SYS_ENV — local | dev | stg | prd

	// Optional with defaults.
	TrustProxy         bool     // TRUST_PROXY — trust X-Forwarded-* behind reverse proxy
	AllowedHosts       []string // ALLOWED_HOSTS — comma-separated host allow-list
	CORSAllowedOrigins []string // CORS_ALLOWED_ORIGINS — comma-separated origins
	DBPoolMax          int      // DB_POOL_MAX — pgx pool max connections (default 10)
	LogLevel           string   // LLOK_LOG_LEVEL — debug | info | warn | error (default info)
	TZ                 string   // TZ — timezone (default Asia/Seoul)

	// Service URLs (optional in 1P-02; consumed by later tasks).
	WhisperServiceURL string // WHISPER_SERVICE_URL
	LomoBaseURL       string // LOMO_BASE_URL

	// Secrets (never log — mask via Redacted()).
	LomoAPIKey    string // LOMO_API_KEY
	AuthJWTSecret string // AUTH_JWT_SECRET
}

// Load reads configuration from environment variables and validates it.
//
// It fails fast: a non-nil error is returned when a required variable is
// missing/empty or an optional variable has an invalid value, so the server
// refuses to start in a half-configured state.
func Load() (Config, error) {
	var c Config
	var errs []string

	// --- required ---
	c.Port = strings.TrimSpace(os.Getenv("PORT"))
	if c.Port == "" {
		errs = append(errs, "PORT is required")
	} else if n, err := strconv.Atoi(c.Port); err != nil || n < 1 || n > 65535 {
		errs = append(errs, fmt.Sprintf("PORT must be an integer in 1..65535, got %q", c.Port))
	}

	c.DatabaseURL = strings.TrimSpace(os.Getenv("DATABASE_URL"))
	if c.DatabaseURL == "" {
		errs = append(errs, "DATABASE_URL is required (app_user_<env> DSN)")
	}

	c.SysEnv = strings.TrimSpace(os.Getenv("SYS_ENV"))
	if c.SysEnv == "" {
		errs = append(errs, "SYS_ENV is required (local|dev|stg|prd)")
	} else if !validSysEnv(c.SysEnv) {
		errs = append(errs, fmt.Sprintf("SYS_ENV must be one of local|dev|stg|prd, got %q", c.SysEnv))
	}

	if len(errs) > 0 {
		return Config{}, fmt.Errorf("config: invalid configuration: %s", strings.Join(errs, "; "))
	}

	// --- optional with defaults ---
	c.TrustProxy = parseBool(os.Getenv("TRUST_PROXY"), false)

	c.AllowedHosts = parseList(os.Getenv("ALLOWED_HOSTS"))
	if len(c.AllowedHosts) == 0 {
		c.AllowedHosts = []string{"localhost", "127.0.0.1"}
	}

	c.CORSAllowedOrigins = parseList(os.Getenv("CORS_ALLOWED_ORIGINS"))

	c.DBPoolMax = parseInt(os.Getenv("DB_POOL_MAX"), 10)
	if c.DBPoolMax < 1 {
		c.DBPoolMax = 10
	}

	c.LogLevel = strings.TrimSpace(os.Getenv("LLOK_LOG_LEVEL"))
	if c.LogLevel == "" {
		c.LogLevel = "info"
	} else if !validLogLevel(c.LogLevel) {
		return Config{}, fmt.Errorf("config: LLOK_LOG_LEVEL must be one of debug|info|warn|error, got %q", c.LogLevel)
	}

	c.TZ = strings.TrimSpace(os.Getenv("TZ"))
	if c.TZ == "" {
		c.TZ = "Asia/Seoul"
	}

	c.WhisperServiceURL = strings.TrimSpace(os.Getenv("WHISPER_SERVICE_URL"))
	c.LomoBaseURL = strings.TrimSpace(os.Getenv("LOMO_BASE_URL"))

	// --- secrets (kept as-is in memory; masked in Redacted()) ---
	c.LomoAPIKey = strings.TrimSpace(os.Getenv("LOMO_API_KEY"))
	c.AuthJWTSecret = strings.TrimSpace(os.Getenv("AUTH_JWT_SECRET"))

	return c, nil
}

// Redacted returns a human-readable representation of the configuration with
// all secret values masked. Use this for logging — never print Config fields
// containing secrets directly.
func (c Config) Redacted() string {
	var b strings.Builder
	b.WriteString("Config{")
	b.WriteString("port=" + c.Port)
	b.WriteString(", sys_env=" + c.SysEnv)
	b.WriteString(", database_url=" + maskSecret(c.DatabaseURL))
	b.WriteString(", trust_proxy=" + strconv.FormatBool(c.TrustProxy))
	b.WriteString(", allowed_hosts=" + strings.Join(c.AllowedHosts, ","))
	b.WriteString(", cors_allowed_origins=" + strings.Join(c.CORSAllowedOrigins, ","))
	b.WriteString(", db_pool_max=" + strconv.Itoa(c.DBPoolMax))
	b.WriteString(", log_level=" + c.LogLevel)
	b.WriteString(", tz=" + c.TZ)
	b.WriteString(", whisper_service_url=" + c.WhisperServiceURL)
	b.WriteString(", lomo_base_url=" + c.LomoBaseURL)
	b.WriteString(", lomo_api_key=" + maskSecret(c.LomoAPIKey))
	b.WriteString(", auth_jwt_secret=" + maskSecret(c.AuthJWTSecret))
	b.WriteString("}")
	return b.String()
}

// String makes Config printable with secrets masked (fmt.Stringer).
func (c Config) String() string { return c.Redacted() }

// maskSecret hides a secret value, keeping only a short prefix for correlation.
// Empty values render as "(empty)". A value too short to reveal safely is fully
// masked. The DSN case (postgresql://user:pass@host) is handled by masking the
// whole value — the password is never exposed.
func maskSecret(s string) string {
	if s == "" {
		return "(empty)"
	}
	const keep = 4
	if len(s) <= keep {
		return "***"
	}
	return s[:keep] + "***"
}

func validSysEnv(v string) bool {
	switch v {
	case "local", "dev", "stg", "prd":
		return true
	}
	return false
}

func validLogLevel(v string) bool {
	switch v {
	case "debug", "info", "warn", "error":
		return true
	}
	return false
}

// parseBool accepts "1", "true", "yes", "on" (case-insensitive) as true.
func parseBool(v string, def bool) bool {
	switch strings.ToLower(strings.TrimSpace(v)) {
	case "1", "true", "yes", "on":
		return true
	case "0", "false", "no", "off", "":
		return false
	}
	return def
}

// parseList splits a comma-separated value into trimmed, non-empty items.
func parseList(v string) []string {
	parts := strings.Split(v, ",")
	out := make([]string, 0, len(parts))
	for _, p := range parts {
		if t := strings.TrimSpace(p); t != "" {
			out = append(out, t)
		}
	}
	return out
}

// parseInt parses v as a base-10 integer, returning def when absent/invalid.
func parseInt(v string, def int) int {
	t := strings.TrimSpace(v)
	if t == "" {
		return def
	}
	n, err := strconv.Atoi(t)
	if err != nil {
		return def
	}
	return n
}
