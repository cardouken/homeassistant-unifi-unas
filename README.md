# UniFi UNAS for Home Assistant

[![hacs_badge](https://img.shields.io/badge/HACS-Default-41BDF5.svg)](https://github.com/hacs/integration)
[![GitHub Release](https://img.shields.io/github/release/cardouken/homeassistant-unifi-unas.svg)](https://github.com/cardouken/homeassistant-unifi-unas/releases)
[![License](https://img.shields.io/github/license/cardouken/homeassistant-unifi-unas.svg)](https://github.com/cardouken/homeassistant-unifi-unas/blob/main/LICENSE.md)
[![GitHub Stars](https://img.shields.io/github/stars/cardouken/homeassistant-unifi-unas.svg)](https://github.com/cardouken/homeassistant-unifi-unas/stargazers)

Monitoring and fan control for UniFi UNAS with native Home Assistant integration.

## Table of Contents

- [Features](#features)
- [Known Limitations](#known-limitations)
- [Supported Devices](#supported-devices)
- [What's Included](#whats-included)
- [Installation](#installation)
- [Setup](#setup)
  - [Secure MQTT (TLS)](#secure-mqtt-tls-optional)
- [Fan Control Modes](#fan-control-modes)
- [Troubleshooting](#troubleshooting)
- [Advanced](#advanced)
- [Credits](#credits)

## Features

- **One-Click Setup** - Automatic script deployment via SSH
- **Full Monitoring** - 40+ sensors for drives, system metrics, storage pools, and network shares
- **Fan Control** - Three modes with custom temperature curves
- **Auto-Recovery** - Scripts redeploy automatically on integration updates or if missing after firmware updates
- **Native Integration** - Proper HA devices and entities with MQTT discovery

## Known Limitations

- **UNVR Gen 2, UNVR Gen 2 Pro and Enterprise NAS** - Not recognized yet. Setup asks you to confirm before installing
  anything on them.

## Supported Devices

- **UNAS Pro**
- **UNAS Pro 8**
- **UNAS Pro 4**
- **UNAS 4**
- **UNAS 2**
- **UNVR** – Unofficial support (see note below)
- **UNVR Instant** – Unofficial support (see note below)
- **UNVR Pro** – Unofficial support (see note below)

> **UNVR Note:** UNVR devices are not UNAS devices. The UNVR and UNVR Pro have been confirmed to work in
> [#11](https://github.com/cardouken/homeassistant-unifi-unas/issues/11); UNVR Instant support was added in [#35](https://github.com/cardouken/homeassistant-unifi-unas/pull/35).
> Support is unofficial and may have limitations, and not all current or future features may work in future releases.
> The integration will show UniFi Protect version instead of UniFi Drive version and will prefix entities with `unvr_`
> instead of `unas_`.
>
> During setup, use your UNVR device's IP and credentials.

## What's Included

### Sensors

- **System** - CPU temperature & usage, memory usage, disk I/O and network throughput, fan speed (PWM & percentage),
  uptime, OS version, fan control fault (none, drive overheat, CPU safety floor, CPU overheat, no
  temperature data)
- **Drives (HDD)** - Temperature, SMART health status, model, serial, firmware, RPM, power-on hours, bad sectors
- **Drives (NVMe)** - Temperature, SMART health, percentage used (wear), available spare, media errors, unsafe shutdowns
- **Storage** - Pool usage, size, available space, status, RAID level
- **Shares** - Per-share usage, quota (or unlimited), storage pool, member count (with member details as
  attributes), snapshot status, encryption status
- **Network** - SMB connection count (with client details as attributes), NFS mount count (with share details as
  attributes)
- **Backup Tasks** - Status, last run, next scheduled run, duration, source, destination, schedule

Drive model, serial and firmware and share encryption are disabled by default on new installs; enable them from the
entity settings if you want them.

### Binary Sensors

- **Scripts Installed** - Whether the scripts on the UNAS are installed and up to date
- **Monitor Service** - Whether the monitoring service is running
- **Fan Control Service** - Whether the fan control service is running

### Controls

- **Fan Mode** (Select) - UNAS Managed, Custom Curve, Target Temperature, or Set Speed
- **Target Temperature** (Number) - Desired drive temperature for Target Temperature mode (20-50°C)
- **CPU Target Temperature** (Number) - Desired CPU temperature for Target Temperature mode (60-90°C, default 80°C)
- **Temperature Metric** (Select) - Max (hottest drive) or Avg (average) for Target Temperature mode
- **Response Speed** (Select) - Relaxed, Balanced, or Aggressive for Target Temperature mode
- **Fan Speed** (Number) - Manual speed for Set Speed mode (0-100%); in the other modes it shows the current speed
- **Min/Max Temperature** (Numbers) - Temperature range for Custom Curve mode (20-60°C)
- **CPU Min/Max Temperature** (Numbers) - CPU temperature range for Custom Curve mode (50-90°C, default 70-90°C)
- **Min/Max Fan Speed** (Numbers) - Fan speed range/limits (0-100%)

> **Note:** Controls are context-sensitive—only settings relevant to your selected fan mode are adjustable.

### Switches

- **Backup Schedule** - Enable/disable scheduled backup tasks (one switch per configured backup task)

### Buttons

- **Reinstall Scripts** - Manually redeploy scripts to UNAS
- **Reboot** - Reboot the UNAS device
- **Shutdown** - Shutdown the UNAS device
- **Trigger Backup** - Manually trigger a backup task (one button per configured backup task)

![dashboard](dashboard.png)

<details>
<summary><strong>Dashboard Card YAML</strong></summary>

The YAML for this dashboard card is included in [`card.yaml`](card.yaml). Credit
to [/u/Imaginary_Explorer99 on Reddit](https://www.reddit.com/r/synology/comments/1gwpq15/home_assistant_synology_integration_dashboard/lyazspd/)
for the original concept.

**Prerequisites:**

The card uses the following custom cards from HACS:

- [Mushroom Cards](https://github.com/piitaya/lovelace-mushroom)
- [card-mod](https://github.com/thomasloven/lovelace-card-mod)

**Adding the card to your dashboard:**

1. Create a new **Section** on your dashboard
2. Click **Edit Section**
3. Click the **ellipsis (⋮)** menu
4. Select **Edit in YAML**
5. Paste the contents of `card.yaml`
6. Save

**Average Drive Temperature Sensor:**

The card includes an average drive temperature sensor that isn't part of the integration. To use it, add this template
sensor to your `configuration.yaml`:

```yaml
template:
  - sensor:
      - name: "UNAS Average Drive Temperature"
        unit_of_measurement: "°C"
        device_class: temperature
        state: >
          {% set temps = states.sensor
            | selectattr('entity_id', 'search', 'sensor\.unas_hdd_\d+_temperature')
            | map(attribute='state') | map('float', 'none') | reject('none') | list %}
          {{ temps | average | round(1) if temps else 'unavailable' }}
```

After adding, restart Home Assistant or reload template entities.

**Note:** The card is configured for a 6-drive UNAS Pro. Adjust the drive headings and entity IDs to match your setup.

</details>

## Installation

### Prerequisites

Home Assistant **2026.8** or newer.

1. **MQTT Integration** (Required) - Must be installed **before** adding UniFi UNAS
    - Settings → Devices & Services → Add Integration → MQTT
    - If using Mosquitto add-on: Select automatic discovery
    - If using external broker: Enter broker details manually

2. **Mosquitto MQTT Broker** (Recommended)
    - Settings → Add-ons → Add-on Store → Mosquitto broker
    - Install, start, and enable "Start on boot"
    - Configure login credentials under Mosquitto broker add-on → Configuration → Options → Logins
    - **Note**: You can use any MQTT broker, but Mosquitto add-on is easiest. Authentication (username/password) is
      required.

3. **SSH Access to UNAS**
    - Enable SSH access in UniFi Drive via Settings → Control Plane → Console → check "SSH"
    - Either use your UNAS SSH password when setting up the integration
      OR [set up SSH key authentication](#ssh-key-authentication-optional)

### Install Integration

**Via HACS (Recommended):**

[![Open your Home Assistant instance and open a repository inside the Home Assistant Community Store.](https://my.home-assistant.io/badges/hacs_repository.svg)](https://my.home-assistant.io/redirect/hacs_repository/?owner=cardouken&repository=homeassistant-unifi-unas&category=integration)

Or manually: HACS → Integrations → Search "UniFi UNAS" → Download → Restart HA

**Manual:**

1. Download latest release
2. Extract to `custom_components/unifi_unas/`
3. Restart HA

## Setup

### Add Integration

[![Open your Home Assistant instance and start setting up a new integration.](https://my.home-assistant.io/badges/config_flow_start.svg)](https://my.home-assistant.io/redirect/config_flow_start/?domain=unifi_unas)

Or manually: Settings → Devices & Services → Add Integration → Search "UniFi UNAS"

Home Assistant also discovers a UNAS on the network and shows it under **Discovered**. If a configured UNAS moves to a
new address, the integration follows it once it answers there over SSH.

Enter details:

- **Host**: UNAS IP (e.g., `192.168.1.25`)
- **Username**: `root`
- **Password**: Your UNAS SSH password (optional, leave blank if using SSH keys)
- **MQTT Host**: IP address of your MQTT broker (e.g., `192.168.1.111`, will be your HA IP if using Mosquitto add-on)
- **MQTT User**: Your Mosquitto username (required)
- **MQTT Password**: Your Mosquitto password (required)
- **Use TLS**: Enable if your MQTT broker uses TLS (see [Secure MQTT (TLS)](#secure-mqtt-tls-optional))
- **Polling Interval**: How often to poll for metrics (5-60 seconds), can be changed later under **Configure**

The model is detected from the UNAS.

The integration will automatically:

- Deploy scripts to UNAS via SSH
- Configure systemd services
- Set up MQTT auto-discovery
- Create all devices and entities

### SSH Key Authentication (Optional)

Instead of using a password, you can configure SSH key authentication for more secure, passwordless connections.

**Setup:**

1. Generate an SSH key pair (if you don't have one):
   ```bash
   ssh-keygen -t ed25519
   ```

2. Copy the public key to your UNAS:
   ```bash
   ssh-copy-id root@YOUR_UNAS_IP
   ```

3. Place the private key where Home Assistant can find it:
    - **HAOS/Supervised**: `/config/.ssh/id_ed25519` or `/config/.ssh/id_rsa`
    - **Core/Docker**: `~/.ssh/id_ed25519` or `~/.ssh/id_rsa`

4. Leave the password field empty during integration setup.

The integration will automatically detect and use the SSH key.

### SSH Host Key Verification (Optional)

By default the SSH connection to the NAS does not verify the host key. To have the integration verify it, enable **Verify SSH host key** during setup (or reconfigure). On the first successful connection the NAS host key is recorded (trust-on-first-use) and stored with the config entry; every connection afterwards is checked against it, so a man-in-the-middle presenting a different key is rejected.

If the NAS host key legitimately changes (for example after a firmware reinstall), the integration raises a repair notification offering to **re-pin** the new key in one step — no need to remove and re-add the integration. If verification is on and the stored key ever can't be read, the integration fails closed (it won't connect without verifying) and surfaces the same repair. This option is off by default, preserving current behavior.

### Secure MQTT (TLS) (Optional)

If your MQTT broker is configured for TLS (e.g., port 8883), enable the **Use TLS** toggle during setup. After submitting the main form, you'll be prompted for:

- **MQTT Broker Port** - defaults to 8883
- **Allow untrusted certificate** - enable if your broker uses a self-signed certificate

This applies to both the config flow connection test and the on-device scripts deployed to your UNAS. The standard plaintext setup (port 1883) requires no changes, just leave **Use TLS** off.

## Fan Control Modes

### 1. UNAS Managed

Lets UNAS control the fans automatically (default behavior). Use this if you only want monitoring without fan control.

### 2. Custom Curve

Linear temperature-based fan curve. The fan speed scales linearly between min and max based on temperature:

```
Fan Speed
    ▲
max ┤........╱
    │     ╱
    │   ╱
min ┤─╱
    └─────────────► Temperature
      min    max
```

**Configure via:** Settings → Devices & Services → UniFi UNAS → Device → Adjust the four curve parameters

The CPU has its own band (CPU Min/Max Temperature) mapped onto the same Min/Max Fan Speed. The fans follow whichever of
the drive curve and the CPU curve asks for more.

**Example presets:**

| Preset     | Min Temp | Max Temp | Min Fan | Max Fan |
|------------|----------|----------|---------|---------|
| Quiet      | 40°C     | 50°C     | 15%     | 30%     |
| Balanced   | 38°C     | 48°C     | 30%     | 70%     |
| Aggressive | 35°C     | 45°C     | 70%     | 100%    |

### 3. Target Temperature

Automatically adjusts fan speed to maintain your drives at a specific temperature. Uses a PI (Proportional-Integral)
control algorithm that adapts to the current environment and adjusts fan speeds accordingly.

Unlike Custom Curve which simply reacts to current temps, Target Temperature actively works toward a goal and ramps up
when needed and backs off when stable.

**Available settings:**

| Setting                | Description                                                   |
|------------------------|---------------------------------------------------------------|
| **Target Temperature** | The drive temperature you want to maintain (20-50°C, default: 42°C) |
| **CPU Target Temperature** | CPU temperature to hold (60-90°C, default: 80°C); a second controller runs on the CPU and the fans follow whichever controller asks for more. Above 90°C the safety floor takes over |
| **Temperature Metric** | **Max** = hottest drive, **Average** = average of all drives  |
| **Response Speed**     | How aggressively the controller reacts (see below)            |
| **Min/Max Fan Speed**  | Limits for the controller (it won't go outside this range)    |

**Response Speed options:**

| Option         | Behavior                    | Best For                                 |
|----------------|-----------------------------|------------------------------------------|
| **Relaxed**    | Slow, gentle changes        | Noise-sensitive setups, stable workloads |
| **Balanced**   | Moderate response (default) | Most users                               |
| **Aggressive** | Fast, reactive changes      | Variable workloads, maximum cooling      |

**How it works:**

- Above target → Fans ramp up (faster when further from target)
- At target → Fans hold steady
- Below target → Fans gradually reduce

The controller includes safeguards (rate limiting, anti-windup, warm start for smooth transitions, integral and output
clamping) against oscillation and overshooting. It typically reaches steady-state within 15-30 minutes of a target
change, depending on your environment and targets.

**When to use Target Temperature:**

- You want "set and forget" temperature control
- Your workload/environment varies (the controller adapts automatically)
- You care more about a specific temperature than fan speeds (reasonable temp targets will still find the lowest fan
  speed)

### 4. Set Speed

Lock fans to a fixed speed (0-100%). Use the Fan Speed slider to set the desired speed.

### CPU safety floor

In every mode except UNAS Managed the fans never run below 60% at 90°C CPU and 100% at 95°C (each step releases 5°C
lower), because the UNAS kernel does not throttle the CPU and powers the NAS off at 105°C. The **Fan Control Fault**
sensor reports `cpu_floor` while the 60% step is active and `cpu_overheat` at 100%.

## Troubleshooting

### Scripts Not Installing

Check logs: Settings → System → Logs → search "unifi_unas". For an issue report, download the diagnostics from the
integration's menu (credentials, serial numbers and addresses are redacted).

Common issues:

- **Cannot connect** → Verify UNAS IP and root password
- **Timeout** → Check SSH access (port 22)
- **Permission denied** → Must use `root` account

### Sensors Not Appearing

1. Verify MQTT integration is installed (Settings → Devices & Services → MQTT)
2. Verify Mosquitto broker is running
3. Check MQTT credentials are correct in integration config
4. Check service status on UNAS:
   ```bash
   ssh root@YOUR_UNAS_IP
   systemctl status unas_monitor fan_control
   ```

### Drives Not Appearing

New drives appear after the next monitor cycle. Drives the UNAS no longer reports are removed after 10 minutes.

### Wrong Bay Numbers

On UNAS models the bay numbers come from UniFi Drive and should match its storage page. If they don't, or on a UNVR,
please open an issue with your model and the output of `python3 /root/unifi_unas/unas_monitor.py --once --json`.

### MQTT Integration Removed

The integration needs the MQTT integration and retries its setup until MQTT is available again.

### After Firmware Update

Scripts redeploy automatically if missing. If needed, manually reinstall via the "Reinstall Scripts" button on the
device page.

### Removing Integration

Removing the integration fully restores your UNAS to stock. The cleanup process:

1. **Stops and disables services** - `unas_monitor` and `fan_control` systemd services
2. **Removes all scripts** - `/root/unifi_unas`
3. **Removes service files** - From `/etc/systemd/system/`
4. **Removes leftovers from 0.9.x and older** - Scripts in `/root`, state files in `/tmp`, the fan control log, and
   the `paho-mqtt` and `mosquitto-clients` packages those versions installed
5. **Restores fan control** - Returns PWM control to UNAS-managed mode

No manual cleanup is required.

## Advanced

<details>
<summary><strong>MQTT Topics</strong></summary>

Topics use the prefix `unas/{entry_id}/` where `entry_id` is the first 8 characters of your config entry ID.

```
unas/{id}/
├── availability          # "online" or "offline"
├── fan/
│   ├── availability      # fan control "online" or "offline"
│   └── state             # JSON: mode, PWM, drive temps, CPU temp, source, fault
├── system/               # CPU, memory, disk I/O, fan, uptime
├── hdd/{bay}/            # Per-drive SMART data
├── nvme/{slot}/          # NVMe drive data
├── pool/{num}/           # Storage pool stats
├── share/{name}/         # Per-share usage, quota, members
├── smb/                  # SMB connections
├── nfs/                  # NFS mounts
└── control/
    ├── monitor_interval  # Polling interval
    └── fan/              # Fan mode, Set Speed PWM (speed) and curve parameters
```

</details>

<details>
<summary><strong>Debug Logging</strong></summary>

Add to `configuration.yaml`:

```yaml
logger:
  default: info
  logs:
    custom_components.unifi_unas: debug
```

</details>

<details>
<summary><strong>Script Locations</strong></summary>

Scripts are deployed to `/root/unifi_unas/` on the UNAS:

- `unas_monitor.py` - Monitoring script
- `fan_control.py` - Fan control script
- `unas_common.py` - Shared config and MQTT setup
- `vendor/` - Bundled [paho-mqtt](https://github.com/eclipse-paho/paho.mqtt.python) 2.1.0 (EPL-2.0 or BSD-3-Clause)
- `config.json` - MQTT connection details, readable by root only
- `fan_settings.json` - Last fan settings, so fan control keeps working while the MQTT broker is unreachable

Systemd service files:

- `/etc/systemd/system/unas_monitor.service`
- `/etc/systemd/system/fan_control.service`

Manual service control:

```bash
systemctl status unas_monitor fan_control
systemctl restart unas_monitor
systemctl restart fan_control
```

</details>

## Credits

- **Fan control concept**: [hoxxep/UNAS-Pro-fan-control](https://github.com/hoxxep/UNAS-Pro-fan-control)

## License

MIT - See [LICENSE.md](LICENSE.md)

## Support

- [GitHub Issues](https://github.com/cardouken/homeassistant-unifi-unas/issues)
