// Package httpapi holds the llok API HTTP handlers and routing.
//
// 1P-02(Go API 골격)에서 채운 부분: GET /health(liveness)·GET /ready(readiness,
// DB ping) 라우트, 표준 net/http 라우터(Go 1.22+ 메서드 패턴), 미들웨어 —
// recovery·구조화 로그(비밀값·PII 없음)·TRUST_PROXY·ALLOWED_HOSTS·CORS.
//
// 수집·타임라인 핸들러(1P-04), 초안 핸들러(1P-05), 스냅샷 핸들러(1P-06),
// gzip 요청/응답 — 는 후속 태스크에서 채운다.
//
// 에러 응답 표준·민감정보 마스킹 로그 준수(builder-code 체크리스트 참고).
package httpapi

import (
	"context"
	"encoding/json"
	"log/slog"
	"net"
	"net/http"
	"strings"
	"time"

	"github.com/jkoogit/llok/server/internal/config"
)

// ReadyChecker reports whether a dependency (the database) is reachable.
// Implemented by store.Pool; a test double is used in unit tests.
type ReadyChecker interface {
	Ready(ctx context.Context) error
}

// NewRouter builds the llok API HTTP handler: routes plus middleware.
//
// Middleware order (outermost first): recovery → logging → trustProxy →
// allowedHosts → cors → mux. ready may be nil (then /ready reports the
// dependency as unavailable); in production cmd/llok-api passes store.Pool.
func NewRouter(cfg config.Config, ready ReadyChecker, logger *slog.Logger) http.Handler {
	mux := http.NewServeMux()
	mux.HandleFunc("GET /health", handleHealth)
	mux.HandleFunc("GET /ready", handleReady(ready))

	var h http.Handler = mux
	h = recoveryMiddleware(logger, h)
	h = loggingMiddleware(cfg, logger, h)
	h = trustProxyMiddleware(cfg, h)
	h = allowedHostsMiddleware(cfg, h)
	h = corsMiddleware(cfg, h)
	return h
}

// handleHealth is the liveness endpoint: it reports the process is up. It does
// NOT touch the database, so a DB outage never makes /health fail (which would
// trigger needless restarts).
func handleHealth(w http.ResponseWriter, r *http.Request) {
	writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
}

// handleReady returns the readiness endpoint: it pings the database and reports
// 200 when reachable, 503 otherwise.
func handleReady(ready ReadyChecker) http.HandlerFunc {
	return func(w http.ResponseWriter, r *http.Request) {
		if ready == nil {
			writeJSON(w, http.StatusServiceUnavailable, map[string]string{"status": "unavailable"})
			return
		}
		if err := ready.Ready(r.Context()); err != nil {
			writeJSON(w, http.StatusServiceUnavailable, map[string]string{"status": "unavailable"})
			return
		}
		writeJSON(w, http.StatusOK, map[string]string{"status": "ok"})
	}
}

// writeJSON writes a JSON response with the given status code.
func writeJSON(w http.ResponseWriter, status int, v any) {
	w.Header().Set("Content-Type", "application/json; charset=utf-8")
	w.WriteHeader(status)
	_ = json.NewEncoder(w).Encode(v)
}

// --- middleware ---

// statusWriter captures the response status and byte count for logging.
type statusWriter struct {
	http.ResponseWriter
	status int
	bytes  int
}

func (w *statusWriter) WriteHeader(code int) {
	w.status = code
	w.ResponseWriter.WriteHeader(code)
}

func (w *statusWriter) Write(b []byte) (int, error) {
	if w.status == 0 {
		w.status = http.StatusOK
	}
	n, err := w.ResponseWriter.Write(b)
	w.bytes += n
	return n, err
}

// recoveryMiddleware converts a panic in a downstream handler into a 500
// response instead of crashing the process.
func recoveryMiddleware(logger *slog.Logger, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		defer func() {
			if rec := recover(); rec != nil {
				logger.Error("panic recovered", "err", rec, "path", r.URL.Path)
				writeJSON(w, http.StatusInternalServerError, map[string]string{"status": "error"})
			}
		}()
		next.ServeHTTP(w, r)
	})
}

