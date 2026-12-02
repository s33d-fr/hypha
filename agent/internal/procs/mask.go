package procs

import (
	"path"
	"regexp"
	"strings"
)

// Masked remplace une valeur secrète dans une ligne de commande envoyée au serveur.
const Masked = "[masqué]"

// Valeur d'un argument : entre guillemets doubles, simples, ou jusqu'au prochain blanc.
const argValue = `(?:"[^"]*"|'[^']*'|[^\s"']\S*)`

// Mot clé d'option secrète : --password, --pass, --passwd, --token, --secret, --api-key, avec un
// préfixe séparé par - ou _ (--db-password, --auth-token, --client-secret). --bypass, --passive ou
// --token-file ne sont pas visés : le mot clé doit être suivi de « = ».
const secretOpt = `--(?:[A-Za-z0-9]+[-_])*(?i:password|passwd|pass|token|secret|api[-_]?key)`

var (
	// « --password=valeur » (valeur nue ou entre guillemets).
	optSecretRe = regexp.MustCompile(`(^|[\s"'])(` + secretOpt + `)=` + argValue)
	// Argument entier entre guillemets (Windows) : "--password=a b".
	quotedOptRe = regexp.MustCompile(`"(` + secretOpt + `)=[^"]*"`)
	// Variable d'environnement posée dans la commande : PGPASSWORD=… pg_dump, MYSQL_PWD=… mysql.
	envSecretRe = regexp.MustCompile(`(^|[\s"'])(PGPASSWORD|MYSQL_PWD)=` + argValue)
	// Mot de passe dans une URL : postgres://utilisateur:motdepasse@hôte, redis://:motdepasse@hôte.
	urlSecretRe = regexp.MustCompile(`([A-Za-z][A-Za-z0-9+.\-]*://[^\s:/@"']*:)[^\s@/"']+@`)
	tokenRe     = regexp.MustCompile(`\S+`)
)

// mysqlTools : clients MySQL et MariaDB dont « -p<valeur> » porte le mot de passe (-P est le port).
var mysqlTools = map[string]bool{
	"mysql": true, "mysqldump": true, "mysqladmin": true, "mysqlimport": true, "mysqlcheck": true,
	"mysqlshow": true, "mysqlpump": true, "mysqlslap": true, "mariadb": true, "mariadb-dump": true,
	"mariadb-admin": true, "mariadb-import": true, "mariadb-check": true, "mariadb-show": true,
	"mariadb-slap": true,
}

func isMySQLTool(tok string) bool {
	t := strings.Trim(tok, `"'`)
	base := strings.ToLower(path.Base(strings.ReplaceAll(t, `\`, "/")))
	return mysqlTools[strings.TrimSuffix(base, ".exe")]
}

// splitHead sépare le nom du programme (premier mot, entre guillemets sous Windows) du reste : le
// masquage ne touche jamais au nom du processus.
func splitHead(cmd string) (string, string) {
	if strings.HasPrefix(cmd, `"`) {
		if i := strings.Index(cmd[1:], `"`); i >= 0 {
			end := i + 2
			if j := strings.IndexAny(cmd[end:], " \t"); j >= 0 {
				return cmd[:end+j], cmd[end+j:]
			}
			return cmd, ""
		}
	}
	if i := strings.IndexAny(cmd, " \t"); i >= 0 {
		return cmd[:i], cmd[i:]
	}
	return cmd, ""
}

// MaskCmdline masque, avant envoi, les mots de passe passés en argument : --password=, --pass=,
// --passwd=, --token=, --secret=, --api-key= (et leurs formes préfixées), PGPASSWORD= et MYSQL_PWD=,
// le mot de passe d'une URL (schéma://utilisateur:motdepasse@hôte) et -p<valeur> derrière un client
// mysql, mysqldump ou mariadb. Le nom du processus reste intact.
func MaskCmdline(cmd string) string {
	if cmd == "" || strings.HasPrefix(cmd, "[") {
		return cmd // fil du noyau : « [kworker/0:1] »
	}
	head, rest := splitHead(cmd)
	if rest == "" {
		return cmd
	}
	// Forme nue d'abord, puis l'argument entier entre guillemets (la fin de la valeur après un blanc).
	rest = optSecretRe.ReplaceAllString(rest, "${1}${2}="+Masked)
	rest = quotedOptRe.ReplaceAllString(rest, `"$1=`+Masked+`"`)
	rest = envSecretRe.ReplaceAllString(rest, "${1}${2}="+Masked)
	rest = urlSecretRe.ReplaceAllString(rest, "${1}"+Masked+"@")
	mysql := isMySQLTool(head)
	var b strings.Builder
	last := 0
	for _, loc := range tokenRe.FindAllStringIndex(rest, -1) {
		tok := rest[loc[0]:loc[1]]
		switch {
		case isMySQLTool(tok):
			mysql = true
		case mysql && len(tok) > 2 && tok[0] == '-' && tok[1] == 'p' && tok[2:] != Masked:
			b.WriteString(rest[last:loc[0]])
			b.WriteString("-p" + Masked)
			last = loc[1]
		}
	}
	if last == 0 {
		return head + rest
	}
	b.WriteString(rest[last:])
	return head + b.String()
}
