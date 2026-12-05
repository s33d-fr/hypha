//go:build linux

package plugins

import (
	"os"
	"os/exec"
	"os/user"
	"strconv"
	"syscall"

	"s33d.fr/hypha/agent/internal/i18n"
)

// prepareCmd : le greffon et ses enfants forment un groupe, tué en entier au délai dépassé ;
// avec user, le greffon tourne sous ce compte (l'agent doit être root pour en changer).
func prepareCmd(cmd *exec.Cmd, account string) error {
	attr := &syscall.SysProcAttr{Setpgid: true}
	if account != "" {
		u, err := user.Lookup(account)
		if err != nil {
			return i18n.Errorf("compte %s introuvable", account)
		}
		uid, _ := strconv.ParseUint(u.Uid, 10, 32)
		gid, _ := strconv.ParseUint(u.Gid, 10, 32)
		if os.Geteuid() != 0 && uint32(uid) != uint32(os.Geteuid()) {
			return i18n.Errorf("user %s : l'agent ne tourne pas en root, il ne peut pas changer de compte", account)
		}
		attr.Credential = &syscall.Credential{Uid: uint32(uid), Gid: uint32(gid), NoSetGroups: true}
	}
	cmd.SysProcAttr = attr
	cmd.Cancel = func() error {
		if cmd.Process == nil {
			return nil
		}
		return syscall.Kill(-cmd.Process.Pid, syscall.SIGKILL)
	}
	return nil
}

// unsafeFile : fichier qu'un autre compte que root pourrait modifier (l'agent tourne en root) ;
// conf vrai pour un fichier de conf, faux pour un greffon. Texte vide si le fichier est sûr.
func unsafeFile(p string, conf bool) i18n.Msg {
	fi, err := os.Stat(p)
	if err != nil {
		if conf {
			return i18n.F("fichier de conf %s illisible : %v", p, err)
		}
		return i18n.F("greffon %s illisible : %v", p, err)
	}
	if fi.Mode().Perm()&0o022 != 0 {
		if conf {
			return i18n.F("fichier de conf %s modifiable par le groupe ou par tous (droits %o) : refusé", p, fi.Mode().Perm())
		}
		return i18n.F("greffon %s modifiable par le groupe ou par tous (droits %o) : refusé", p, fi.Mode().Perm())
	}
	if st, ok := fi.Sys().(*syscall.Stat_t); ok && st.Uid != 0 && os.Geteuid() == 0 {
		if conf {
			return i18n.F("fichier de conf %s : propriétaire uid %d, root attendu : refusé", p, st.Uid)
		}
		return i18n.F("greffon %s : propriétaire uid %d, root attendu : refusé", p, st.Uid)
	}
	return i18n.Msg{}
}

func unsafeConfig(p string) i18n.Msg { return unsafeFile(p, true) }

func unsafeExecutable(p string) i18n.Msg {
	if why := unsafeFile(p, false); !why.IsZero() {
		return why
	}
	fi, _ := os.Stat(p)
	if !fi.Mode().IsRegular() {
		return i18n.F("greffon %s : fichier ordinaire attendu", p)
	}
	if fi.Mode().Perm()&0o111 == 0 {
		return i18n.F("greffon %s non exécutable", p)
	}
	return i18n.Msg{}
}
