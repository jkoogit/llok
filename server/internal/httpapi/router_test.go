package httpapi

import (
	"context"
	"encoding/json"
	"errors"
	"io"
	"log/slog"
	"net/http"
	"net/http/httptest"
	"testing"

	"github.com/jkoogit/llok/server/internal/config"
)

// fakeReady is a test double for ReadyChecker.
type fakeReady struct {
	err error
}

func (f fakeReady) Ready(ctx context.Context) error { return f.err }

// testConfig returns a config suitable for router tests.
func testConfig() config.Config {
	return config.Config{
		Port:               "3000",
		DatabaseURL:        "postgresql://x@127.0.0.1:5432/db",
		SysEnv:             "dev",
		TrustProxy:         true,
		AllowedHosts:       []string{"devllok.moabona.com", "localhost", "127.0.0.1"},
		CORSAllowedOrigins: []string{"https://devllok.moabona.com"},
		DBPoolMax:          10,
		LogLevel:           "info",
		TZ:                 "Asia/Seoul",
	}
}

func discardLogger() *slog.Logger {
	return slog.New(slog.NewTextHandler(io.Discard, nil))
}

func TestHealth_ReturnsOK(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "devllok.moabona.com"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", rec.Code)
	}
	var body map[string]string
	if err := json.Unmarshal(rec.Body.Bytes(), &body); err != nil {
		t.Fatalf("decode body: %v", err)
	}
	if body["status"] != "ok" {
		t.Errorf("status = %q, want ok", body["status"])
	}
	if ct := rec.Header().Get("Content-Type"); ct == "" {
		t.Error("Content-Type should be set")
	}
}

func TestReady_OKWhenDBReachable(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{err: nil}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/ready", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", rec.Code)
	}
}

func TestReady_503WhenDBUnreachable(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{err: errors.New("db down")}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/ready", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusServiceUnavailable {
		t.Fatalf("status = %d, want 503", rec.Code)
	}
}

func TestReady_503WhenCheckerNil(t *testing.T) {
	h := NewRouter(testConfig(), nil, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/ready", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusServiceUnavailable {
		t.Fatalf("status = %d, want 503", rec.Code)
	}
}

func TestAllowedHosts_RejectsUnknownHost(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "evil.example.com"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusForbidden {
		t.Fatalf("status = %d, want 403", rec.Code)
	}
}

func TestAllowedHosts_AcceptsKnownHostWithPort(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "localhost:38070"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", rec.Code)
	}
}

func TestCORS_AllowedOriginGetsHeaders(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "devllok.moabona.com"
	req.Header.Set("Origin", "https://devllok.moabona.com")
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if got := rec.Header().Get("Access-Control-Allow-Origin"); got != "https://devllok.moabona.com" {
		t.Errorf("Allow-Origin = %q", got)
	}
}

func TestCORS_DisallowedOriginNoHeaders(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "devllok.moabona.com"
	req.Header.Set("Origin", "https://evil.example.com")
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if got := rec.Header().Get("Access-Control-Allow-Origin"); got != "" {
		t.Errorf("Allow-Origin should be empty for disallowed origin, got %q", got)
	}
}

func TestCORS_PreflightReturns204(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodOptions, "/health", nil)
	req.Host = "devllok.moabona.com"
	req.Header.Set("Origin", "https://devllok.moabona.com")
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusNoContent {
		t.Fatalf("status = %d, want 204", rec.Code)
	}
}

func TestTrustProxy_ClientIPFromForwardedFor(t *testing.T) {
	cfg := testConfig()
	cfg.TrustProxy = true
	h := NewRouter(cfg, fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "localhost"
	req.RemoteAddr = "10.0.0.1:1234"
	req.Header.Set("X-Forwarded-For", "203.0.113.5, 70.41.3.18")
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusOK {
		t.Fatalf("status = %d, want 200", rec.Code)
	}
	// trustProxyMiddleware should have set X-Real-IP to the leftmost client.
	if got := req.Header.Get("X-Real-IP"); got != "203.0.113.5" {
		t.Errorf("X-Real-IP = %q, want 203.0.113.5", got)
	}
}

func TestTrustProxy_DisabledIgnoresForwardedFor(t *testing.T) {
	cfg := testConfig()
	cfg.TrustProxy = false
	h := NewRouter(cfg, fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/health", nil)
	req.Host = "localhost"
	req.Header.Set("X-Forwarded-For", "203.0.113.5")
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if got := req.Header.Get("X-Real-IP"); got != "" {
		t.Errorf("X-Real-IP should be unset when TrustProxy=false, got %q", got)
	}
}

func TestRecovery_PanicBecomes500(t *testing.T) {
	// Build a mux with a panicking handler wrapped by the middleware chain.
	cfg := testConfig()
	mux := http.NewServeMux()
	mux.HandleFunc("GET /boom", func(w http.ResponseWriter, r *http.Request) {
		panic("test panic")
	})
	var h http.Handler = mux
	h = recoveryMiddleware(discardLogger(), h)
	h = loggingMiddleware(cfg, discardLogger(), h)

	req := httptest.NewRequest(http.MethodGet, "/boom", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusInternalServerError {
		t.Fatalf("status = %d, want 500", rec.Code)
	}
}

func TestMethodMismatch_405(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodPost, "/health", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	// Go 1.22 ServeMux returns 405 for a known path with the wrong method.
	if rec.Code != http.StatusMethodNotAllowed {
		t.Fatalf("status = %d, want 405", rec.Code)
	}
}

func TestNotFound_404(t *testing.T) {
	h := NewRouter(testConfig(), fakeReady{}, discardLogger())
	req := httptest.NewRequest(http.MethodGet, "/nope", nil)
	req.Host = "localhost"
	rec := httptest.NewRecorder()

	h.ServeHTTP(rec, req)

	if rec.Code != http.StatusNotFound {
		t.Fatalf("status = %d, want 404", rec.Code)
	}
}
