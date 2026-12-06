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
	// Journal : le texte vient d'un appel slog (message ou nom d'attribut), pas d'i18n.F ni d'i18n.Errorf.
	Journal bool
}

// Méthodes de slog qui journalisent, avec le rang de leur message parmi les arguments.
var methodesLog = map[string]int{
	"Debug": 0, "Info": 0, "Warn": 0, "Error": 0,
	"DebugContext": 1, "InfoContext": 1, "WarnContext": 1, "ErrorContext": 1,
	"Log": 2, "LogAttrs": 2,
}

// Fonctions de slog qui font un attribut : le premier argument est son nom.
var attributs = map[string]bool{"String": true, "Int": true, "Int64": true, "Uint64": true, "Float64": true,
	"Bool": true, "Duration": true, "Time": true, "Any": true, "Group": true}

// Extract rend {clé: gabarit} pour tout le code sous root (tests exclus), et les erreurs : les formats
// d'i18n.F et d'i18n.Errorf, les messages littéraux des appels slog (Debug, Info, Warn, Error, Log et
// leurs variantes Context, sur un *slog.Logger ou le paquet slog) et les noms d'attributs littéraux.
func Extract(root string) (map[string]Gabarit, []error) {
	out := map[string]Gabarit{}
	var errs []error
	fset := token.NewFileSet()
	var files []*ast.File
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
		files = append(files, f)
		return nil
	})
	if walk != nil {
		errs = append(errs, walk)
	}
	loggers := loggerNames(files)
	add := func(pos token.Position, tpl string, args []string, journal bool) {
		k := i18n.Key(tpl)
		if old, dup := out[k]; dup {
			if old.Tpl != tpl {
				errs = append(errs, fmt.Errorf("%s : collision de clé %s : %q et %q", pos, k, old.Tpl, tpl))
			}
			return
		}
		out[k] = Gabarit{Tpl: tpl, Args: args, Journal: journal}
	}
	helpers, params := formatFuncs(fset, files)
	for _, f := range files {
		dir := filepath.Dir(fset.Position(f.Pos()).Filename)
		ast.Inspect(f, func(n ast.Node) bool {
			call, ok := n.(*ast.CallExpr)
			if !ok || len(call.Args) == 0 {
				return true
			}
			pos := fset.Position(call.Pos())
			// Appel d'F ou d'Errorf, ou d'une fonction d'aide qui reçoit un i18n.Format (add, warn…).
			isFmt := false
			switch fn := call.Fun.(type) {
			case *ast.SelectorExpr:
				if pkg, ok := fn.X.(*ast.Ident); ok && pkg.Name == "i18n" && (fn.Sel.Name == "F" || fn.Sel.Name == "Errorf") {
					isFmt = true
				}
			case *ast.Ident:
				isFmt = helpers[dir+"|"+fn.Name]
			}
			if isFmt {
				if id, ok := call.Args[0].(*ast.Ident); ok && params[dir+"|"+id.Name] {
					return true // format transmis tel quel par une fonction d'aide : relevé à son appel
				}
				format, ok := literal(call.Args[0])
				if !ok {
					if _, direct := call.Fun.(*ast.Ident); direct {
						return true // fonction d'aide appelée avec un texte déjà fait (un autre appel d'F) : relevé à part
					}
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
				var args []string
				for _, a := range call.Args[1:] {
					var b bytes.Buffer
					if printer.Fprint(&b, fset, a) == nil {
						args = append(args, b.String())
					}
				}
				add(pos, tpl, args, false)
				return true
			}
			sel, ok := call.Fun.(*ast.SelectorExpr)
			if !ok {
				return true
			}
			rank, isLog := methodesLog[sel.Sel.Name]
			if !isLog || !estLogger(sel.X, loggers) || len(call.Args) <= rank {
				return true
			}
			msg, ok := literal(call.Args[rank])
			if !ok {
				errs = append(errs, fmt.Errorf("%s : message de journal non littéral (%s)", pos, sel.Sel.Name))
				return true
			}
			if t, ok := texteLog(pos, msg, &errs); ok {
				add(pos, t, nil, true)
			}
			for _, key := range clesAttributs(call.Args[rank+1:]) {
				if t, ok := texteLog(pos, key, &errs); ok {
					add(pos, t, nil, true)
				}
			}
			return true
		})
	}
	return out, errs
}

