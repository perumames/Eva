# Eva: 3 Part Project
## Introduction

Project Eva is my attempt at getting a doll to sing via a Raspberry Pi Zero 2W attached to her doll bag.

The vision involves me grabbing my phone and connecting to her Wi-Fi access point, opening her web app which would be an OpenUTAU style piano roll editor, composing a song using her voicebank, and playing the song through some speakers on the bag.

This project is purely for my own personal use and learning.

Claude is heavily used in all aspects of this project.

### 1. Fitting a DiffSinger model into a RaspberryPi Zero 2W

The first phase of this project involves taking a DiffSinger voicebank and making it work within the heavily limited resources of a RaspberryPI Zero 2W. This includes trimming the voicebank itself and writing a lightweight renderer. 

### 2. Web-Base Piano-Roll Editor via Wi-Fi for DiffSinger

The second phase of this project involves writing a web-based piano-roll editor in the style of OpenUTAU that will be rendered by a phone connecting through the Wi-Fi access point emitted by the Pi Zero 2W. This allows for easy and lightweight access to most if not all of the optimized DiffSinger model's capabilities.

### 3. Custom DiffSinger Voicebank

The third and final phase has me training my own DiffSinger Voicebank to be the personalized voice of the doll, replacing the previously used voicebank.

## Files

```
doll-voice\
├── README.md          ← this file
├── TODO.md
├── LICENSE            ← MIT, for the code and docs
├── logs\
│   ├── log.md         ← experiment log, one entry per Change
│   ├── renderer-log.md ← progress reports on the renderer
│   ├── results.xlsx   ← the numbers, one sheet per area (OS, Chiaki, Renderer)
│   ├── pi-setup.sh    ← every OS change on the Pi
│   └── audio\         ← test renders, changeNN_label.wav
└── work\              ← copied to ~/doll-voice on the Pi
    ├── load_models\   ← RAM cost and load time of each model, one process per model
    ├── renderer\      ← the renderer (not started; first goal: "Hello")
    └── voicebank\     ← DiffSinger voicebank (not included, see Setup)
```

## Setup

Everything runs on the Pi itself. The PC is only used to edit files and copy them over SSH. Commands for the PC are PowerShell; commands for the Pi are bash.

### 1. The Pi

Raspberry Pi OS Lite 64-bit (Debian 13 trixie), flashed with Raspberry Pi Imager, with Wi-Fi and SSH set up in Imager. Hostname `Eva`, user `eva`.

Connect from the PC:

```powershell
ssh eva@Eva.local
```

If the hostname doesn't resolve, use the Pi's IP address from the router's device list.

### 2. OS configuration

All OS changes are in `logs/pi-setup.sh` (see [Scripts](#scripts)). Copy it over, run it, then reboot:

```powershell
scp logs\pi-setup.sh eva@Eva.local:~/
```

```bash
sudo bash ~/pi-setup.sh
sudo reboot
```

### 3. Python environment

On the Pi:

```bash
sudo apt update
sudo apt install -y time python3-venv
mkdir -p ~/doll-voice
python3 -m venv ~/doll-voice/.venv
~/doll-voice/.venv/bin/pip install onnxruntime numpy
```

- `time` installs GNU `/usr/bin/time`, whose `-v` flag reports peak RAM. The shell's built-in `time` doesn't.
- The venv is needed because Debian doesn't let `pip` install into the system Python.

### 4. Voicebank

The voicebank is not included in this repo. Download `Chiaki.zip` ([CHiAKi v1.8.1](https://huggingface.co/chiakic/chiaki-diffsinger)) and extract it to `work\voicebank\Chiaki\`. Then copy it to the Pi (about 515 MB, so copy it once and check free space with `df -h ~` first):

```powershell
scp -r work\voicebank eva@Eva.local:~/doll-voice/
```

Test renders made with it are credited "Vocal: CHiAKi (DiffSinger)". The voicebank keeps its own licence; its vocoder is Apache 2.0.

`work\.venv` is a PyCharm environment for the PC only. Don't copy it to the Pi.

## Scripts

### `work/load_models/`

Runs on the Pi. Measures how much RAM each of CHiAKi's ONNX models takes just to load, before any rendering, and how long loading takes.

One child script, `load_child.py`, loads whichever models it is given as command-line arguments (paths relative to `voicebank/Chiaki/`). It runs 10 times, each time in its own fresh process, so no model inherits memory left behind by another:

- once with no model, only Python + onnxruntime (the baseline every other peak includes);
- once for each of the 8 models;
- once with all 8 models loaded together.

The parent, `load_models.py`, runs the child inside `/usr/bin/time -v` and takes its "Maximum resident set size" as the peak RAM. The child prints its own load time. The results go to `load_models_YYYY-MM-DD_HH-MM-SS.csv` in the same folder, one row per run, with columns `date, model, peak_ram_mb, load_s, completed, notes`. `peak_ram_mb` is KiB ÷ 1024 (MiB, like `free -m`). A run killed by the out-of-memory killer (signal 9) gets `completed = no` and a note, and the rest still run.

ONNX Runtime runs in parallel execution mode with one inter-op thread per core and 1 intra-op thread.

```powershell
scp -r work\load_models eva@Eva.local:~/doll-voice/
```

```bash
cd ~/doll-voice/load_models
source ../.venv/bin/activate
python load_models.py
```

The child can also be run on its own, for example `python load_child.py files/dur.onnx`. It then prints only the load time, not the RAM.

### `logs/pi-setup.sh`

Runs on the Pi, with `sudo`. The single source of truth for the Pi's OS configuration: every OS change is a section tagged with the Change that measured it. It backs up `/boot/firmware/config.txt` to `config.txt.orig` the first time, and is safe to run more than once.

Currently active:

- **Change 1:** swap off (including zram).
- **Change 2:** smaller GPU/display memory reservation (`gpu_mem=16`, KMS display driver off, camera and display auto-detect off). No HDMI output afterwards.
- **Change 3:** `udisks2` removed.

Later sections are commented out until they're measured. Changes take effect after a reboot.

If a `config.txt` change stops the Pi from booting, put the SD card in the PC, open the `bootfs` partition and restore `config.txt.orig`.

## Logging

Every experiment is a **Change**: one thing is changed, measured before and after, and then kept or reverted. Failed experiments are logged too.

Each Change has two numbers:

- a **shared number** (Change 0, 1, 2…) that runs across the whole project and gives the order;
- an **area number**: `OS-N` for the Pi's operating system, `CH-N` for the CHiAKi models, `R-N` for the renderer.

For example, Change 2 is also OS-2. The "before" is measured again right before each Change, not copied from the previous entry.

The records are in `logs\`:

- `log.md`: one written entry per Change, with the hypothesis, the measurements, the decision and any surprises. How each measurement is taken is explained at the top of [log.md](logs/log.md).
- `renderer-log.md`: small progress reports on the renderer, including the OpenUtau comparisons. Its big milestones go in `log.md` as `R-N` Changes.
- `results.xlsx`: the numbers only, one sheet per area.
- `audio\`: a render of the same test phrase after every model change.
- `pi-setup.sh`: the OS changes themselves (see [Scripts](#scripts)).

Each Change also gets its own git commit. Entries tagged `[Claude-led]` are Changes that Claude coordinated from start to finish.

## License

The code and docs in this repo are MIT ([LICENSE](LICENSE)). That doesn't cover any voicebank: voicebanks keep their own authors' licences.
