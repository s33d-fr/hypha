package checks

import (
	"testing"

	"s33d.fr/hypha/agent/internal/model"
)

// Sortie inventée au format de « launchctl list ».
func TestParseLaunchctlList(t *testing.T) {
	out := []byte("PID\tStatus\tLabel\n" +
		"412\t0\tcom.exemple.permanent\n" +
		"-\t0\tcom.exemple.intervalle\n" +
		"-\t-9\tcom.exemple.tue\n" +
		"-\t78\tcom.exemple.erreur\n" +
		"ligne cassée\n")
	j := parseLaunchctlList(out)
	if len(j) != 4 {
		t.Fatalf("%v", j)
	}
	if j["com.exemple.permanent"].PID != 412 || j["com.exemple.intervalle"].PID != 0 || j["com.exemple.tue"].Status != -9 || j["com.exemple.erreur"].Status != 78 {
		t.Errorf("%v", j)
	}
}

func TestKeepAliveAlways(t *testing.T) {
	for in, want := range map[string]bool{
		"true": true, "true\n": true, "false": false, `{"SuccessfulExit":false}`: false, "": false, "1": false,
	} {
		if got := keepAliveAlways([]byte(in)); got != want {
			t.Errorf("%q : %v, attendu %v", in, got, want)
		}
	}
}

func TestJobState(t *testing.T) {
	cases := []struct {
		name                    string
		j                       launchJob
		loaded, keep, monitored bool
		misses                  int
		wantState               string
		wantStatus              int
		wantOK                  bool
	}{
		{"permanent en marche", launchJob{PID: 9}, true, true, false, 0, "running", model.CheckOK, true},
		{"permanent, premier relevé sans processus", launchJob{Status: 1}, true, true, false, 1, "", 0, false},
		{"permanent, deux relevés sans processus", launchJob{Status: -9}, true, true, false, 2, "stopped", model.CheckCrit, true},
		{"intervalle au repos, non suivi", launchJob{}, true, false, false, 0, "", 0, false},
		{"intervalle en erreur, non suivi", launchJob{Status: 78}, true, false, false, 0, "", 0, false},
		{"intervalle en erreur, suivi", launchJob{Status: 78}, true, false, true, 0, "failed", model.CheckCrit, true},
		{"intervalle au repos, suivi", launchJob{}, true, false, true, 0, "idle", model.CheckOK, true},
		{"non chargé, suivi", launchJob{}, false, false, true, 0, "absent", model.CheckCrit, true},
		{"non chargé, non suivi", launchJob{}, false, true, false, 0, "", 0, false},
	}
	for _, c := range cases {
		state, st, msg, ok := jobState(c.j, c.loaded, c.keep, c.monitored, c.misses)
		if state != c.wantState || ok != c.wantOK || (ok && st != c.wantStatus) {
			t.Errorf("%s : %q %d %q %v", c.name, state, st, msg, ok)
		}
	}
	if _, _, msg, _ := jobState(launchJob{Status: -9}, true, true, false, 2); msg != "arrêté alors que KeepAlive le veut en marche (dernière sortie : signal 9)" {
		t.Errorf("message : %q", msg)
	}
}
