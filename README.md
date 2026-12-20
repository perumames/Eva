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
│   ├── results.xlsx   ← the numbers, one sheet per area (OS, Chiaki, Renderer)
│   ├── pi-setup.sh    ← every OS change on the Pi
│   └── audio\         ← test renders, changeNN_label.wav
└── work\              ← copied to ~/doll-voice on the Pi
    ├── load_models.py ← RAM cost of loading each model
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
~/doll-voice/.venv/bin/pip install onnxruntime numpy psutil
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

### `work/load_models.py`

Runs on the Pi. Measures how much RAM the voicebank's ONNX models take just to load, before any rendering.

It finds every `.onnx` file under `voicebank/` (subfolders included) and reports:

- **Each model alone:** RAM added by loading it, file size, load time, and its input and output names and shapes.
- **All models together:** total RAM with every model loaded at once.

ONNX Runtime is limited to 1 thread. Sizes are printed in MiB, labelled "MB".

```powershell
scp work\load_models.py eva@Eva.local:~/doll-voice/
```

```bash
cd ~/doll-voice
source .venv/bin/activate
/usr/bin/time -v python load_models.py
```

To check a different folder: `python load_models.py <folder>`. The peak RAM for the whole run is the "Maximum resident set size" line from `/usr/bin/time -v`. "Killed" or exit code 137 means the out-of-memory killer stopped it.

### `logs/pi-setup.sh`

Runs on the Pi, with `sudo`. The single source of truth for the Pi's OS configuration: every OS change is a section tagged with the Change that measured it. It backs up `/boot/firmware/config.txt` to `config.txt.orig` the first time, and is safe to run more than once.

Currently active:

- **Change 1:** swap off (including zram).
- **Change 2:** smaller GPU/display memory reservation (`gpu_mem=16`, KMS display driver off, camera and display auto-detect off). No HDMI output afterwards.
- **Change 3:** `udisks2` removed.

Later sections are commented out until they're measured. Changes take effect after a reboot.

If a `config.txt` change stops the Pi from booting, put the SD card in the PC, open the `bootfs` partition and restore `config.txt.orig`.


## License

The code and docs in this repo are MIT ([LICENSE](LICENSE)). That doesn't cover any voicebank: voicebanks keep their own authors' licences.
