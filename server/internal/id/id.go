// Package id provides UUID v7 generation for llok primary keys.
//
// UUID v7 (RFC 9562) embeds a Unix timestamp (ms) in the most significant
// 48 bits, giving time-order sortability for B-tree primary keys. PostgreSQL
// 16 has no built-in uuidv7() function, so the application layer (Go API,
// Android Kotlin) generates UUIDs and passes them to the database.
//
// Recommendation: Room TEXT(36) + lowercase canonical string (see
// docs/05.학습/03.실험/01.UUID_v7_PoC.md §6.3).
package id

import "github.com/google/uuid"

// NewV7 generates a new UUID v7 (RFC 9562).
//
// The returned UUID has:
//   - version = 7 (bits 48-51)
//   - variant = RFC 4122 (bits 64-65)
//   - unix_ts_ms in the most significant 48 bits (time-order sortable)
//
// Consecutive calls within the same millisecond produce monotonically
// increasing UUIDs (12-bit counter in rand_a).
func NewV7() (uuid.UUID, error) {
	return uuid.NewV7()
}

// MustNewV7 is like NewV7 but panics on error.
// Use only in initialization or test code where failure is unrecoverable.
func MustNewV7() uuid.UUID {
	u, err := uuid.NewV7()
	if err != nil {
		panic("id: UUID v7 generation failed: " + err.Error())
	}
	return u
}

// NewV7String generates a new UUID v7 and returns its lowercase canonical
// 36-character string representation (e.g. "017f22e2-79b0-7cc3-98c4-dc0c0c07398f").
func NewV7String() (string, error) {
	u, err := uuid.NewV7()
	if err != nil {
		return "", err
	}
	return u.String(), nil
}
