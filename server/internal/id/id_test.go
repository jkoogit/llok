package id

import (
	"bytes"
	"sort"
	"testing"
	"time"

	"github.com/google/uuid"
)

// TestNewV7_Version checks that generated UUIDs have version 7.
func TestNewV7_Version(t *testing.T) {
	u, err := NewV7()
	if err != nil {
		t.Fatalf("NewV7() error: %v", err)
	}
	if u.Version() != 7 {
		t.Errorf("got version %d, want 7", u.Version())
	}
}

// TestNewV7_Variant checks that generated UUIDs have RFC 4122 variant.
// RFC 4122 variant: bits 64-65 of the UUID are 10 (byte 8 top 2 bits).
func TestNewV7_Variant(t *testing.T) {
	u, err := NewV7()
	if err != nil {
		t.Fatalf("NewV7() error: %v", err)
	}
	// Byte 8, top 2 bits must be 0b10 for RFC 4122 variant
	if u[8]&0xC0 != 0x80 {
		t.Errorf("got variant bits %02b, want 10 (RFC 4122)", u[8]>>6)
	}
}

// TestNewV7_RFCVector verifies the RFC 9562 example vector parses correctly
// and has the expected field layout.
func TestNewV7_RFCVector(t *testing.T) {
	// RFC 9562 Appendix C example: 017f22e2-79b0-7cc3-98c4-dc0c0c07398f
	raw := "017f22e2-79b0-7cc3-98c4-dc0c0c07398f"
	u, err := uuid.Parse(raw)
	if err != nil {
		t.Fatalf("parse RFC vector: %v", err)
	}
	if u.Version() != 7 {
		t.Errorf("RFC vector version = %d, want 7", u.Version())
	}
	// unix_ts_ms = first 48 bits = 0x017f22e279b0 = 1640955161520 (2022-01-01T00:00:00.520Z approx)
	var ts int64
	for _, b := range u[0:6] {
		ts = ts<<8 | int64(b)
	}
	// Verify it's a plausible timestamp (after 2020-01-01)
	tsTime := time.UnixMilli(ts)
	if tsTime.Before(time.Date(2020, 1, 1, 0, 0, 0, 0, time.UTC)) {
		t.Errorf("RFC vector timestamp %v seems too old", tsTime)
	}
}

// TestNewV7_MonotonicSameMillisecond checks that consecutive UUIDs generated
// within the same millisecond are strictly increasing (byte comparison).
func TestNewV7_MonotonicSameMillisecond(t *testing.T) {
	const count = 100
	uuids := make([]uuid.UUID, count)
	for i := range uuids {
		u, err := NewV7()
		if err != nil {
			t.Fatalf("NewV7() #%d error: %v", i, err)
		}
		uuids[i] = u
	}
	// All should be strictly increasing in byte order
	for i := 1; i < count; i++ {
		if bytes.Compare(uuids[i-1][:], uuids[i][:]) >= 0 {
			t.Errorf("uuids[%d] <= uuids[%d]: %s >= %s (not monotonic)",
				i-1, i, uuids[i-1], uuids[i])
			break
		}
	}
}

// TestNewV7_SortOrder checks that sorting UUIDs by bytes matches time order.
func TestNewV7_SortOrder(t *testing.T) {
	const count = 50
	uuids := make([]uuid.UUID, count)
	for i := range uuids {
		u, err := NewV7()
		if err != nil {
			t.Fatalf("NewV7() #%d error: %v", i, err)
		}
		uuids[i] = u
		// Small sleep to ensure different timestamps for some
		if i%10 == 0 {
			time.Sleep(2 * time.Millisecond)
		}
	}
	// Sort by bytes
	sorted := make([]uuid.UUID, count)
	copy(sorted, uuids)
	sort.Slice(sorted, func(i, j int) bool {
		return bytes.Compare(sorted[i][:], sorted[j][:]) < 0
	})
	// Verify sorted order matches generation order (time order)
	for i := 1; i < count; i++ {
		if bytes.Compare(sorted[i-1][:], sorted[i][:]) >= 0 {
			t.Errorf("sort order violated at index %d", i)
			break
		}
	}
	// The sorted slice should equal the original (generation order == byte order)
	for i := range uuids {
		if uuids[i] != sorted[i] {
			t.Errorf("generation order != byte sort order at index %d: %s vs %s",
				i, uuids[i], sorted[i])
			break
		}
	}
}

// TestNewV7_CanonicalString checks the string representation is lowercase
// canonical 36 characters.
func TestNewV7_CanonicalString(t *testing.T) {
	s, err := NewV7String()
	if err != nil {
		t.Fatalf("NewV7String() error: %v", err)
	}
	if len(s) != 36 {
		t.Errorf("string length = %d, want 36", len(s))
	}
	// Verify it parses back and round-trips
	u, err := uuid.Parse(s)
	if err != nil {
		t.Fatalf("parse generated string %q: %v", s, err)
	}
	if u.String() != s {
		t.Errorf("round-trip mismatch: %q vs %q", s, u.String())
	}
	// Verify lowercase
	for _, c := range s {
		if c >= 'A' && c <= 'Z' {
			t.Errorf("string contains uppercase: %q", s)
			break
		}
	}
}

// TestMustNewV7_PanicsOnNil is a basic sanity check for MustNewV7.
func TestMustNewV7(t *testing.T) {
	u := MustNewV7()
	if u.Version() != 7 {
		t.Errorf("MustNewV7 version = %d, want 7", u.Version())
	}
}
