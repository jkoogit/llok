// Command llok-api is the llok API server executable.
//
// 1P-02(Go API 골격)에서 실제 구현을 채웠다: 설정 fail-fast(config.Load),
// 구조화 로그(slog, 비밀값·PII 없음 — cfg.Redacted()), pgx 커넥션 풀(store.Pool),
// GET /health·GET /ready 라우트(httpapi.NewRouter), 우아한 종료(graceful shutdown).
//
// 수집·타임라인 핸들러(1P-04), 초안 핸들러(1P-05), 스냅샷 핸들러(1P-06)는 후속 태스크.
//
// 환경변수: DATABASE_URL(app_user_<env>), PORT(3000), SYS_ENV 등 — .env.example 참고.
// 정책: docs/01.정책/01.결정/02.환경별_설정_및_시크릿관리정책.md
package main

import (
	"context"
	"errors"
	"log/slog"
	"net/http"
	"os"
	"os/signal"
	"syscall"
	"time"

	"github.com/jkoogit/llok/server/internal/config"
	"github.com/jkoogit/llok/server/internal/httpapi"
	"github.com/jkoogit/llok/server/internal/store"
)

func main() {
	// 1. 설정 로드 — 필수 변수 누락/오류 시 fail-fast(시작 거부).
	//    config.Load의 오류 메시지에는 비밀값이 포함되지 않는다.
	cfg, err := config.Load()
	if err != nil {
		slog.Error("config load failed", "err", err)
		os.Exit(1)
	}

	// 2. 구조화 로그 설정(JSON, 레벨은 LLOK_LOG_LEVEL).
	logger := newLogger(cfg.LogLevel)
	slog.SetDefault(logger)
	// 비밀값은 마스킹된 형태만 로그에 남긴다.
	logger.Info("starting llok-api", "config", cfg.Redacted())

	// 3. DB 커넥션 풀 — pgxpool.ParseConfig가 DSN 형식을 검증하므로
	//    잘못된 DATABASE_URL이면 여기서 fail-fast한다(풀은 lazy 연결).
	ctx := context.Background()
	pool, err := store.NewPool(ctx, cfg.DatabaseURL, int32(cfg.DBPoolMax))
	if err != nil {
		logger.Error("db pool init failed", "err", err)
		os.Exit(1)
	}
	defer pool.Close()

	// 4. 라우터 구성 — /health(liveness)·/ready(readiness, DB ping) + 미들웨어.
	handler := httpapi.NewRouter(cfg, pool, logger)

	// 5. HTTP 서버 — 컨테이너 PORT(3000)에서 리스닝.
	srv := &http.Server{
		Addr:              ":" + cfg.Port,
		Handler:           handler,
		ReadHeaderTimeout: 10 * time.Second,
		ReadTimeout:       30 * time.Second,
		WriteTimeout:      30 * time.Second,
		IdleTimeout:       120 * time.Second,
	}

	// 6. 기동 + 우아한 종료(SIGINT/SIGTERM → Shutdown).
	srvErr := make(chan error, 1)
	go func() {
		logger.Info("listening", "addr", srv.Addr, "port", cfg.Port, "sys_env", cfg.SysEnv)
		if err := srv.ListenAndServe(); err != nil && !errors.Is(err, http.ErrServerClosed) {
			srvErr <- err
		}
	}()

	stop := make(chan os.Signal, 1)
	signal.Notify(stop, syscall.SIGINT, syscall.SIGTERM)

	select {
	case err := <-srvErr:
		logger.Error("server error", "err", err)
		os.Exit(1)
	case sig := <-stop:
		logger.Info("shutting down", "signal", sig.String())
		shutdownCtx, cancel := context.WithTimeout(context.Background(), 15*time.Second)
		defer cancel()
		if err := srv.Shutdown(shutdownCtx); err != nil {
			logger.Error("graceful shutdown failed", "err", err)
		}
		logger.Info("server stopped")
	}
}

// newLogger builds a JSON slog.Logger at the given level.
// Unknown/empty levels fall back to info.
func newLogger(level string) *slog.Logger {
	var lvl slog.Level
	switch level {
	case "debug":
		lvl = slog.LevelDebug
	case "warn":
		lvl = slog.LevelWarn
	case "error":
		lvl = slog.LevelError
	default:
		lvl = slog.LevelInfo
	}
	return slog.New(slog.NewJSONHandler(os.Stdout, &slog.HandlerOptions{Level: lvl}))
}
