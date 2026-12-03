//go:build !linux && !windows

package integrations

// dynamicLow : aucun réglage lu hors Linux et Windows : plage par défaut de l'IANA.
func dynamicLow(string) uint32 { return 49152 }
