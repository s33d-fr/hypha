//go:build windows

package actions

import (
	"errors"
	"fmt"
	"path/filepath"
	"unsafe"

	"golang.org/x/sys/windows"
)

// readSecInfo lit le propriétaire et la DACL d'un fichier ou d'un dossier.
func readSecInfo(path string) (secInfo, error) {
	sd, err := windows.GetNamedSecurityInfo(path, windows.SE_FILE_OBJECT,
		windows.OWNER_SECURITY_INFORMATION|windows.DACL_SECURITY_INFORMATION)
	if err != nil {
		return secInfo{}, err
	}
	if sd == nil {
		return secInfo{NoDACL: true}, nil
	}
	var si secInfo
	if owner, _, err := sd.Owner(); err == nil && owner != nil {
		si.Owner = owner.String()
	}
	dacl, _, err := sd.DACL()
	switch {
	case errors.Is(err, windows.ERROR_OBJECT_NOT_FOUND), err == nil && dacl == nil:
		si.NoDACL = true
		return si, nil
	case err != nil:
		return si, err
	}
	for i := uint32(0); i < uint32(dacl.AceCount); i++ {
		var ace *windows.ACCESS_ALLOWED_ACE
		if err := windows.GetAce(dacl, i, &ace); err != nil {
			return si, err
		}
		a := aceInfo{Type: ace.Header.AceType, Flags: ace.Header.AceFlags, Mask: uint32(ace.Mask)}
		switch a.Type {
		case aceAllowed, aceDenied, aceAllowedCallback, aceDeniedCallback:
			// Même disposition que ACCESS_ALLOWED_ACE : le SID suit le masque.
			a.SID = (*windows.SID)(unsafe.Pointer(&ace.SidStart)).String()
		}
		si.ACEs = append(si.ACEs, a)
	}
	return si, nil
}

// aclUnsafe : le script, son dossier et chaque dossier au-dessus jusqu'à la racine du volume, sur
// le chemin donné et sur le chemin réel (liens résolus). Rend le motif d'un refus, ou "".
func aclUnsafe(p string) string {
	abs, err := filepath.Abs(p)
	if err != nil {
		return fmt.Sprintf("script %s : chemin illisible (%v)", p, err)
	}
	paths := []string{abs}
	if r, err := filepath.EvalSymlinks(abs); err == nil && r != abs {
		paths = append(paths, r)
	}
	for _, q := range paths {
		items := []struct {
			path string
			mask uint32
		}{{q, maskObject}, {filepath.Dir(q), maskObject}}
		for d := filepath.Dir(q); filepath.Dir(d) != d; {
			d = filepath.Dir(d)
			items = append(items, struct {
				path string
				mask uint32
			}{d, maskAncestor})
		}
		for _, it := range items {
			si, err := readSecInfo(it.path)
			if err != nil {
				return fmt.Sprintf("script %s : droits de %s illisibles (%v) : refusé", p, it.path, err)
			}
			if why := aclVerdict(it.path, si, it.mask); why != "" {
				return "script " + p + " lancé en SYSTEM : " + why
			}
		}
	}
	return ""
}
