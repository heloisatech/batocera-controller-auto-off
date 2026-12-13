<div align="center">

# 🎮 Controller Auto Power Off

### Automatic Bluetooth controller disconnection for Batocera

![Version](https://img.shields.io/badge/Version-2.1-8B5CF6?style=for-the-badge)
![Python](https://img.shields.io/badge/Python-3-3776AB?style=for-the-badge&logo=python&logoColor=white)
![Bluetooth](https://img.shields.io/badge/Bluetooth-Supported-0082FC?style=for-the-badge&logo=bluetooth&logoColor=white)
![Timeout](https://img.shields.io/badge/Recommended_timeout-3_min-16A34A?style=for-the-badge)

**Developed by Heloisa Lima**

A lightweight background service that disconnects inactive Bluetooth gamepads, helping compatible controllers save battery power.

[Installation](#-installation) · [Configuration](#-configuration) · [Testing](#-quick-test) · [Troubleshooting](#-troubleshooting)

</div>

---

## ✨ Features

- 🎮 Automatically detects Bluetooth gamepads.
- ⏱️ Monitors inactivity individually for each controller.
- 🕹️ Detects buttons, directional pads, triggers and analog sticks.
- 🛡️ Filters small analog stick movements and avoids disconnecting while recognized inputs are held.
- 🔄 Detects controllers again when they reconnect.
- ⚙️ Starts automatically using Batocera's native service system.
- 📋 Provides a readable diagnostic log.
- 🪶 Uses Python's standard library only; no extra Python packages.
- 🔧 Leaves `custom.sh` and existing RetroFlag commands untouched.

## 🔍 How it works

The script monitors the main Linux joystick interface, `/dev/input/js*`, instead of reading every input interface. This avoids continuous motion-sensor or touchpad events from separate interfaces interfering with the inactivity timer.

| Step | Action |
|:---:|---|
| 🟦 Detect | Identify Bluetooth joysticks and their MAC addresses. |
| 🟩 Monitor | Reset the inactivity timer when meaningful input is detected. |
| 🟨 Wait | Ignore small analog drift and count the idle time. |
| 🟥 Disconnect | Disconnect only the inactive controller when the timeout is reached. |

Batocera uses the existing Bluetooth command to disconnect the selected gamepad:

```bash
bluetoothctl disconnect <CONTROLLER_MAC>
```

A compatible controller may then enter sleep mode or turn itself off, depending on its firmware.

## 📦 Requirements

| Component | Requirement |
|---|---|
| Operating system | Designed for Batocera v41 and later |
| Platform | Raspberry Pi and other compatible Batocera platforms |
| Controller | Bluetooth gamepad exposed as a Linux joystick |
| System tools | `python3`, `bluetoothctl`, `batocera-services` |

The project was designed around the DualShock 4 on Batocera. Compatibility with other gamepads and hardware configurations may vary.

## 🚀 Installation

### 1. Download the project

Download the project files from the repository using **Code → Download ZIP**, or download a release if one is available.

Extract the ZIP on your computer.

### 2. Create the project directory

Connect to Batocera through SSH and run:

```bash
mkdir -p /userdata/system/controller-auto-off
```

Copy both project files into that directory using your preferred file-transfer method.

Your folder should look like this:

```text
/userdata/system/
├── custom.sh
└── controller-auto-off/
    ├── install.sh
    └── controller-auto-off.py
```

The existing `custom.sh` file, if present, stays in the system directory.

### 3. Set the recommended timeout

To use **3 minutes (180 seconds)**, run:

```bash
sed -i 's/^IDLE_TIMEOUT = .*/IDLE_TIMEOUT = 180/' /userdata/system/controller-auto-off/controller-auto-off.py
```

> [!NOTE]
> The original v2.1 ZIP uses 300 seconds. This command changes it to the recommended 180 seconds.

### 4. Run the installer

```bash
cd /userdata/system/controller-auto-off
chmod +x install.sh
./install.sh
reboot
```

The installer registers the `ControllerAutoOff` service, which starts automatically when Batocera boots.

> [!IMPORTANT]
> If upgrading from an older version that starts the script through `custom.sh`, remove only the old **Controller Auto Power Off** startup block. Keep all RetroFlag commands and other unrelated settings. The v2.1 installer warns about the old command but does not edit this file.

## ⚙️ Configuration

Open `controller-auto-off.py` and locate the following setting:

```python
IDLE_TIMEOUT = 180  # Inactivity timeout in seconds
```

Choose the timeout that suits your setup:

| Inactivity | Value |
|---|---:|
| 30 seconds — testing | `30` |
| 1 minute | `60` |
| **3 minutes — recommended** | **`180`** |
| 5 minutes | `300` |
| 10 minutes | `600` |
| 15 minutes | `900` |

After changing the timeout, restart the service:

```bash
batocera-services stop ControllerAutoOff
sleep 2
batocera-services start ControllerAutoOff
```

Your saved configuration remains in place after rebooting Batocera.

## 🧪 Quick test

You can temporarily test a 30-second timeout without changing your saved configuration.

First, stop the background service:

```bash
batocera-services stop ControllerAutoOff
sleep 2
```

Start the script manually:

```bash
python3 -u /userdata/system/controller-auto-off/controller-auto-off.py --timeout 30
```

Leave the connected controller untouched for 30 seconds. Watch the terminal for the idle timer and Bluetooth disconnection result.

Press **Ctrl+C** to stop the test, then restore automatic monitoring:

```bash
batocera-services start ControllerAutoOff
```

## 📊 Monitoring

View the service log in real time:

```bash
tail -f /userdata/system/controller-auto-off/service.log
```

Example log (controller address shown for illustration):

```text
[INFO] Controller Auto Power Off v2.1 | Developer: Heloisa Lima
[INFO] Idle timeout: 180 seconds | Waiting for Bluetooth joysticks
[INFO] Detected: Wireless Controller | AA:BB:CC:DD:EE:FF | /dev/input/js0
[INFO] AA:BB:CC:DD:EE:FF | Idle: 180/180 s
[INFO] Disconnecting AA:BB:CC:DD:EE:FF
[OK] Disconnection successful
```

| Log label | Meaning |
|:---|:---|
| 🟦 `[INFO]` | Normal monitoring or controller activity. |
| 🟩 `[OK]` | Successful Bluetooth disconnection. |
| 🟨 `[WARN]` | A device or Bluetooth operation needs attention. |

Press **Ctrl+C** to close the log viewer without stopping the service.

## 🛠️ Troubleshooting

<details>
<summary><strong>The controller is not detected</strong></summary>

Make sure the gamepad is paired and connected over Bluetooth. Check whether a Linux joystick device exists:

```bash
ls -l /dev/input/js*
bluetoothctl devices Connected
```

If no joystick node exists, the controller is not supported by this monitoring method.

</details>

<details>
<summary><strong>The service does not start automatically</strong></summary>

Make sure that the service has been enabled and start it manually:

```bash
batocera-services enable ControllerAutoOff
batocera-services start ControllerAutoOff
```

Then inspect the log:

```bash
cat /userdata/system/controller-auto-off/service.log
```

Check for old controller startup commands in `custom.sh`; do not remove unrelated RetroFlag commands.

</details>

<details>
<summary><strong>The inactivity timer does not advance</strong></summary>

Check whether a button, stick or trigger remains active. The log may show `Input held`. Some gamepads generate analog drift; their deadzone may need adjustment.

```python
DEADZONE = 4500
```

Increasing this value reduces sensitivity to small movements. Test carefully so intentional input is still detected.

</details>

<details>
<summary><strong>The controller disconnects but does not turn off</strong></summary>

The script requests Bluetooth disconnection, not a universal physical power-off command. Whether the gamepad enters sleep mode or shuts down depends on its firmware.

</details>

## 🗑️ Uninstallation

Stop and disable the service, then remove the service registration:

```bash
batocera-services stop ControllerAutoOff
batocera-services disable ControllerAutoOff
rm -f /userdata/system/services/ControllerAutoOff
```

You can then delete the project directory if you no longer need the scripts or logs. If you previously used v1, also ensure its old controller startup block is no longer in `custom.sh`.

## ⚠️ Limitations

- Bluetooth gamepads only; USB wired and wireless 2.4 GHz receivers are not supported.
- Physical power-off is controller-dependent.
- Separate motion-sensor and touchpad interfaces are intentionally not monitored.
- Hardware and Batocera version compatibility must be verified on each target setup.

## 👩‍💻 Developer

**Heloisa Lima**

Controller Auto Power Off — **v2.1 | Clean Code Edition**

Designed for a simpler and more efficient retro gaming experience.

---

<div align="center">

Made for the Batocera community. 🎮

</div>

