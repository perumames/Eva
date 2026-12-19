# doll-voice: experiment log

One entry per run. **One change per run**, always compared with the previous kept state.

**How measurements are taken (keep this identical every time):**
- **System memory:** reboot, wait 1 min, `free -m`, take the **available** column.
- **Render memory:** `/usr/bin/time -v`, take **Maximum resident set size** (KB ÷ 1024 = MB).
- **Speed:** 3 runs, log the **median**.
- Numbers also go in `results.xlsx` (same folder). Audio for model changes goes in `logs/audio/runNN_<label>.wav` (same test phrase every time).
- Commit after every run: `git commit -am "Run NN: <change>"`.

---

## Environment

| | |
|---|---|
| Board | Raspberry Pi Zero 2 WH (512 MB, 4× Cortex-A53 @ 1 GHz) |
| OS | Raspberry Pi OS Lite 64-bit (Debian GNU/Linux 13 trixie), Dec 2026 image |
| Kernel | `6.18.65+rpt-rpi-v8` |
| Hostname / user | `Eva` / `eva` |
| Power | PC USB port (switch to a proper 5 V / 2.5 A supply before render benchmarks) |
| Python / ONNX Runtime / NumPy | 3.13.5 / 1.32.0 / 2.5.5 (in `~/doll-voice/.venv`, recorded 2026-12-19) |
| Voicebank | Canary DS v111 (tigermeat), shared `millefeuille_v001` models, potluck vocoder. **For testing only** (CC BY-NC-ND licence) |
| Swap | **On by default, mechanism `zram+file`** (Raspberry Pi's `rpi-swap`, config `/etc/rpi/swap.conf`): `/dev/zram0`, 415 MB, priority 100, 21.9 MB used at idle, **plus `/var/swap` on the SD card as zram writeback** (loop device, written to by `rpi-zram-writeback.timer`). Checked 2026-12-19, before Test 1. **Since Run 1: swap off permanently** (`Mechanism=none`; no zram, no `/var/swap`). Rule: no swap, ever. |
| Test setup | All tests on the Pi itself (Docker fake-Pi bench dropped 19 Dec) |

Update this table whenever any of these change, and note the run number where it changed.

---

## Run 0: baseline (2026-12-18)

- **Hypothesis:** n/a, establishing the starting point.
- **Change:** none. Fresh Lite 64-bit, first-boot resize finished, rebooted once.
- **Result:** **279 MB available.** Linux sees only ~430 MB total (inferred from `ps` %MEM), so ~80 MB of the 512 MB is reserved before Linux starts. Most likely the GPU/display reservation.
- **Observations:** top RSS processes: NetworkManager 18.5 MB, udisksd 12.8 MB, systemd 14.1 MB, polkitd 7.5 MB, journald 8.4 MB (RSS overlaps due to shared libraries).
- **Decision:** baseline. 279 MB is the budget for everything: Python, ONNX Runtime, models and activations.
- **Next:** Run 1, check and trim the GPU/display reservation (`grep -i cma /proc/meminfo`, `vcgencmd get_mem gpu`, `config.txt`). *(Superseded: swap-off became Run 1, the GPU trim moved to Run 2.)*

---

## Run 1: swap off permanently (2026-12-19)

- **Hypothesis:** turning off swap gives clear fit / doesn't-fit results (OOM kill instead of slow thrashing) and protects the SD card. Expected "available" to drop slightly as zram's compressed pages came back into RAM.
- **Change:** rpi-swap drop-in `/etc/rpi/swap.conf.d/90-eva-noswap.conf` with `Mechanism=none` (`pi-setup.sh`, "Swap off" section). Removes zram0 and the `/var/swap` writeback file. Rebooted, waited 1 min.
- **Result:** **282 MB available.** `swapon --show` empty, Swap 0/0/0. `free -m`: total 415, used 132, free 207, buff/cache 128.
- **Δ vs Run 0:** +3 MB. My prediction (a small drop) was wrong: zram's own bookkeeping and compressed pages also cost RAM, and freeing them more than cancels out. A few MB is also within normal reboot-to-reboot noise.
- **Decision:** keep. **This is a ground rule, not an experiment:** no swap, ever, for all tests, runs and the final doll (user decision, 19 Dec).
- **Surprises / notes:** `free -m` gives the real total directly: **415 MB**, so ~97 MB of the 512 MB is reserved before Linux starts (Run 0's "~430 MB / ~80 MB" was estimated from `ps` and was off). Even bigger prize for the GPU trim.
- **Next:** Run 2, the GPU/display reservation. Or Test 1 first (load the models), since the budget is now fixed and clean.

---

<!-- Template, copy for each run:

## Run NN: <short name> (YYYY-MM-DD)

- **Hypothesis:** what I expect and why
- **Change:** exactly one change (and where it lives in logs/pi-setup.sh)
- **Result:** available MB / peak RSS MB / time (median of 3) / audio file
- **Δ vs previous kept run:**
- **Decision:** keep / revert, and why
- **Surprises / notes:**

-->