// loggingMiddleware logs each request (method, path, status, duration, client
// IP) as structured key-value pairs. It never logs secrets or query strings
// (which may carry PII).
func loggingMiddleware(cfg config.Config, logger *slog.Logger, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		start := time.Now()
		sw := &statusWriter{ResponseWriter: w}
		next.ServeHTTP(sw, r)
		logger.Info("request",
			"method", r.Method,
			"path", r.URL.Path,
			"status", sw.status,
			"bytes", sw.bytes,
			"duration_ms", time.Since(start).Milliseconds(),
			"client_ip", clientIP(r, cfg),
		)
	})
}

// trustProxyMiddleware, when TRUST_PROXY is enabled, adopts the client IP and
// scheme advertised by the reverse proxy (Cloudflare Tunnel) via
// X-Forwarded-For / X-Forwarded-Proto. When disabled, headers are ignored and
// the direct peer address is used (see clientIP).
func trustProxyMiddleware(cfg config.Config, next http.Handler) http.Handler {
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		if cfg.TrustProxy {
			if xff := r.Header.Get("X-Forwarded-For"); xff != "" {
				// The leftmost address is the original client.
				client := strings.TrimSpace(strings.Split(xff, ",")[0])
				if ip := net.ParseIP(client); ip != nil {
					r.Header.Set("X-Real-IP", ip.String())
				}
			}
			if proto := strings.TrimSpace(r.Header.Get("X-Forwarded-Proto")); proto != "" {
				r.Header.Set("X-Real-Proto", proto)
			}
		}
		next.ServeHTTP(w, r)
	})
}

// allowedHostsMiddleware rejects requests whose Host header is not in the
// configured allow-list (403), mitigating host-header injection.
func allowedHostsMiddleware(cfg config.Config, next http.Handler) http.Handler {
	allowed := make(map[string]struct{}, len(cfg.AllowedHosts))
	for _, h := range cfg.AllowedHosts {
		allowed[strings.ToLower(h)] = struct{}{}
	}
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		host := r.Host
		if h, _, err := net.SplitHostPort(host); err == nil {
			host = h
		}
		if _, ok := allowed[strings.ToLower(host)]; !ok {
			writeJSON(w, http.StatusForbidden, map[string]string{"status": "forbidden"})
			return
		}
		next.ServeHTTP(w, r)
	})
}

// corsMiddleware adds Cross-Origin Resource Sharing headers for origins in the
// allow-list and answers OPTIONS preflight requests. Origins not listed get no
// CORS headers (the browser blocks them).
func corsMiddleware(cfg config.Config, next http.Handler) http.Handler {
	allowed := make(map[string]struct{}, len(cfg.CORSAllowedOrigins))
	for _, o := range cfg.CORSAllowedOrigins {
		allowed[strings.ToLower(o)] = struct{}{}
	}
	return http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {
		origin := r.Header.Get("Origin")
		if origin != "" {
			if _, ok := allowed[strings.ToLower(origin)]; ok {
				w.Header().Set("Access-Control-Allow-Origin", origin)
				w.Header().Set("Vary", "Origin")
				w.Header().Set("Access-Control-Allow-Methods", "GET, POST, PUT, PATCH, DELETE, OPTIONS")
				w.Header().Set("Access-Control-Allow-Headers", "Content-Type, Authorization")
				w.Header().Set("Access-Control-Max-Age", "600")
			}
		}
		if r.Method == http.MethodOptions {
			w.WriteHeader(http.StatusNoContent)
			return
		}
		next.ServeHTTP(w, r)
	})
}

// clientIP returns the best-effort client IP. With TRUST_PROXY enabled it uses
// the X-Real-IP set by trustProxyMiddleware (falling back to X-Forwarded-For);
// otherwise it uses the direct peer address.
func clientIP(r *http.Request, cfg config.Config) string {
	if cfg.TrustProxy {
		if ip := r.Header.Get("X-Real-IP"); ip != "" {
			return ip
		}
		if xff := r.Header.Get("X-Forwarded-For"); xff != "" {
			if client := strings.TrimSpace(strings.Split(xff, ",")[0]); client != "" {
				return client
			}
		}
	}
	if host, _, err := net.SplitHostPort(r.RemoteAddr); err == nil {
		return host
	}
	return r.RemoteAddr
}

// compile-time assertion: statusWriter implements http.ResponseWriter.
var _ http.ResponseWriter = (*statusWriter)(nil)
