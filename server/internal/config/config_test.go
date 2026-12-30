package config

import (
	"os"
	"strings"
	"testing"
)

// setEnv is a test helper that sets environment variables for the duration of
// a test and restores the previous values on cleanup.
func setEnv(t *testing.T, kv map[string]string) {
	t.Helper()
	for k, v := range kv {
		t.Setenv(k, v)
	}
}

// validEnv returns a minimal valid environment for Load to succeed.
func validEnv() map[string]string {
	return map[string]string{
		"PORT":         "3000",
		"DATABASE_URL": "postgresql://app_user_dev:secret@127.0.0.1:35432/llok_dev",
		"SYS_ENV":      "dev",
	}
}

func TestLoad_FailsWhenRequiredMissing(t *testing.T) {
	// Clear all required vars, then set none.
	for _, k := range []string{"PORT", "DATABASE_URL", "SYS_ENV"} {
		os.Unsetenv(k)
	}
	_, err := Load()
	if err == nil {
		t.Fatal("expected error when required vars missing, got nil")
	}
	for _, want := range []string{"PORT", "DATABASE_URL", "SYS_ENV"} {
		if !strings.Contains(err.Error(), want) {
			t.Errorf("error should mention %s: %v", want, err)
		}
	}
}

func TestLoad_FailsWhenPortInvalid(t *testing.T) {
	setEnv(t, map[string]string{
		"PORT":         "not-a-number",
		"DATABASE_URL": "postgresql://x@127.0.0.1:5432/db",
		"SYS_ENV":      "dev",
	})
	_, err := Load()
	if err == nil || !strings.Contains(err.Error(), "PORT") {
		t.Fatalf("expected PORT validation error, got %v", err)
	}
}

func TestLoad_FailsWhenPortOutOfRange(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("PORT", "70000")
	_, err := Load()
	if err == nil || !strings.Contains(err.Error(), "PORT") {
		t.Fatalf("expected PORT range error, got %v", err)
	}
}

func TestLoad_FailsWhenSysEnvInvalid(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("SYS_ENV", "production")
	_, err := Load()
	if err == nil || !strings.Contains(err.Error(), "SYS_ENV") {
		t.Fatalf("expected SYS_ENV validation error, got %v", err)
	}
}

func TestLoad_SucceedsWithValidEnv(t *testing.T) {
	setEnv(t, validEnv())
	c, err := Load()
	if err != nil {
		t.Fatalf("expected success, got error: %v", err)
	}
	if c.Port != "3000" {
		t.Errorf("Port = %q, want 3000", c.Port)
	}
	if c.SysEnv != "dev" {
		t.Errorf("SysEnv = %q, want dev", c.SysEnv)
	}
	if c.DatabaseURL == "" {
		t.Error("DatabaseURL should be set")
	}
}

func TestLoad_Defaults(t *testing.T) {
	setEnv(t, validEnv())
	c, err := Load()
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if c.TrustProxy {
		t.Error("TrustProxy should default to false")
	}
	if len(c.AllowedHosts) != 2 || c.AllowedHosts[0] != "localhost" {
		t.Errorf("AllowedHosts default = %v, want [localhost 127.0.0.1]", c.AllowedHosts)
	}
	if c.DBPoolMax != 10 {
		t.Errorf("DBPoolMax = %d, want 10", c.DBPoolMax)
	}
	if c.LogLevel != "info" {
		t.Errorf("LogLevel = %q, want info", c.LogLevel)
	}
	if c.TZ != "Asia/Seoul" {
		t.Errorf("TZ = %q, want Asia/Seoul", c.TZ)
	}
}

func TestLoad_ParsesTrustProxy(t *testing.T) {
	for _, v := range []string{"1", "true", "TRUE", "yes", "on"} {
		setEnv(t, validEnv())
		t.Setenv("TRUST_PROXY", v)
		c, err := Load()
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if !c.TrustProxy {
			t.Errorf("TRUST_PROXY=%q should parse as true", v)
		}
	}
	for _, v := range []string{"0", "false", "no", "off"} {
		setEnv(t, validEnv())
		t.Setenv("TRUST_PROXY", v)
		c, err := Load()
		if err != nil {
			t.Fatalf("unexpected error: %v", err)
		}
		if c.TrustProxy {
			t.Errorf("TRUST_PROXY=%q should parse as false", v)
		}
	}
}

