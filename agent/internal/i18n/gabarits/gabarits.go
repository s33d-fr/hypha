// Package gabarits relève, dans le code de l'agent, les formats des appels i18n.F et i18n.Errorf.
package gabarits

import (
	"bytes"
	"fmt"
	"go/ast"
	"go/parser"
	"go/printer"
	"go/token"
	"io/fs"
	"path/filepath"
	"regexp"
	"strconv"
	"strings"

	"s33d.fr/hypha/agent/internal/i18n"
)

var place = regexp.MustCompile(`\{\d+\}`)

// Gabarit : texte français à places {n}, et l'expression Go de chaque place (premier appel relevé),
// indice donné au traducteur : « {1} = o.addr » dit qu'il s'agit d'une adresse.
type Gabarit struct {
	Tpl  string
	Args []string
}

// Extract rend {clé: gabarit} pour tout le code sous root (tests exclus), et les erreurs.
func Extract(root string) (map[string]Gabarit, []error) {
	out := map[string]Gabarit{}
	var errs []error
	fset := token.NewFileSet()
	walk := filepath.WalkDir(root, func(path string, d fs.DirEntry, err error) error {
		if err != nil {
			return err
		}
		if d.IsDir() {
			if n := d.Name(); n == "dist" || n == "testdata" || (strings.HasPrefix(n, ".") && path != root) {
				return filepath.SkipDir
			}
			return nil
		}
		if !strings.HasSuffix(path, ".go") || strings.HasSuffix(path, "_test.go") {
			return nil
		}
		f, err := parser.ParseFile(fset, path, nil, parser.SkipObjectResolution)
		if err != nil {
			errs = append(errs, err)
			return nil
		}
		ast.Inspect(f, func(n ast.Node) bool {
			call, ok := n.(*ast.CallExpr)
			if !ok || len(call.Args) == 0 {
				return true
			}
			sel, ok := call.Fun.(*ast.SelectorExpr)
			if !ok {
				return true
			}
			pkg, ok := sel.X.(*ast.Ident)
			if !ok || pkg.Name != "i18n" || (sel.Sel.Name != "F" && sel.Sel.Name != "Errorf") {
				return true
			}
			pos := fset.Position(call.Pos())
			format, ok := literal(call.Args[0])
			if !ok {
				errs = append(errs, fmt.Errorf("%s : format non littéral", pos))
				return true
			}
			if place.MatchString(format) {
				errs = append(errs, fmt.Errorf("%s : le format contient déjà une place {n} : %q", pos, format))
				return true
			}
			tpl, ok := i18n.Template(format)
			if !ok {
				errs = append(errs, fmt.Errorf("%s : verbe hors gabarit (* ou index) : %q", pos, format))
				return true
			}
			k := i18n.Key(tpl)
			if old, dup := out[k]; dup {
				if old.Tpl != tpl {
					errs = append(errs, fmt.Errorf("%s : collision de clé %s : %q et %q", pos, k, old.Tpl, tpl))
				}
				return true
			}
			var args []string
			for _, a := range call.Args[1:] {
				var b bytes.Buffer
				if printer.Fprint(&b, fset, a) == nil {
					args = append(args, b.String())
				}
			}
			out[k] = Gabarit{Tpl: tpl, Args: args}
			return true
		})
		return nil
	})
	if walk != nil {
		errs = append(errs, walk)
	}
	return out, errs
}

// literal rend la valeur d'une chaîne littérale, d'une somme de littéraux ou d'un littéral entre parenthèses.
func literal(e ast.Expr) (string, bool) {
	switch x := e.(type) {
	case *ast.BasicLit:
		if x.Kind != token.STRING {
			return "", false
		}
		s, err := strconv.Unquote(x.Value)
		return s, err == nil
	case *ast.ParenExpr:
		return literal(x.X)
	case *ast.BinaryExpr:
		if x.Op != token.ADD {
			return "", false
		}
		a, ok1 := literal(x.X)
		b, ok2 := literal(x.Y)
		return a + b, ok1 && ok2
	}
	return "", false
}
