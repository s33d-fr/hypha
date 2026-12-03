//go:build windows

package integrations

import "github.com/yusufpapurcu/wmi"

// dynamicLow : début de la plage dynamique de Windows pour un protocole (« netsh int ipv4 set
// dynamicport »), lu par WMI dans MSFT_NetTCPSetting ou MSFT_NetUDPSetting : le plus petit début
// des profils renseignés. 0 si la lecture échoue (dernière lecture gardée, voir dynamicRange).
func dynamicLow(proto string) uint32 {
	class := "MSFT_NetTCPSetting"
	if proto == "udp" {
		class = "MSFT_NetUDPSetting"
	}
	var rows []struct {
		DynamicPortRangeStartPort *uint16
	}
	if err := wmi.QueryNamespace("SELECT DynamicPortRangeStartPort FROM "+class, &rows, `root\StandardCimv2`); err != nil {
		return 0
	}
	var low uint32
	for _, r := range rows {
		if r.DynamicPortRangeStartPort == nil || *r.DynamicPortRangeStartPort == 0 {
			continue
		}
		if v := uint32(*r.DynamicPortRangeStartPort); low == 0 || v < low {
			low = v
		}
	}
	return low
}
