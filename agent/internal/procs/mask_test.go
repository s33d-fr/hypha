package procs

import "testing"

func TestMaskCmdline(t *testing.T) {
	m := Masked
	cases := []struct{ in, want string }{
		// Clients MySQL et MariaDB : -p<valeur>, jamais -P (port) ni -p seul (invite).
		{"mysqldump -uroot -pS3cret base", "mysqldump -uroot -p" + m + " base"},
		{"/usr/bin/mysql -h db -P 3306 -psecret", "/usr/bin/mysql -h db -P 3306 -p" + m},
		{"mariadb -u app -p", "mariadb -u app -p"},
		{`"C:\Program Files\MySQL\bin\mysql.exe" -uroot -pAbc`, `"C:\Program Files\MySQL\bin\mysql.exe" -uroot -p` + m},
		{`bash -c "mysqldump -pS base | gzip"`, `bash -c "mysqldump -p` + m + ` base | gzip"`},
		{"python app.py -pfoo", "python app.py -pfoo"},
		{"mysqld --port=3306 --pid-file=/run/mysqld.pid", "mysqld --port=3306 --pid-file=/run/mysqld.pid"},
		// Options nommées, préfixées ou non, valeurs nues ou entre guillemets.
		{"app --password=hunter2 --pass=p --passwd=q", "app --password=" + m + " --pass=" + m + " --passwd=" + m},
		{"app --token=xyz --secret=s --api-key=k --api_key=k2", "app --token=" + m + " --secret=" + m + " --api-key=" + m + " --api_key=" + m},
		{`app --db-password="a b" --auth-token='t' --Password=X`, "app --db-password=" + m + " --auth-token=" + m + " --Password=" + m},
		{`"C:\app.exe" "--password=a b" --verbose`, `"C:\app.exe" "--password=` + m + `" --verbose`},
		// Ce qui n'est pas un secret reste lisible.
		{"app --bypass=1 --passive=2 --token-file=/etc/t --password= x", "app --bypass=1 --passive=2 --token-file=/etc/t --password= x"},
		// Variables posées dans la commande.
		{"sh -c PGPASSWORD=abc pg_dump -h x", "sh -c PGPASSWORD=" + m + " pg_dump -h x"},
		{`sh -c "MYSQL_PWD=z mysql -u r"`, `sh -c "MYSQL_PWD=` + m + ` mysql -u r"`},
		// Mot de passe dans une URL ; l'utilisateur, l'hôte et une URL sans mot de passe restent.
		{"pg_dump postgres://app:S3cr3t@db.lan:5432/shop", "pg_dump postgres://app:" + m + "@db.lan:5432/shop"},
		{"redis-cli -u redis://:pw@cache:6379 ping", "redis-cli -u redis://:" + m + "@cache:6379 ping"},
		{"curl https://user@example.org/x http://host:8080/y", "curl https://user@example.org/x http://host:8080/y"},
		// Nom du processus et fils du noyau intacts.
		{"--password=x", "--password=x"},
		{"[kworker/0:1]", "[kworker/0:1]"},
		{"nginx: worker process", "nginx: worker process"},
		{"", ""},
	}
	for _, c := range cases {
		if got := MaskCmdline(c.in); got != c.want {
			t.Errorf("MaskCmdline(%q)\n  obtenu  %q\n  attendu %q", c.in, got, c.want)
		}
	}
}
