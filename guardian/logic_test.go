package main

import (
	"testing"
	"time"
)

func cfg() Config {
	return Config{WarmC: 39, WarmExitC: 37, HotC: 42, HotExitC: 39, CriticalC: 46, CriticalExitC: 40, CriticalHoldS: 180,
		RideChargeHoldS: 120, LowBattPct: 35, OverchargePct: 85, OverchargeExitPct: 80,
		Services:    map[string]int{"router": 0, "llamaswap": 2, "kitestream": 1, "lf_worker": 3, "bg_worker": 4},
		MaxPriority: map[string]int{"NORMAL": 4, "WARM": 2, "HOT": 2, "CRITICAL": 0, "RIDE": 0, "LOW_BATT": 0, "OVERCHARGE": 4},
		RideKeep:    []string{"kitestream"}}
}

func TestHeatLadder(t *testing.T) {
	c := cfg()
	m := Machine{State: "NORMAL", Mode: "auto"}
	now := time.Now()
	steps := []struct {
		temp float64
		want string
	}{{35, "NORMAL"}, {39.2, "WARM"}, {38, "WARM"}, {42.1, "HOT"}, {40, "HOT"}, {38.9, "WARM"}, {36.9, "NORMAL"}}
	for _, s := range steps {
		got := m.Next(Snapshot{BatteryC: s.temp, Percent: 70, Plugged: true}, c, now)
		if got != s.want {
			t.Fatalf("temp %.1f got %s want %s", s.temp, got, s.want)
		}
	}
}

func TestCriticalHold(t *testing.T) {
	c := cfg()
	m := Machine{State: "NORMAL", Mode: "auto"}
	now := time.Now()
	if m.Next(Snapshot{BatteryC: 46.5, Percent: 70, Plugged: true}, c, now) != "CRITICAL" {
		t.Fatal("want CRITICAL")
	}
	if m.Next(Snapshot{BatteryC: 39, Percent: 70, Plugged: true}, c, now.Add(60*time.Second)) != "CRITICAL" {
		t.Fatal("must hold CRITICAL until cool for hold time")
	}
	if got := m.Next(Snapshot{BatteryC: 39, Percent: 70, Plugged: true}, c, now.Add(250*time.Second)); got != "HOT" && got != "WARM" {
		t.Fatalf("want to leave CRITICAL, got %s", got)
	}
}

func TestRideAndDock(t *testing.T) {
	c := cfg()
	m := Machine{State: "NORMAL", Mode: "auto"}
	now := time.Now()
	if m.Next(Snapshot{BatteryC: 33, Percent: 70, Plugged: false}, c, now) != "RIDE" {
		t.Fatal("unplugged should be RIDE")
	}
	if m.Next(Snapshot{BatteryC: 33, Percent: 30, Plugged: false}, c, now) != "LOW_BATT" {
		t.Fatal("low battery unplugged should be LOW_BATT")
	}
	if m.Next(Snapshot{BatteryC: 33, Percent: 30, Plugged: true}, c, now.Add(10*time.Second)) != "LOW_BATT" {
		t.Fatal("should hold until plugged for hold time")
	}
	if m.Next(Snapshot{BatteryC: 33, Percent: 40, Plugged: true}, c, now.Add(200*time.Second)) != "NORMAL" {
		t.Fatal("should return to NORMAL after plug hold")
	}
	m.Mode = "dock"
	if m.Next(Snapshot{BatteryC: 33, Percent: 70, Plugged: false}, c, now) != "NORMAL" {
		t.Fatal("dock mode ignores unplug")
	}
	m.Mode = "ride"
	if m.Next(Snapshot{BatteryC: 30, Percent: 70, Plugged: true}, c, now) != "RIDE" {
		t.Fatal("forced ride")
	}
}

func TestOvercharge(t *testing.T) {
	c := cfg()
	m := Machine{State: "NORMAL", Mode: "auto"}
	now := time.Now()
	if m.Next(Snapshot{BatteryC: 33, Percent: 90, Plugged: true}, c, now) != "OVERCHARGE" {
		t.Fatal("want OVERCHARGE")
	}
	if m.Next(Snapshot{BatteryC: 33, Percent: 79, Plugged: true}, c, now) != "NORMAL" {
		t.Fatal("want NORMAL after drop")
	}
}

func TestShouldRun(t *testing.T) {
	c := cfg()
	cases := []struct {
		svc, st string
		want    bool
	}{{"router", "CRITICAL", true}, {"lf_worker", "WARM", false}, {"llamaswap", "HOT", true}, {"llamaswap", "CRITICAL", false},
		{"kitestream", "RIDE", true}, {"llamaswap", "RIDE", false}, {"bg_worker", "NORMAL", true}}
	for _, k := range cases {
		if ShouldRun(k.svc, k.st, c) != k.want {
			t.Fatalf("%s in %s want %v", k.svc, k.st, k.want)
		}
	}
}
