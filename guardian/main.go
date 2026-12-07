package main

import (
	"bytes"
	"context"
	"encoding/json"
	"flag"
	"fmt"
	"log"
	"net/http"
	"os"
	"os/exec"
	"path/filepath"
	"sort"
	"strconv"
	"strings"
	"sync"
	"syscall"
	"time"
)

type Guardian struct {
	cfg       Config
	m         Machine
	mu        sync.Mutex
	snap      Snapshot
	paused    map[string]bool
	lastAlert map[string]time.Time
	since     time.Time
}

func readSensors(c Config) Snapshot {
	s := Snapshot{At: time.Now().Unix(), BatteryC: 30, Percent: 80, Plugged: true}
	if c.FakeSensorFile != "" {
		if b, err := os.ReadFile(c.FakeSensorFile); err == nil {
			_ = json.Unmarshal(b, &s)
			s.At = time.Now().Unix()
			return s
		}
	}
	ctx, cancel := context.WithTimeout(context.Background(), 6*time.Second)
	defer cancel()
	if out, err := exec.CommandContext(ctx, "termux-battery-status").Output(); err == nil {
		var b map[string]any
		if json.Unmarshal(out, &b) == nil {
			if v, ok := b["temperature"].(float64); ok {
				s.BatteryC = v
			}
			if v, ok := b["percentage"].(float64); ok {
				s.Percent = int(v)
			}
			if v, ok := b["plugged"].(string); ok {
				s.Plugged = v != "UNPLUGGED"
			}
		}
	}
	zones, _ := filepath.Glob("/sys/class/thermal/thermal_zone*/temp")
	for _, z := range zones {
		b, err := os.ReadFile(z)
		if err != nil {
			continue
		}
		v, err := strconv.ParseFloat(strings.TrimSpace(string(b)), 64)
		if err != nil {
			continue
		}
		if v > 1000 {
			v = v / 1000
		}
		if v > s.CPUC && v < 120 {
			s.CPUC = v
		}
	}
	if b, err := os.ReadFile("/proc/meminfo"); err == nil {
		for _, line := range strings.Split(string(b), "\n") {
			if strings.HasPrefix(line, "MemAvailable:") {
				f := strings.Fields(line)
				if len(f) > 1 {
					kb, _ := strconv.Atoi(f[1])
					s.MemAvailM = kb / 1024
				}
			}
		}
	}
	if b, err := os.ReadFile("/proc/loadavg"); err == nil {
		f := strings.Fields(string(b))
		if len(f) > 0 {
			s.Load1, _ = strconv.ParseFloat(f[0], 64)
		}
	}
	return s
}

func (g *Guardian) pid(service string) int {
	b, err := os.ReadFile(filepath.Join(g.cfg.ServiceDir, service, "supervise", "pid"))
	if err != nil {
		return 0
	}
	p, _ := strconv.Atoi(strings.TrimSpace(string(b)))
	return p
}

func signalTree(pid int, sig syscall.Signal) error {
	if pgid, err := syscall.Getpgid(pid); err == nil && pgid == pid {
		return syscall.Kill(-pgid, sig)
	}
	return syscall.Kill(pid, sig)
}

func (g *Guardian) apply(state string) {
	names := make([]string, 0, len(g.cfg.Services))
	for n := range g.cfg.Services {
		names = append(names, n)
	}
	sort.Strings(names)
	for _, n := range names {
		run := ShouldRun(n, state, g.cfg)
		pid := g.pid(n)
		if pid == 0 {
			continue
		}
		if !run && !g.paused[n] {
			if err := signalTree(pid, syscall.SIGSTOP); err == nil {
				g.paused[n] = true
				log.Printf("paused %s pid %d", n, pid)
			}
		} else if run && g.paused[n] {
			if err := signalTree(pid, syscall.SIGCONT); err == nil {
				g.paused[n] = false
				log.Printf("resumed %s pid %d", n, pid)
			}
		}
	}
}

func post(url string, body []byte, headers map[string]string) {
	req, err := http.NewRequest("POST", url, bytes.NewReader(body))
	if err != nil {
		return
	}
	for k, v := range headers {
		req.Header.Set(k, v)
	}
	c := &http.Client{Timeout: 10 * time.Second}
	if r, err := c.Do(req); err == nil {
		r.Body.Close()
	}
}

