//go:build linux

package metrics

import "testing"

// Lecture réelle de /proc : le processus de test lui-même est en cours d'exécution.
func TestProcStates(t *testing.T) {
	total, running, _, err := processStates()
	if err != nil || total < 1 || running < 1 {
		t.Fatalf("processus : total %d, en exécution %d, err %v", total, running, err)
	}
	states, err := readTCPStates()
	if err != nil {
		t.Fatal(err)
	}
	for st := range states {
		found := false
		for _, known := range tcpStates {
			found = found || st == known
		}
		if !found {
			t.Fatalf("état TCP inattendu : %q", st)
		}
	}
	if _, err := readDiskIO(); err != nil {
		t.Fatal(err)
	}
}

func TestParseSNMPTCP(t *testing.T) {
	data := []byte("Ip: Forwarding DefaultTTL\nIp: 1 64\n" +
		"Tcp: RtoAlgorithm RtoMin RtoMax MaxConn ActiveOpens PassiveOpens AttemptFails EstabResets CurrEstab InSegs OutSegs RetransSegs InErrs OutRsts InCsumErrors\n" +
		"Tcp: 1 200 120000 -1 10 20 0 1 5 1000 521898162 6930643 0 3 0\n" +
		"Udp: InDatagrams\nUdp: 4\n")
	c, err := parseSNMPTCP(data)
	if err != nil || c.outSegs != 521898162 || c.retransSegs != 6930643 {
		t.Fatalf("%+v %v", c, err)
	}
	if _, err := parseSNMPTCP([]byte("Ip: a\nIp: 1\n")); err == nil {
		t.Fatal("ligne Tcp absente : erreur attendue")
	}
}

func TestParseSynRetrans(t *testing.T) {
	data := []byte("TcpExt: SyncookiesSent TCPSynRetrans TCPOrigDataSent\nTcpExt: 0 1289 5000\nIpExt: InNoRoutes\nIpExt: 0\n")
	v, ok := parseSynRetrans(data)
	if !ok || v != 1289 {
		t.Fatalf("%d %v", v, ok)
	}
	if _, ok := parseSynRetrans([]byte("TcpExt: SyncookiesSent\nTcpExt: 0\n")); ok {
		t.Fatal("TCPSynRetrans absent : faux attendu")
	}
}
