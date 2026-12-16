//go:build !linux

package actions

import (
	"context"
	"errors"
)

func platformUnitFacts(context.Context, string) (map[string]string, error) {
	return nil, errors.New("systemd absent")
}

func resetFailed(context.Context, string) (int, string) {
	return -1, "non pris en charge sur ce système"
}