// formatFuncs relève, par dossier, les fonctions d'aide qui reçoivent un format i18n.Format en premier
// argument (variables de fonction, fonctions, paramètres typés vfn ou func(i18n.Format, …)) et les noms
// des paramètres de type i18n.Format. Clé : « dossier|nom ».
func formatFuncs(fset *token.FileSet, files []*ast.File) (helpers, params map[string]bool) {
	helpers, params = map[string]bool{}, map[string]bool{}
	isFormat := func(e ast.Expr) bool {
		s, ok := e.(*ast.SelectorExpr)
		if !ok {
			return false
		}
		p, ok := s.X.(*ast.Ident)
		return ok && p.Name == "i18n" && s.Sel.Name == "Format"
	}
	firstIsFormat := func(ft *ast.FuncType) bool {
		return ft != nil && ft.Params != nil && len(ft.Params.List) > 0 && isFormat(ft.Params.List[0].Type)
	}
	for _, f := range files {
		dir := filepath.Dir(fset.Position(f.Pos()).Filename)
		ast.Inspect(f, func(n ast.Node) bool {
			switch x := n.(type) {
			case *ast.Field:
				if isFormat(x.Type) {
					for _, id := range x.Names {
						params[dir+"|"+id.Name] = true
					}
				}
				ft, isFunc := x.Type.(*ast.FuncType)
				if id, ok := x.Type.(*ast.Ident); (isFunc && firstIsFormat(ft)) || (ok && id.Name == "vfn") {
					for _, id := range x.Names {
						helpers[dir+"|"+id.Name] = true
					}
				}
			case *ast.FuncDecl:
				if firstIsFormat(x.Type) {
					helpers[dir+"|"+x.Name.Name] = true
				}
			case *ast.AssignStmt:
				if len(x.Lhs) == 1 && len(x.Rhs) == 1 {
					if lit, ok := x.Rhs[0].(*ast.FuncLit); ok && firstIsFormat(lit.Type) {
						if id, ok := x.Lhs[0].(*ast.Ident); ok {
							helpers[dir+"|"+id.Name] = true
						}
					}
				}
			}
			return true
		})
	}
	return helpers, params
}

// texteLog rend le gabarit d'un message ou d'un nom d'attribut de journal : le texte lui-même, `%` traité
// comme le fait i18n.Lit (un texte que Template refuse reste tel quel).
func texteLog(pos token.Position, s string, errs *[]error) (string, bool) {
	if place.MatchString(s) {
		*errs = append(*errs, fmt.Errorf("%s : le texte de journal contient déjà une place {n} : %q", pos, s))
		return "", false
	}
	if tpl, ok := i18n.Template(s); ok {
		return tpl, true
	}
	return s, true
}

// clesAttributs rend les noms littéraux d'attributs d'une liste d'arguments slog : « clé, valeur »
// deux à deux, ou un slog.String("clé", v) et consorts.
func clesAttributs(args []ast.Expr) []string {
	var out []string
	for i := 0; i < len(args); {
		if c, ok := args[i].(*ast.CallExpr); ok {
			if s, ok := c.Fun.(*ast.SelectorExpr); ok {
				if p, ok := s.X.(*ast.Ident); ok && p.Name == "slog" && attributs[s.Sel.Name] && len(c.Args) > 0 {
					if k, ok := literal(c.Args[0]); ok {
						out = append(out, k)
					}
					if s.Sel.Name == "Group" {
						out = append(out, clesAttributs(c.Args[1:])...)
					}
				}
			}
			i++
			continue
		}
		if k, ok := literal(args[i]); ok {
			out = append(out, k)
		}
		i += 2
	}
	return out
}

// loggerNames relève les noms (champs, paramètres, variables) typés *slog.Logger, et les variables
// reçues de slog.New, slog.Default ou agentlog.New.
func loggerNames(files []*ast.File) map[string]bool {
	names := map[string]bool{}
	isLoggerType := func(e ast.Expr) bool {
		if st, ok := e.(*ast.StarExpr); ok {
			e = st.X
		}
		s, ok := e.(*ast.SelectorExpr)
		if !ok {
			return false
		}
		p, ok := s.X.(*ast.Ident)
		return ok && p.Name == "slog" && s.Sel.Name == "Logger"
	}
	for _, f := range files {
		ast.Inspect(f, func(n ast.Node) bool {
			switch x := n.(type) {
			case *ast.Field:
				if isLoggerType(x.Type) {
					for _, id := range x.Names {
						names[id.Name] = true
					}
				}
			case *ast.ValueSpec:
				if x.Type != nil && isLoggerType(x.Type) {
					for _, id := range x.Names {
						names[id.Name] = true
					}
				}
			case *ast.AssignStmt:
				if len(x.Rhs) != 1 || len(x.Lhs) != 1 {
					return true
				}
				c, ok := x.Rhs[0].(*ast.CallExpr)
				if !ok {
					return true
				}
				s, ok := c.Fun.(*ast.SelectorExpr)
				if !ok {
					return true
				}
				p, ok := s.X.(*ast.Ident)
				if !ok || !((p.Name == "slog" && (s.Sel.Name == "New" || s.Sel.Name == "Default")) ||
					(p.Name == "agentlog" && s.Sel.Name == "New")) {
					return true
				}
				if id, ok := x.Lhs[0].(*ast.Ident); ok {
					names[id.Name] = true
				}
			}
			return true
		})
	}
	return names
}

// estLogger dit si e est un *slog.Logger : le paquet slog, un nom relevé par loggerNames (a.log,
// logger, s.o.Logger…), ou un logger.With(…) / WithGroup(…) de l'un d'eux.
func estLogger(e ast.Expr, loggers map[string]bool) bool {
	switch x := e.(type) {
	case *ast.Ident:
		return x.Name == "slog" || loggers[x.Name]
	case *ast.SelectorExpr:
		return loggers[x.Sel.Name]
	case *ast.ParenExpr:
		return estLogger(x.X, loggers)
	case *ast.CallExpr:
		if s, ok := x.Fun.(*ast.SelectorExpr); ok && (s.Sel.Name == "With" || s.Sel.Name == "WithGroup") {
			return estLogger(s.X, loggers)
		}
	}
	return false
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
