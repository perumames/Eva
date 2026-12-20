#!/usr/bin/env bash
# pi-setup.sh: the single source of truth for how Eva's OS is configured.
#
# Rule: every OS change lives here. If it's not in this script, it doesn't count.
# Each section is tagged with the Change number (and OS number) that measured it.
# Sections stay commented out until they've been tested and kept.
#
# Usage (on the Pi):  sudo bash pi-setup.sh
# Safe to run more than once.

set -euo pipefail

if [[ $EUID -ne 0 ]]; then
  echo "Run with sudo: sudo bash pi-setup.sh"; exit 1
fi

CONFIG=/boot/firmware/config.txt

# --- Always: keep a backup of the original config.txt (only made once) ---
if [[ ! -f "${CONFIG}.orig" ]]; then
  cp "$CONFIG" "${CONFIG}.orig"
  echo "Backed up $CONFIG -> ${CONFIG}.orig"
fi

# Helper: set or replace a key=value line in config.txt
set_config() {
  local key="$1" value="$2"
  if grep -qE "^#?\s*${key}=" "$CONFIG"; then
    sed -i -E "s|^#?\s*${key}=.*|${key}=${value}|" "$CONFIG"
  else
    echo "${key}=${value}" >> "$CONFIG"
  fi
}

# Helper: comment out a line that starts with a given text
comment_out() {
  local pattern="$1"
  sed -i -E "s|^(${pattern})|#\1|" "$CONFIG"
}

# ===================================================================
# Change 0 (OS-0): baseline. No changes.
# ===================================================================

# ===================================================================
# Change 1 (OS-1): swap off, ACTIVE (user decision 2026-12-19: no swap, ever, for all
# changes and the final doll). Not an experiment, a ground rule.
# Default on trixie: rpi-swap, Mechanism zram+file (zram0 + /var/swap
# on the SD card as writeback). With no swap, over-budget = OOM kill
# (exit 137), never silent slowdown.
# Uses a drop-in (as swap.conf itself recommends), so swap.conf stays
# untouched. Undo = delete the drop-in and reboot.
# Verified 2026-12-19 in swap.conf(5): "none" is valid (Example 2 is
# exactly this). It also deletes /var/swap. Takes effect after reboot.
# ===================================================================
mkdir -p /etc/rpi/swap.conf.d
printf '[Main]\nMechanism=none\n' > /etc/rpi/swap.conf.d/90-eva-noswap.conf
swapoff -a
# After reboot, check:  swapon --show   (should print nothing)
#                       ls -l /var/swap (should say "No such file")

# ===================================================================
# Change 2 (OS-2): trim GPU/display reservation, KEPT (2026-12-19)
# 281 -> 333 MB available (+52; before re-measured). Linux total 415 -> 462 MB.
# gpu_mem 64M -> 16M did almost all of it; KMS off shrank CMA 256 -> 64 MB
# but that barely changed "available". No HDMI video/audio afterwards.
# ===================================================================
comment_out "dtoverlay=vc4-kms-v3d"
set_config gpu_mem 16
set_config camera_auto_detect 0
set_config display_auto_detect 0

# ===================================================================
# Change 3 (OS-3): remove udisks2, KEPT (2026-12-19)
# 333 -> 331 MB available (noise). udisksd is D-Bus-activated and was
# already not running at boot, so no idle gain. Kept to remove the risk
# of it waking mid-render (~13 MB RSS at Change 0). Not needed headless.
# Guard: a plain `apt-get purge -y` would silently also remove anything
# that depends on udisks2. So simulate first, and abort if the purge
# would take anything other than udisks2 with it.
# No autoremove of its leftover libraries: that frees disk, not RAM,
# and would make this more than one change.
# Undo: sudo apt-get install udisks2, reboot.
# ===================================================================
if dpkg -s udisks2 &>/dev/null; then
  removals=$(apt-get -s purge udisks2 | awk '/^Purg /{print $2}' | tr '\n' ' ')
  if [[ "${removals% }" != "udisks2" ]]; then
    echo "ABORT Change 3: purging udisks2 would also remove: ${removals}"
    exit 1
  fi
  DEBIAN_FRONTEND=noninteractive apt-get purge -y udisks2
else
  echo "Change 3: udisks2 already removed"
fi

# ===================================================================
# Planned (Change number given when it runs): remove polkit (test that sudo/networking still work after!)
# ===================================================================
# apt-get purge -y polkitd

# ===================================================================
# Planned (Change number given when it runs): journald in RAM only, small cap
# ===================================================================
# mkdir -p /etc/systemd/journald.conf.d
# printf '[Journal]\nStorage=volatile\nRuntimeMaxUse=8M\n' > /etc/systemd/journald.conf.d/eva.conf

echo "Done. Reboot, wait 1 minute, then: free -m"
