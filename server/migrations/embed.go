// Package migrations contains the embedded SQL migration files for llok.
//
// Migration files follow the goose convention: {5-digit sequence}_{description}.sql
// Each file contains both -- +goose Up and -- +goose Down sections.
//
// Standard: docs/02.설계/07.데이터/00.데이터표준정의서.md §5.9
package migrations

import "embed"

// FS embeds all SQL migration files for use with goose.NewProvider.
//
//go:embed *.sql
var FS embed.FS