func TestLoad_ParsesLists(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("ALLOWED_HOSTS", "devllok.moabona.com, localhost,127.0.0.1")
	t.Setenv("CORS_ALLOWED_ORIGINS", "https://devllok.moabona.com")
	c, err := Load()
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if len(c.AllowedHosts) != 3 {
		t.Errorf("AllowedHosts = %v, want 3 items", c.AllowedHosts)
	}
	if len(c.CORSAllowedOrigins) != 1 || c.CORSAllowedOrigins[0] != "https://devllok.moabona.com" {
		t.Errorf("CORSAllowedOrigins = %v", c.CORSAllowedOrigins)
	}
}

func TestLoad_ParsesDBPoolMax(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("DB_POOL_MAX", "25")
	c, err := Load()
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	if c.DBPoolMax != 25 {
		t.Errorf("DBPoolMax = %d, want 25", c.DBPoolMax)
	}
}

func TestLoad_FailsWhenLogLevelInvalid(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("LLOK_LOG_LEVEL", "verbose")
	_, err := Load()
	if err == nil || !strings.Contains(err.Error(), "LLOK_LOG_LEVEL") {
		t.Fatalf("expected LLOK_LOG_LEVEL error, got %v", err)
	}
}

func TestRedacted_MasksSecrets(t *testing.T) {
	setEnv(t, validEnv())
	t.Setenv("LOMO_API_KEY", "sk-jkws-supersecretvalue123")
	t.Setenv("AUTH_JWT_SECRET", "jwt-secret-value-abcdef")
	c, err := Load()
	if err != nil {
		t.Fatalf("unexpected error: %v", err)
	}
	r := c.Redacted()
	// Secrets must not appear in full.
	if strings.Contains(r, "supersecretvalue123") {
		t.Error("Redacted() leaked LOMO_API_KEY")
	}
	if strings.Contains(r, "jwt-secret-value-abcdef") {
		t.Error("Redacted() leaked AUTH_JWT_SECRET")
	}
	// The DSN password must not appear.
	if strings.Contains(r, "secret@127.0.0.1") {
		t.Error("Redacted() leaked DATABASE_URL password")
	}
	// Non-secret fields should be visible.
	if !strings.Contains(r, "sys_env=dev") {
		t.Error("Redacted() should include sys_env")
	}
	if !strings.Contains(r, "port=3000") {
		t.Error("Redacted() should include port")
	}
}

func TestMaskSecret(t *testing.T) {
	cases := []struct {
		in   string
		want string
	}{
		{"", "(empty)"},
		{"abc", "***"},          // too short to reveal
		{"abcd", "***"},         // exactly keep length -> fully masked
		{"abcdefgh", "abcd***"}, // keep prefix 4
	}
	for _, tc := range cases {
		if got := maskSecret(tc.in); got != tc.want {
			t.Errorf("maskSecret(%q) = %q, want %q", tc.in, got, tc.want)
		}
	}
}

func TestParseBool(t *testing.T) {
	if !parseBool("1", false) {
		t.Error(`parseBool("1") should be true`)
	}
	if parseBool("0", true) {
		t.Error(`parseBool("0") should be false`)
	}
	// unrecognized value -> returns the default
	if !parseBool("maybe", true) {
		t.Error(`parseBool("maybe", true) should return def=true`)
	}
	if parseBool("maybe", false) {
		t.Error(`parseBool("maybe", false) should return def=false`)
	}
}

func TestParseList(t *testing.T) {
	got := parseList(" a , b ,, c ")
	if len(got) != 3 || got[0] != "a" || got[1] != "b" || got[2] != "c" {
		t.Errorf("parseList = %v, want [a b c]", got)
	}
	if len(parseList("")) != 0 {
		t.Error("parseList(\"\") should be empty")
	}
}
