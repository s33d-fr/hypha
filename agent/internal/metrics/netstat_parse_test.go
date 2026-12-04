package metrics

import "testing"

// Sortie inventée au format de netstat -an -p tcp sous macOS.
func TestParseNetstatTCP(t *testing.T) {
	out := []byte(`Active Internet connections (including servers)
Proto Recv-Q Send-Q  Local Address          Foreign Address        (state)
tcp4       0      0  192.0.2.40.22         192.0.2.50.51234      ESTABLISHED
tcp4       0      0  192.0.2.40.443        192.0.2.51.40000      ESTABLISHED
tcp6       0      0  *.8080                 *.*                    LISTEN
tcp46      0      0  *.22                   *.*                    LISTEN
tcp4       0      0  192.0.2.40.50000      192.0.2.60.443        TIME_WAIT
tcp4       0      0  192.0.2.40.50001      192.0.2.60.443        SYN_RCVD
tcp4       0      0  192.0.2.40.50002      192.0.2.60.443        FIN_WAIT_1
tcp4       0      0  192.0.2.40.50003      192.0.2.60.443        FIN_WAIT_2
tcp4       0      0  192.0.2.40.50004      192.0.2.60.443        CLOSED
udp4       0      0  *.53                   *.*
`)
	got := parseNetstatTCP(out)
	want := map[string]int{
		"ESTABLISHED": 2, "LISTEN": 2, "TIME_WAIT": 1, "SYN_RECV": 1,
		"FIN_WAIT1": 1, "FIN_WAIT2": 1, "CLOSE": 1,
	}
	if len(got) != len(want) {
		t.Fatalf("états : %v, attendu %v", got, want)
	}
	for k, v := range want {
		if got[k] != v {
			t.Errorf("%s = %d, attendu %d", k, got[k], v)
		}
	}
}
