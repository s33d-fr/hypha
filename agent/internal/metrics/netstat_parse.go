package metrics

import (
	"bufio"
	"bytes"
	"strings"
)

// parseNetstatTCP compte par état les lignes TCP de « netstat -an -p tcp » (macOS, BSD) :
// protocole tcp4, tcp6 ou tcp46 en tête, état en dernière colonne.
func parseNetstatTCP(out []byte) map[string]int {
	res := map[string]int{}
	sc := bufio.NewScanner(bytes.NewReader(out))
	for sc.Scan() {
		f := strings.Fields(sc.Text())
		if len(f) < 6 || !strings.HasPrefix(f[0], "tcp") {
			continue
		}
		res[NormalizeTCPState(f[len(f)-1])]++
	}
	return res
}
