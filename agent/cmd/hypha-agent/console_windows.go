package main

import "golang.org/x/sys/windows"

// initConsole passe la console en UTF-8 : sinon les accents des textes traduits sortent en caractères
// de la page de code OEM.
func initConsole() { _ = windows.SetConsoleOutputCP(65001) }