func (g *Guardian) alert(key, text string) {
	if t, ok := g.lastAlert[key]; ok && time.Since(t) < time.Duration(g.cfg.AlertCooldownS)*time.Second {
		return
	}
	g.lastAlert[key] = time.Now()
	log.Printf("ALERT %s", text)
	if u := os.Getenv(g.cfg.DiscordEnv); u != "" {
		b, _ := json.Marshal(map[string]string{"content": "[guardian] " + text})
		go post(u, b, map[string]string{"Content-Type": "application/json"})
	}
	if t := os.Getenv(g.cfg.NtfyEnv); t != "" {
		go post(strings.TrimRight(g.cfg.NtfyServer, "/")+"/"+t, []byte(text), map[string]string{"Title": "Phone guardian"})
	}
}

func (g *Guardian) status() map[string]any {
	g.mu.Lock()
	defer g.mu.Unlock()
	paused := []string{}
	for k, v := range g.paused {
		if v {
			paused = append(paused, k)
		}
	}
	sort.Strings(paused)
	return map[string]any{"state": g.m.State, "mode": g.m.Mode, "battery_c": g.snap.BatteryC, "cpu_c": g.snap.CPUC,
		"percent": g.snap.Percent, "plugged": g.snap.Plugged, "mem_avail_mb": g.snap.MemAvailM, "load1": g.snap.Load1,
		"paused": paused, "since": g.since.Unix(), "at": g.snap.At}
}

func (g *Guardian) tick() {
	s := readSensors(g.cfg)
	g.mu.Lock()
	prev := g.m.State
	st := g.m.Next(s, g.cfg, time.Now())
	g.snap = s
	if st != prev {
		g.since = time.Now()
	}
	g.apply(st)
	g.mu.Unlock()
	if st != prev {
		g.alert("state_"+st, fmt.Sprintf("state %s -> %s (battery %.1fC cpu %.1fC charge %d%% plugged %v)", prev, st, s.BatteryC, s.CPUC, s.Percent, s.Plugged))
	}
	if st == "RIDE" && temp(s) >= g.cfg.RideHotC {
		g.alert("ride_hot", fmt.Sprintf("phone hot on ride: %.1fC", temp(s)))
	}
	b, _ := json.Marshal(g.status())
	tmp := g.cfg.StateFile + ".tmp"
	if os.WriteFile(tmp, b, 0o644) == nil {
		_ = os.Rename(tmp, g.cfg.StateFile)
	}
}

func (g *Guardian) heartbeat() {
	urls := strings.Fields(strings.ReplaceAll(os.Getenv(g.cfg.HeartbeatEnv), ",", " "))
	if len(urls) == 0 {
		return
	}
	every := time.Duration(g.cfg.HeartbeatEveryS) * time.Second
	for {
		b, _ := json.Marshal(g.status())
		for _, u := range urls {
			post(u, b, map[string]string{"Content-Type": "application/json"})
		}
		time.Sleep(every)
	}
}

func main() {
	path := flag.String("config", "config/guardian.json", "config path")
	once := flag.Bool("once", false, "run one tick and print status")
	flag.Parse()
	raw, err := os.ReadFile(*path)
	if err != nil {
		log.Fatal(err)
	}
	var c Config
	if err := json.Unmarshal(raw, &c); err != nil {
		log.Fatal(err)
	}
	if v := os.Getenv("GUARDIAN_FAKE_SENSOR"); v != "" {
		c.FakeSensorFile = v
	}
	if v := os.Getenv("PN_DATA"); v != "" {
		c.StateFile = filepath.Join(v, "guardian_state.json")
	}
	_ = os.MkdirAll(filepath.Dir(c.StateFile), 0o755)
	g := &Guardian{cfg: c, m: Machine{State: "NORMAL", Mode: "auto"}, paused: map[string]bool{}, lastAlert: map[string]time.Time{}, since: time.Now()}
	if *once {
		g.tick()
		b, _ := json.MarshalIndent(g.status(), "", "  ")
		fmt.Println(string(b))
		return
	}
	http.HandleFunc("/status", func(w http.ResponseWriter, r *http.Request) {
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(g.status())
	})
	http.HandleFunc("/mode", func(w http.ResponseWriter, r *http.Request) {
		if r.Method != "POST" {
			http.Error(w, "POST only", 405)
			return
		}
		m := r.URL.Query().Get("set")
		if m != "ride" && m != "dock" && m != "auto" {
			http.Error(w, "set must be ride, dock or auto", 400)
			return
		}
		g.mu.Lock()
		g.m.Mode = m
		g.mu.Unlock()
		g.tick()
		w.Header().Set("Content-Type", "application/json")
		_ = json.NewEncoder(w).Encode(g.status())
	})
	go func() { log.Fatal(http.ListenAndServe(c.Listen, nil)) }()
	go g.heartbeat()
	log.Printf("guardian up on %s", c.Listen)
	for {
		g.tick()
		time.Sleep(time.Duration(c.IntervalS) * time.Second)
	}
}
