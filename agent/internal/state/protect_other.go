//go:build !windows

package state

import "os"

// protectFile : lisible et modifiable par le seul compte de l'agent (root).
func protectFile(path string) error { return os.Chmod(path, 0o600) }
