package main

import "time"

type Snapshot struct {
	BatteryC  float64 `json:"battery_c"`
	CPUC      float64 `json:"cpu_c"`
	Percent   int     `json:"percent"`
	Plugged   bool    `json:"plugged"`
	MemAvailM int     `json:"mem_avail_mb"`
	Load1     float64 `json:"load1"`
	At        int64   `json:"at"`
}

type Config struct {
	IntervalS         int            `json:"interval_s"`
	Listen            string         `json:"listen"`
	StateFile         string         `json:"state_file"`
	ServiceDir        string         `json:"service_dir"`
	FakeSensorFile    string         `json:"fake_sensor_file"`
	WarmC             float64        `json:"warm_c"`
	WarmExitC         float64        `json:"warm_exit_c"`
	HotC              float64        `json:"hot_c"`
	HotExitC          float64        `json:"hot_exit_c"`
	CriticalC         float64        `json:"critical_c"`
	CriticalExitC     float64        `json:"critical_exit_c"`
	CriticalHoldS     int            `json:"critical_hold_s"`
	RideChargeHoldS   int            `json:"ride_charge_hold_s"`
	LowBattPct        int            `json:"low_batt_pct"`
	OverchargePct     int            `json:"overcharge_pct"`
	OverchargeExitPct int            `json:"overcharge_exit_pct"`
	RideHotC          float64        `json:"ride_hot_c"`
	AlertCooldownS    int            `json:"alert_cooldown_s"`
	Services          map[string]int `json:"services"`
	MaxPriority       map[string]int `json:"max_priority"`
	RideKeep          []string       `json:"ride_keep"`
	LowBattKeep       []string       `json:"low_batt_keep"`
	DiscordEnv        string         `json:"discord_webhook_env"`
	NtfyEnv           string         `json:"ntfy_topic_env"`
	NtfyServer        string         `json:"ntfy_server"`
	HeartbeatEnv      string         `json:"heartbeat_urls_env"`
	HeartbeatEveryS   int            `json:"heartbeat_every_s"`
}

type Machine struct {
	State         string
	Mode          string
	coolSince     time.Time
	pluggedSince  time.Time
	unpluggedSeen bool
}

func temp(s Snapshot) float64 {
	if s.CPUC > 0 && s.CPUC-8 > s.BatteryC {
		return s.CPUC - 8
	}
	return s.BatteryC
}

func (m *Machine) Next(s Snapshot, c Config, now time.Time) string {
	t := temp(s)
	if s.Plugged {
		if m.pluggedSince.IsZero() {
			m.pluggedSince = now
		}
	} else {
		m.pluggedSince = time.Time{}
		m.unpluggedSeen = true
	}
	if m.Mode == "ride" {
		m.State = "RIDE"
		return m.State
	}
	if m.State == "CRITICAL" {
		if t <= c.CriticalExitC {
			if m.coolSince.IsZero() {
				m.coolSince = now
			}
			if now.Sub(m.coolSince) >= time.Duration(c.CriticalHoldS)*time.Second {
				m.coolSince = time.Time{}
				m.State = "HOT"
			}
		} else {
			m.coolSince = time.Time{}
		}
		if m.State == "CRITICAL" {
			return m.State
		}
	}
	if t >= c.CriticalC {
		m.State = "CRITICAL"
		m.coolSince = time.Time{}
		return m.State
	}
	if m.Mode != "dock" && !s.Plugged {
		if s.Percent < c.LowBattPct {
			m.State = "LOW_BATT"
		} else {
			m.State = "RIDE"
		}
		return m.State
	}
	if m.State == "RIDE" || m.State == "LOW_BATT" {
		if m.Mode != "dock" && now.Sub(m.pluggedSince) < time.Duration(c.RideChargeHoldS)*time.Second {
			return m.State
		}
		if t >= c.WarmExitC {
			m.State = "WARM"
		} else {
			m.State = "NORMAL"
		}
	}
	switch m.State {
	case "HOT":
		if t < c.HotExitC {
			m.State = "WARM"
		}
	case "WARM":
		if t >= c.HotC {
			m.State = "HOT"
		} else if t < c.WarmExitC {
			m.State = "NORMAL"
		}
	case "OVERCHARGE":
		if s.Percent <= c.OverchargeExitPct {
			m.State = "NORMAL"
		}
	default:
		if t >= c.HotC {
			m.State = "HOT"
		} else if t >= c.WarmC {
			m.State = "WARM"
		} else {
			m.State = "NORMAL"
		}
	}
	if (m.State == "NORMAL") && s.Plugged && s.Percent >= c.OverchargePct {
		m.State = "OVERCHARGE"
	}
	return m.State
}

func ShouldRun(service string, state string, c Config) bool {
	prio, ok := c.Services[service]
	if !ok || prio == 0 {
		return true
	}
	if state == "RIDE" {
		for _, k := range c.RideKeep {
			if k == service {
				return true
			}
		}
	}
	if state == "LOW_BATT" {
		for _, k := range c.LowBattKeep {
			if k == service {
				return true
			}
		}
	}
	max, ok := c.MaxPriority[state]
	if !ok {
		return true
	}
	return prio <= max
}
