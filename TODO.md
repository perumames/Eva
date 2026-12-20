# doll-voice: TODO

Sections are in priority order.

---

## 1. Rewrite the README

**Where it stands:** `README.md` currently covers: a short intro and disclaimer, the folder tree, the voicebank and licence notes, one-time Pi setup, copying files to the Pi, running a test, Test 1, reading the results, troubleshooting, logging, and the plan.

**To do:**
- Rewrite it in your own style.

---

## 2. Review and rewrite measuring and logging

**Where it stands:** the method is written down in `logs/log.md` (top of the file) and in CLAUDE.md, and was used for Runs 0–3.
- System memory: reboot, wait 1 min, `free -m`, "available" column.
- Render memory: `/usr/bin/time -v`, "Maximum resident set size".
- Speed: median of 3 runs.
- One change per run, compared with the previous kept state: hypothesis, change, before, result, Δ, decision, notes.
- Records: `log.md` (narrative), `results.xlsx` (numbers), `logs/audio/runNN_label.wav` (same test phrase after every model change), one git commit per run (`Run NN: <change>`).
- Before each test: `swapon --show` empty, logged. After: `vcgencmd get_throttled`.
- A written prediction before each run.

**To do:**
- Review the measuring method (`free -m`, `time -v`, median of 3).
- Review the run template at the bottom of `log.md`.
- Review the columns of `results.xlsx` (run, date, area, change, avail_mb, peak_rss_mb, time_s, audio_file, kept, notes).
- Review the audio clip convention (`runNN_label.wav`, the test phrase).
- Review the git convention (one commit per run).
- Rewrite whatever the review changes, in `log.md`, CLAUDE.md and README.md.

---

## 3. Eva's operating system

**Where it stands:** everything lives in `logs/pi-setup.sh`. Runs 0–3 done; 331 MB available after Run 3.
- Run 0: baseline, 279 MB
- Run 1: swap off permanently, 282 MB
- Run 2: display reservation off (`gpu_mem=16`, KMS off), 333 MB
- Run 3: udisks2 removed, 331 MB (noise)

Constraints: no swap, ever. Never remove Wi-Fi, SSH or audio.

**To do:**
- Run 4: remove polkit (planned, commented out in `pi-setup.sh`). Check first whether polkitd is even running after a fresh boot (it's D-Bus-activated, like udisks2). Re-test `sudo` and Wi-Fi after.
- Run 5: journald in RAM only, small cap (planned, commented out).
- NetworkManager replacement: listed as a last resort.
- Access-point mode: Eva emits her own Wi-Fi and the phone joins it. Goes into `pi-setup.sh` as a measured run.
- Decide how the PC reaches Eva over SSH once she's in AP mode (PC joins her network, or Eva switches modes).

---

## 4. Model tests

**Where it stands:** `work/load_models.py` (Test 1) is written and not yet run. The Pi venv is set up (Python 3.13.5, onnxruntime 1.32.0, NumPy 2.5.5). The CHiAKi v1.8.1 voicebank is on the PC, not yet on the Pi.

**To do:**
- Copy `load_models.py` and the voicebank (~515 MB) to the Pi. Check room with `df -h ~` first.
- Test 1: RAM cost of loading each of the 8 models alone, then all together. Log it.
- Test 2: the vocoder alone on a dummy mel (~5 s of audio), peak RAM. Not written yet.
- Test 3: the full pipeline end to end (linguistic/duration, pitch, variance, acoustic, vocoder). Needs the renderer (section 5).

---

## 5. Renderer

**Where it stands:** not started. Your own Python + ONNX Runtime pipeline, running on Eva. OpenUtau's source (renderer and DiffSinger phonemizer) is a reference for stage order and expected inputs, not something to run.

**To do:**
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
