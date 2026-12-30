package store

import (
	"context"
	"fmt"
	"time"

	"github.com/jackc/pgx/v5/pgxpool"
)

// Pool wraps a pgx connection pool for the llok database.
//
// The runtime always connects as app_user_<env> (DML-only) via DATABASE_URL.
// DDL/migrations use ops_migrator_<env> (DB_OPS_URL) through llok-migrate,
// never this pool.
type Pool struct {
	pool *pgxpool.Pool
}

// NewPool creates a pgx connection pool from a DSN.
//
// pgxpool.ParseConfig validates the DSN format, so an invalid DATABASE_URL
// fails fast here (before the server starts listening). The pool itself is
// lazy — it does not connect until the first query or Ping.
//
// maxConns <= 0 leaves the pgx default in place.
func NewPool(ctx context.Context, dsn string, maxConns int32) (*Pool, error) {
	if dsn == "" {
		return nil, fmt.Errorf("store: DSN is required (DATABASE_URL)")
	}
	cfg, err := pgxpool.ParseConfig(dsn)
	if err != nil {
		// Do not wrap the raw error: it may echo the DSN (secret). Report
		// only that parsing failed.
		return nil, fmt.Errorf("store: parse DATABASE_URL: invalid DSN format")
	}
	if maxConns > 0 {
		cfg.MaxConns = maxConns
	}
	pool, err := pgxpool.NewWithConfig(ctx, cfg)
	if err != nil {
		return nil, fmt.Errorf("store: create pool: %w", err)
	}
	return &Pool{pool: pool}, nil
}

// Ready pings the database with a short timeout. It returns nil when the DB is
// reachable, otherwise an error. Used by the /ready endpoint (readiness).
func (p *Pool) Ready(ctx context.Context) error {
	ctx, cancel := context.WithTimeout(ctx, 2*time.Second)
	defer cancel()
	if err := p.pool.Ping(ctx); err != nil {
		return fmt.Errorf("store: db ping failed")
	}
	return nil
}

// Close releases the pool resources.
func (p *Pool) Close() {
	p.pool.Close()
}
