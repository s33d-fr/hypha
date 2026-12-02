//go:build windows

package state

import "golang.org/x/sys/windows"

// secretSDDL : contrôle total à SYSTEM et aux Administrateurs, rien d'hérité, rien d'autre.
const secretSDDL = "D:P(A;;FA;;;SY)(A;;FA;;;BA)"

// protectFile pose une liste de droits protégée (sans héritage) : SYSTEM et Administrateurs seuls.
func protectFile(path string) error {
	sd, err := windows.SecurityDescriptorFromString(secretSDDL)
	if err != nil {
		return err
	}
	dacl, _, err := sd.DACL()
	if err != nil {
		return err
	}
	return windows.SetNamedSecurityInfo(path, windows.SE_FILE_OBJECT,
		windows.DACL_SECURITY_INFORMATION|windows.PROTECTED_DACL_SECURITY_INFORMATION, nil, nil, dacl, nil)
}
