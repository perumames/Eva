# doll-voice: TODO

Sections are in priority order.

---

## 1. Rewrite the README

**Where it stands:** rewritten. `README.md` currently covers: an introduction with the three phases of the project, the folder tree, setup (the Pi, OS configuration, Python environment, voicebank), the scripts, logging, and the licence.

**To do:**
- ~~Rewrite it in your own style.~~ Done 20 Dec.
- ~~Write a section in the README that covers the logging framework.~~ Done 22 Dec.

---

## 2. Review and rewrite measuring and logging

**Where it stands:** restructured 20 Dec. The method is at the top of `logs/log.md` and in CLAUDE.md.
- Every experiment is a **Change**: one thing changed, with a shared number across all areas (Change 0, 1, 2…, gives the order) and an area number (`OS-N`, `CH-N`, `R-N`). Runs 0–3 became Changes 0–3 (OS-0 to OS-3).
- **Before is re-measured** right before each Change; Δ = after − before within the entry.
- `results.xlsx`: one sheet per area. **OS** has real columns (change_no, os_no, date, change, available_mb_before, available_mb_after, kept, notes). **Chiaki** has real columns too (change_no, ch_no, date, change, available_mb_before, peak_ram_mb, total_load_s, completed, kept, notes). **Renderer** (change_no, r_no) has placeholder columns A, B, C after those.
- `available_mb`: reboot, wait 1 min, `free -m`, "available" column. `peak_ram_mb`: `/usr/bin/time -v`, "Maximum resident set size".
- Audio: `logs/audio/changeNN_label.wav`. Git: one commit per Change (`Change NN: <change>`).
- Swap (decided 22 Dec): `swapon --show` only needs checking after a reflash or a big OS update, not before each measurement. After each measurement: `vcgencmd get_throttled`.
- A written prediction before each Change.
- No set tests (decided 22 Dec): each Change defines its own measurements, and its entry says what was measured and how.

**To do:**
- Design the columns of the **Renderer** sheet (currently A, B, C).
- Review the measuring method (`free -m`, `time -v`).
- Review the audio clip convention (`changeNN_label.wav`, the test phrase).
- ~~Rename Runs to Changes; split `results.xlsx` by area; re-measured before/after; rewrite the `log.md` template; `change_no` + area number on every sheet; `[Claude-led]` tag; update `log.md`, CLAUDE.md, `pi-setup.sh`.~~ Done 20 Dec.
- ~~README: add a logging section.~~ Done 22 Dec (written by Claude).

---

## 3. Eva's operating system

**Where it stands:** everything lives in `logs/pi-setup.sh`. Changes 0–3 (OS-0 to OS-3) done; 331 MB available after Change 3.
- Change 0 (OS-0): baseline, 279 MB
- Change 1 (OS-1): swap off permanently, 282 MB
- Change 2 (OS-2): display reservation off (`gpu_mem=16`, KMS off), 333 MB
- Change 3 (OS-3): udisks2 removed, 331 MB (noise)
- Re-measured right before Change 4: 333 MB

Constraints: no swap, ever. Never remove Wi-Fi, SSH or audio.

