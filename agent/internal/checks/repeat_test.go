package checks

import (
	"fmt"
	"testing"
	"time"

	"s33d.fr/hypha/agent/internal/i18n"
	"s33d.fr/hypha/agent/internal/model"
)

func chk(name string, status int, msg string, kv ...string) model.Check {
	t := map[string]string{"host": "h"}
	for i := 0; i+1 < len(kv); i += 2 {
		t[kv[i]] = kv[i+1]
	}
	return model.Check{Name: name, Status: status, Message: i18n.Raw(msg), Tags: t}
}

// sentAt joue n cycles et rend les numéros de ceux où le contrôle part.
func sentAt(r *Repeats, start time.Time, step time.Duration, n int, c func(i int) model.Check) []int {
	var out []int
	for i := 0; i < n; i++ {
		if len(r.Filter(start.Add(time.Duration(i)*step), "a", []model.Check{c(i)})) == 1 {
			out = append(out, i)
		}
	}
	return out
}

func TestRepeatOKIsSpacedWhateverItsMessage(t *testing.T) {
	now := time.Now()
	for _, tc := range []struct {
		step time.Duration
		want string
	}{
		{15 * time.Second, "[0 8 16]"},
		{30 * time.Second, "[0 4 8 12 16]"},
		{59990 * time.Millisecond, "[0 2 4 6 8 10 12 14 16]"}, // boucle d'une minute, un peu en avance
		{5 * time.Minute, "[0 1 2 3 4 5 6 7 8 9 10 11 12 13 14 15 16]"},
	} {
		got := sentAt(NewRepeats(), now, tc.step, 17, func(i int) model.Check {
			return chk("systemd.timer", model.CheckOK, fmt.Sprintf("prochain passage dans %d min", i), "unit", "x.timer")
		})
		if fmt.Sprint(got) != tc.want {
			t.Errorf("toutes les %s : %v, attendu %s", tc.step, got, tc.want)
		}
	}
}

// Le serveur ferme une alerte dont plus aucun contrôle ne parle : un défaut part à chaque cycle.
func TestRepeatNeverHoldsAFault(t *testing.T) {
	for _, st := range []int{model.CheckWarn, model.CheckCrit, model.CheckUnknown} {
		got := sentAt(NewRepeats(), time.Now(), 15*time.Second, 60, func(int) model.Check { return chk("http", st, "pareil") })
		if len(got) != 60 {
			t.Errorf("statut %d : %d envois sur 60", st, len(got))
		}
	}
}

func TestRepeatSendsEveryChangeAtOnce(t *testing.T) {
	seq := []int{0, 0, 2, 2, 0, 0, 1, 0, 3, 0, 0}
	got := sentAt(NewRepeats(), time.Now(), 15*time.Second, len(seq), func(i int) model.Check { return chk("tcp", seq[i], "") })
	if fmt.Sprint(got) != "[0 2 3 4 6 7 8 9]" {
		t.Errorf("envois : %v", got)
	}
}

func TestRepeatKeysAreSeparate(t *testing.T) {
	r, now := NewRepeats(), time.Now()
	all := []model.Check{
		chk("nfs.mount", 0, "", "path", "/a"), chk("nfs.mount", 0, "", "path", "/b"),
		chk("nfs.server", 0, "", "path", "/a"), chk("nfs.mount", 0, "", "pathx", "/a"),
	}
	if n := len(r.Filter(now, "a", all)); n != 4 {
		t.Fatalf("première vue : %d sur 4", n)
	}
	if n := len(r.Filter(now.Add(time.Second), "a", all)); n != 0 {
		t.Errorf("répétition : %d envoyés", n)
	}
	if n := len(r.Filter(now.Add(time.Second), "switch", all)); n != 4 {
		t.Errorf("autre machine : %d sur 4", n)
	}
	// Deux mesures de même nom et mêmes étiquettes, l'une en défaut : aucune n'est retenue.
	twin := []model.Check{chk("dup", 0, ""), chk("dup", 2, "")}
	for i := 0; i < 4; i++ {
		if n := len(r.Filter(now.Add(time.Duration(i)*15*time.Second), "a", twin)); n != 2 {
			t.Errorf("doublon, cycle %d : %d sur 2", i, n)
		}
	}
}

func TestRepeatForgetsAndSurvivesClockJump(t *testing.T) {
	r, now := NewRepeats(), time.Now()
	r.Filter(now, "a", []model.Check{chk("gone", 0, ""), chk("stay", 0, "")})
	for m := 1; m <= 65; m++ {
		r.Filter(now.Add(time.Duration(m)*time.Minute), "a", []model.Check{chk("stay", 0, "")})
	}
	if len(r.last) != 1 {
		t.Errorf("mémoire : %d entrées, une attendue", len(r.last))
	}
	// Heure murale reculée (sans composante monotone) : le contrôle part au lieu d'attendre.
	back := now.Add(-3 * time.Hour).Round(0)
	if n := len(r.Filter(back, "a", []model.Check{chk("stay", 0, "")})); n != 1 {
		t.Errorf("horloge reculée : %d envoyé", n)
	}
}
