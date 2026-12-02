package actions

import "fmt"

// Décision sur les droits Windows d'un script lancé en SYSTEM (revue A7), séparée des appels
// système (acl_windows.go) pour être éprouvée sur tout système. Un script, son dossier et les
// dossiers au-dessus ne doivent être modifiables que par SYSTEM, Administrateurs ou TrustedInstaller :
// sinon un compte ordinaire remplacerait ce que l'agent exécute en SYSTEM.

// SIDs de confiance.
const (
	sidSystem         = "S-1-5-18"
	sidAdministrators = "S-1-5-32-544"
	sidTrustedInst    = "S-1-5-80-956008885-3159402225-3434221298-2005911005-2063453036"
	sidOwnerRights    = "S-1-3-4" // « OWNER RIGHTS » : le propriétaire, contrôlé à part
	sidCreatorOwner   = "S-1-3-0" // modèles d'héritage, sans effet sur l'objet lui-même
	sidCreatorGroup   = "S-1-3-1"
)

// Types et drapeaux d'ACE (winnt.h).
const (
	aceAllowed         = 0x0
	aceDenied          = 0x1
	aceAllowedCallback = 0x9
	aceDeniedCallback  = 0xA
	aceInheritOnly     = 0x08
)

// Droits qui permettent de modifier ou de remplacer un fichier ou un dossier.
const (
	rightWriteData   = 0x00000002 // FILE_WRITE_DATA, FILE_ADD_FILE (dossier : déposer une DLL)
	rightAppendData  = 0x00000004 // FILE_APPEND_DATA, FILE_ADD_SUBDIRECTORY
	rightWriteEA     = 0x00000010
	rightDeleteChild = 0x00000040
	rightDelete      = 0x00010000
	rightWriteDAC    = 0x00040000
	rightWriteOwner  = 0x00080000
	rightMaxAllowed  = 0x02000000
	rightGenericAll  = 0x10000000
	rightGenericW    = 0x40000000

	// Sur le script et son dossier : toute écriture.
	maskObject = rightWriteData | rightAppendData | rightWriteEA | rightDeleteChild | rightDelete |
		rightWriteDAC | rightWriteOwner | rightMaxAllowed | rightGenericAll | rightGenericW
	// Sur un dossier plus haut : ce qui permet de renommer, supprimer ou reprendre le chemin (C:\
	// laisse les utilisateurs y créer des dossiers, ce qui ne remplace rien d'existant).
	maskAncestor = rightDeleteChild | rightDelete | rightWriteDAC | rightWriteOwner | rightMaxAllowed | rightGenericAll
)

// aceInfo : une entrée de DACL lue sur le disque.
type aceInfo struct {
	Type  byte
	Flags byte
	Mask  uint32
	SID   string
}

// secInfo : propriétaire et DACL d'un fichier ou d'un dossier.
type secInfo struct {
	Owner string
	// NoDACL : DACL absente ou nulle, donc tout est permis à tous.
	NoDACL bool
	ACEs   []aceInfo
}

func trustedSID(sid string) bool {
	return sid == sidSystem || sid == sidAdministrators || sid == sidTrustedInst
}

// aclVerdict rend le motif d'un refus, ou "" si seuls des comptes de confiance peuvent modifier
// l'objet. mask : maskObject pour le script et son dossier, maskAncestor au-dessus.
func aclVerdict(path string, si secInfo, mask uint32) string {
	if si.NoDACL {
		return fmt.Sprintf("%s : aucune liste de droits (tout le monde peut le modifier) : refusé", path)
	}
	if !trustedSID(si.Owner) {
		return fmt.Sprintf("%s : propriétaire %s, SYSTEM, Administrateurs ou TrustedInstaller attendu "+
			"(icacls \"%s\" /setowner *S-1-5-32-544) : refusé", path, si.Owner, path)
	}
	for _, a := range si.ACEs {
		if a.Flags&aceInheritOnly != 0 {
			continue // modèle pour les objets créés dedans, sans effet sur celui-ci
		}
		switch a.Type {
		case aceDenied, aceDeniedCallback:
			continue // un refus ne donne aucun droit
		case aceAllowed, aceAllowedCallback:
		default:
			return fmt.Sprintf("%s : entrée de droits de type %#x non analysée : refusé", path, a.Type)
		}
		switch a.SID {
		case sidCreatorOwner, sidCreatorGroup, sidOwnerRights:
			continue // sans effet ici, ou le propriétaire, déjà vérifié
		}
		if trustedSID(a.SID) {
			continue
		}
		if a.Mask&mask != 0 {
			return fmt.Sprintf("%s : modifiable par %s (droits %#x) : seuls SYSTEM, Administrateurs et "+
				"TrustedInstaller doivent pouvoir le modifier : refusé", path, a.SID, a.Mask)
		}
	}
	return ""
}
