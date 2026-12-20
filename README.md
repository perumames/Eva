# doll-voice: testing on Eva (the real Pi Zero 2 WH)

All tests run on the real board, `Eva` (user `eva`), over SSH. The PC is only where you edit files and keep the logs. Scripts get copied to the Pi and run there.

DISCLAIMER: This project makes heavy use of Claude Code and is intended for my own personal use

```
doll-voice\
├── README.md            ← this file
├── HOW-IT-WORKS.md      ← explainer (private, not in this repo)
├── CLAUDE.md            ← project context for Claude Code (private, not in this repo)
├── logs\
│   ├── log.md           ← experiment log (one entry per run)
│   ├── results.xlsx     ← numbers only, one row per run
│   ├── pi-setup.sh      ← every OS change on the Pi (run with sudo)
│   └── audio\           ← test-phrase renders, runNN_label.wav
└── work\                ← what gets copied to the Pi (~/doll-voice)
    ├── load_models.py   ← Test 1: RAM cost of loading each model
    └── voicebank\       ← DiffSinger voicebank(s) (not in this repo, see below)
```

**The voicebank is not included.** Benchmarks use [CHiAKi v1.8.1](https://huggingface.co/chiakic/chiaki-diffsinger) ([chiaki.ch](https://chiaki.ch)). Its terms don't allow distributing the voicebank on its own, so download `Chiaki.zip` from the author and extract it into `work\voicebank\` (it becomes `work\voicebank\Chiaki\`). Its vocoder is Apache 2.0.

**Test renders** in `logs\audio\` are made with it. Vocal: CHiAKi (DiffSinger).

**License:** the code and docs in this repo are MIT ([LICENSE](LICENSE)). That doesn't cover any voicebank: those keep their own authors' licences.

(`work\.venv` and `work\.idea` are for PyCharm on the PC. Don't copy them to the Pi.)

---

## One-time setup on the Pi

SSH in from PowerShell on the PC:

```powershell
ssh eva@Eva.local
```

Then, on the Pi:

```bash
sudo apt update
sudo apt install -y time python3-venv
mkdir -p ~/doll-voice
python3 -m venv ~/doll-voice/.venv
~/doll-voice/.venv/bin/pip install onnxruntime numpy psutil
```

- `time` gives you GNU `/usr/bin/time -v`, which reports peak RAM. The shell's built-in `time` doesn't.
- The venv is needed because Debian won't let `pip` install into the system Python.
- Write the installed versions into the environment table in `logs\log.md`:
  ```bash
  ~/doll-voice/.venv/bin/python -c "import onnxruntime, numpy, sys; print(sys.version, onnxruntime.__version__, numpy.__version__)"
  ```

---

## Copying files to the Pi (from PowerShell on the PC)

From the `doll-voice` folder:

```powershell
scp work\load_models.py eva@Eva.local:~/doll-voice/
```

```powershell
scp -r work\voicebank eva@Eva.local:~/doll-voice/
```

- The voicebank is ~515 MB, so copy it once. Check there's room first with `df -h ~` on the Pi.
- After editing a script on the PC, re-copy just that script.

---

## Running a test (on the Pi)

```bash
cd ~/doll-voice
source .venv/bin/activate
/usr/bin/time -v python load_models.py
```

Before each test, check two things and note them in the log:

1. **Free memory:** `free -m`, "available" column. Run 0 baseline: 279 MB.
2. **Swap:** `swapon --show`. On the real board, going over the memory limit doesn't always mean an instant "Killed". If swap is on, the Pi may start swapping instead: very slow, it wears the SD card, and the results look like success. Write down whether swap was on.

Power: the Pi is still powered from a PC USB port. Heavy loads can cause undervoltage and random crashes. Check `vcgencmd get_throttled` after a test (`0x0` = all good), and get the 5 V / 2.5 A supply before real render benchmarks.

---

## Test 1: `load_models.py`

Finds every `.onnx` file under `voicebank/` (including subfolders) and measures:

- **Each model alone**: RAM cost of loading it, file size, load time, and its input and output names and shapes (you'll need these later to chain the models into a full render).
- **All models together**: total RAM with everything loaded. Pessimistic: CHiAKi has 8 models (~512 MB of files), and a real render loads one stage at a time.

Check another folder instead with: `python load_models.py ~/doll-voice/some_folder`

---

## Reading the results

| What you see | What it means |
|---|---|
| `Maximum resident set size (kbytes)` | Peak RAM of the whole run. Divide by 1024 for MB. **This is the key number.** |
| `RAM +X MB` per model | What that model costs just to sit in memory |
| `Killed` / exit status **137** | The kernel's out-of-memory killer stopped it. **That's a result, not a bug.** Log it. Confirm with `sudo dmesg \| grep -i oom`. |
| Run becomes extremely slow, Pi unresponsive | Probably swapping. Ctrl+C, log it as "over the limit (swapping)". |
| Load / render times | Real Pi numbers. Use the median of 3 runs. |

Rule of thumb: if *loading* a single model is near the available memory, fp32 leaves no room for rendering.

---

## Troubleshooting

| Problem | Fix |
|---|---|
| `ssh: Could not resolve hostname eva.local` | Use the Pi's IP address instead (check your router's device list). |
| `/usr/bin/time: No such file or directory` | `sudo apt install -y time` |
| `ModuleNotFoundError: onnxruntime` | You forgot `source .venv/bin/activate`. |
| `No .onnx files found` | The voicebank isn't in `~/doll-voice/voicebank/` yet, or it's still zipped. |

---

## Logging

Every run gets an entry in `logs\log.md` (template at the bottom of that file) and a row in `logs\results.xlsx`. Keep failures too. This log becomes the fp32 vs int8 singing comparison that doesn't exist online yet.

---

## The plan (in order)

1. **Measure fp32**: load-only test (this), then vocoder alone, then full pipeline.
2. **Optimize**: chunked vocoder rendering, int8 quantization, listen and compare.
3. **OS trims** (alongside): GPU memory reservation, then daemons. Each one goes into `logs\pi-setup.sh` and gets measured with `free -m`. No swap or zram, ever: swap stays off.