**To do:**
- Remove polkit (planned, gets its Change number when it runs; commented out in `pi-setup.sh`). Check first whether polkitd is even running after a fresh boot (it's D-Bus-activated, like udisks2). Re-test `sudo` and Wi-Fi after.
- journald in RAM only, small cap (planned, commented out).
- NetworkManager replacement: listed as a last resort.
- Access-point mode: Eva emits her own Wi-Fi and the phone joins it. Goes into `pi-setup.sh` as a measured OS Change.
- Decide how the PC reaches Eva over SSH once she's in AP mode (PC joins her network, or Eva switches modes).

---

## 4. Model measurements

**Where it stands:** Change 4 (CH-0) done 22 Dec: `work/load_models/` (RAM cost and load time of each model, one fresh process per model, results to a CSV) was run on the Pi with CHiAKi v1.8.1 as is. Each of the 8 models loads on its own; the largest, `acoustic.onnx`, peaked at 313.2 MB and took 11.8 s. All 8 together were killed at 351.8 MB (333 MB available before). The full table is in `logs/log.md`. This measured loading only, not running the models.

Afterwards the script's kill check was fixed (it marked killed runs as completed). The Change 4 numbers aren't affected.

**To do:**
- ~~Copy `work/load_models/` and the voicebank (~515 MB) to the Pi. Check room with `df -h ~` first.~~ Done 22 Dec.
- ~~Run `load_models.py` and log it as Change 4 (CH-0).~~ Done 22 Dec.
- Properly learn what inter-op and intra-op threads are, and how they relate to cores, threads and ONNX Runtime's execution modes (`load_models` now uses parallel mode, one inter-op thread per core, 1 intra-op thread).

---

## 5. Renderer

**Where it stands:** not started. Your own Python + ONNX Runtime pipeline, running on Eva. It's a sub-project with its own folder, `work/renderer/` (created 22 Dec, empty). OpenUtau's source (renderer and DiffSinger phonemizer) is a reference for stage order and expected inputs. OpenUtau itself doesn't run on Eva; it's used on the PC to compare against.

**Approach (decided 22 Dec):** a Minimum Viable Product first. The first goal is Eva producing the word "Hello"; the rest is added step by step after that. To find which stage is wrong, compare with OpenUtau one stage at a time.

**Logging (decided 22 Dec):** big milestones go in `logs/log.md` as `R-N` Changes, so RAM use can be compared. Small progress reports, challenges and solutions, and the OpenUtau work go in `logs/renderer-log.md`.

**To do:**
- **MVP: "Hello".** Decide which acoustic model inputs are typed in by hand and which come from a model.
- Work out how to get OpenUtau's in-between values (not just its final audio) for the comparisons.
- Decide what to measure the first time it runs (Renderer sheet columns, section 2).
- Phonemizer: lyrics → phonemes. CHiAKi's dictionaries are YAML (`dsdur/dsdict-*.yaml`), so either a YAML library on Eva or a one-time JSON conversion on the PC.
- Duration stage: `linguistic-dur.onnx` + `dur.onnx`.
- Pitch stage: `linguistic-pitch.onnx` + `pitch.onnx`.
- Variance stage: `linguistic-variance.onnx` + `variance.onnx` (breathiness, tension).
- Acoustic stage: `acoustic.onnx` → mel spectrogram.
- Vocoder stage: `chiaki_vocoder_2026.12.1.onnx` → audio (44.1 kHz).
- Song format: notes, lyrics, pitch / breathiness / tension curves, steps, key shift, speed. Everything the GUI can edit has to be something the renderer understands.

---

## 6. Web GUI

**Where it stands:** not started. A separate milestone from making her sing.

**To do:**
- Piano roll (OpenUtau-style) in the phone's browser: HTML/JS/CSS served by Eva once; drawing, editing and undo run on the phone.
- Sending the song to Eva as data (notes, lyrics, curves, settings), and a play button.
- Python web server on Eva.
- Decide whether the web server and the renderer share one process or run as two (this changes what `time -v` measures and what counts in Eva's RAM budget).

---

## 7. Her voice

**Where it stands:** CHiAKi v1.8.1 is the test bank. Its terms allow converting and quantising the models to run them and publishing audio with the credit "Vocal: CHiAKi (DiffSinger)". They forbid extracting weights to train, fine-tune or merge, and distributing the voicebank on its own.

Target: a cute, husky, quiet girl voice. No visual-novel or voice-actor clips, no paid commission.

**To do:**
- Find voicebanks or datasets whose terms allow AI training, derivatives and public demos.
- Choose how to blend them: raw audio (UTAU banks, published datasets) or an offline voice-conversion step on the PC, then one DiffSinger model.
- Your own DiffSinger model (unmodified openvpi code, your own data and config) on your GPU.
- Check how breathiness / tension render settings contribute to "husky".
- Test on the real tiny speaker (soft, breathy voices can get lost on small speakers).

---

## 8. Hardware and Bag

**Where it stands:** Eva (Pi Zero 2 WH) runs headless over SSH, powered from a PC USB port. microSD card done. Bag chosen: Aitai Kuji 1/4 ita bag with display window, light blue, brain compartment under a foam floor, inner waist strap. The voice must never depend on the bag.

**To do:**
- 5 V / 2.5 A micro-USB power supply.
- Audio out: I2S amp board (e.g. MAX98357A) plus a 4–8 Ω speaker on the GPIO header.
- USB power bank for the bag.
- Watch `vcgencmd get_throttled` during long renders before buying any cooling.
- **Return decision for the Pi by 6 Feb 2027.**
- Bag: total cost (shipping + import VAT), strap details, interior, ordering (made to order, 4–12 weeks, Express Air Mail only).
