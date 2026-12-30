// Command llok-migrate runs database migrations with goose (pressly/goose/v3).
//
// Usage:
//
//	llok-migrate up        — Apply all pending migrations
//	llok-migrate down      — Revert the last migration
//	llok-migrate status    — Show migration status
//	llok-migrate down-to N — Revert to version N
//
// Connection: reads DB_OPS_URL (ops_migrator_<env>) from environment.
// The app runtime role (app_user_<env>, DATABASE_URL) must NEVER be used here.
//
// Migration history: db_ops.goose_db_version
// Standard: docs/02.설계/07.데이터/00.데이터표준정의서.md §5.9
package main

import (
	"context"
	"database/sql"
	"fmt"
	"log"
	"os"
	"strconv"
	"time"

	_ "github.com/jackc/pgx/v5/stdlib"
	"github.com/pressly/goose/v3"

	"github.com/jkoogit/llok/server/migrations"
)

func main() {
	if len(os.Args) < 2 {
		fmt.Fprintln(os.Stderr, "usage: llok-migrate <up|down|status|down-to N>")
		os.Exit(1)
	}

	cmd := os.Args[1]
	ctx, cancel := context.WithTimeout(context.Background(), 5*time.Minute)
	defer cancel()

	db, err := openDB()
	if err != nil {
		log.Fatalf("llok-migrate: connect: %v", err)
	}
	defer db.Close()

	provider, err := goose.NewProvider(
		goose.DialectPostgres,
		db,
		migrations.FS,
		goose.WithTableName("db_ops.goose_db_version"),
	)
	if err != nil {
		log.Fatalf("llok-migrate: provider: %v", err)
	}
	defer provider.Close()

	switch cmd {
	case "up":
		runUp(ctx, provider)
	case "down":
		runDown(ctx, provider)
	case "status":
		runStatus(ctx, provider)
	case "down-to":
		if len(os.Args) < 3 {
			fmt.Fprintln(os.Stderr, "usage: llok-migrate down-to <version>")
			os.Exit(1)
		}
		version, err := strconv.ParseInt(os.Args[2], 10, 64)
		if err != nil {
			log.Fatalf("llok-migrate: invalid version %q: %v", os.Args[2], err)
		}
		runDownTo(ctx, provider, version)
	default:
		fmt.Fprintf(os.Stderr, "unknown command: %s\n", cmd)
		fmt.Fprintln(os.Stderr, "usage: llok-migrate <up|down|status|down-to N>")
		os.Exit(1)
	}
}

// openDB opens a PostgreSQL connection using DB_OPS_URL.
// It uses pgx/v5 stdlib adapter for database/sql compatibility with goose.
func openDB() (*sql.DB, error) {
	dsn := os.Getenv("DB_OPS_URL")
	if dsn == "" {
		return nil, fmt.Errorf("DB_OPS_URL environment variable is required (ops_migrator_<env>)")
	}

	db, err := sql.Open("pgx", dsn)
	if err != nil {
		return nil, fmt.Errorf("sql.Open: %w", err)
	}

	// Connection pool settings (ops role has CONNECTION LIMIT 3)
	db.SetMaxOpenConns(3)
	db.SetMaxIdleConns(2)
	db.SetConnMaxLifetime(5 * time.Minute)

	ctx, cancel := context.WithTimeout(context.Background(), 10*time.Second)
	defer cancel()
	if err := db.PingContext(ctx); err != nil {
		db.Close()
		return nil, fmt.Errorf("ping: %w", err)
	}

	return db, nil
}

func runUp(ctx context.Context, provider *goose.Provider) {
	results, err := provider.Up(ctx)
	if err != nil {
		log.Fatalf("llok-migrate up: %v", err)
	}
	if len(results) == 0 {
		fmt.Println("no pending migrations")
		return
	}
	for _, r := range results {
		fmt.Printf("applied: %d %s\n", r.Source.Version, r.Source.Path)
	}
	fmt.Printf("done: %d migration(s) applied\n", len(results))
}

func runDown(ctx context.Context, provider *goose.Provider) {
	result, err := provider.Down(ctx)
	if err != nil {
		log.Fatalf("llok-migrate down: %v", err)
	}
	if result == nil {
		fmt.Println("nothing to revert")
		return
	}
	fmt.Printf("reverted: %d %s\n", result.Source.Version, result.Source.Path)
}

func runDownTo(ctx context.Context, provider *goose.Provider, version int64) {
	results, err := provider.DownTo(ctx, version)
	if err != nil {
		log.Fatalf("llok-migrate down-to %d: %v", version, err)
	}
	if len(results) == 0 {
		fmt.Printf("already at version %d\n", version)
		return
	}
	for _, r := range results {
		fmt.Printf("reverted: %d %s\n", r.Source.Version, r.Source.Path)
	}
	fmt.Printf("done: %d migration(s) reverted\n", len(results))
}

func runStatus(ctx context.Context, provider *goose.Provider) {
	statuses, err := provider.Status(ctx)
	if err != nil {
		log.Fatalf("llok-migrate status: %v", err)
	}
	if len(statuses) == 0 {
		fmt.Println("no migrations found")
		return
	}
	for _, s := range statuses {
		state := "pending"
		if s.State == goose.StateApplied {
			state = "applied"
		}
		fmt.Printf("%-8s %d  %s\n", state, s.Source.Version, s.Source.Path)
	}
}
