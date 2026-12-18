<p align="center">
  <img src="assets/vettv-pocket-logo.svg" alt="VetTV Pocket" width="96" height="96">
</p>

<h1 align="center">VetTV Pocket</h1>

<p align="center">
  <strong>VetTV Studios Edition</strong> — based on <a href="https://github.com/tiann/iDroid">iDroid</a>.<br>
  Run unmodified iOS natively on Android, inside an ordinary app.<br>
  No flashing. No root. No bootloader unlock. No CPU emulation.
</p>

<p align="center">
  <a href="https://www.vettvstudios.com">VetTV Studios</a> ·
  <a href="https://github.com/Vet-TV/vettv-pocket/releases/latest">Releases</a> ·
  <a href="KNOWN-ISSUES.md">Known Issues</a> ·
  <a href="https://github.com/Vet-TV/vettv-pocket/issues">Issues</a>
</p>

---

**VetTV Pocket** is VetTV Studios' rebranded fork of [tiann/iDroid](https://github.com/tiann/iDroid)
(Android package `com.vettvstudios.pocket`). It runs an unmodified iOS system on Android — up to
the Home Screen and apps — natively on your phone's arm64 CPU, inside an ordinary app, without
root, flashing, or an unlocked bootloader (including carrier-locked devices such as the T-Mobile
Google Pixel 10). There is no CPU emulation and no hypervisor: a small program, `ikernel`, stands
in for Apple's XNU kernel.

> **Work in progress.** Expect rough edges and missing features. VetTV Pocket contains no Apple
> software: the app downloads the firmware directly from Apple's servers onto your device.

## What it can do

- **Ordinary app, no flashing or root.** Your Android system and data stay untouched.
  Switching away keeps iOS running in the background; force-stopping or uninstalling the app
  shuts it down cleanly.
- **Native speed.** iOS code runs directly on your phone's CPU with no instruction
  translation. After initial setup, iOS boots to the Home Screen in under a minute.
- **Hardware-accelerated graphics (up to 120 FPS).** Metal runs on your phone's GPU via
  Vulkan at up to your screen's refresh rate (including PowerVR D-Series on Google Pixel 10 /
  Tensor G5). Devices without a supported GPU are not supported; CPU rendering can be chosen
  there, and is slow.
- **Full-screen touch, gestures, keys, and sound.** Displays edge-to-edge around camera
  cutouts, supports iOS edge swipes (Home, Control Center) and Android volume keys, and
  plays iOS audio through your speaker.
- **Internet access.** iOS apps share your Android device's outbound network connection,
  while internal listening services stay confined to loopback.
- **Install `.ipa` apps.** Share an `.ipa` file to VetTV Pocket or open it with *"Install in
  iOS"* to install unencrypted builds onto the Home Screen. (App Store downloads are
  encrypted and will not run.) The same installer accepts IPA-format `.tipa` files.
  For downloads inside iOS, install **VetTV Pocket Assistant** in Android settings
  within VetTV Pocket, then share a file from Files to VetTV Pocket and confirm in iOS.
  This does not provide TrollStore privileges.
- **Browse an Android folder in Files (experimental).** Choose *Shared Android folder*
  in VetTV Pocket settings and grant read access to one folder. In the iOS assistant, tap
  *Connect or refresh Android folder*, then enable *VetTV Pocket* in *Files → Browse → … → Edit*.
  Update the assistant in VetTV Pocket settings after upgrading the bundled provider.
  Refresh from the assistant after changes. Stopping sharing blocks new reads but
  does not erase copies already downloaded to iOS.

## How it works

Android phones and iPhones share the arm64 architecture, so VetTV Pocket replaces only the kernel:

- **`ikernel` plays XNU.** Every system call iOS makes is intercepted via `seccomp` and
  answered by `ikernel` (BSD calls, Mach IPC, IOKit, and more).
- **Real processes.** Each iOS process runs as a Linux process inside the app's sandbox,
  sharing kernel state through shared memory.
- **Metal on your GPU.** On supported GPUs, Metal is translated to Vulkan through
  [reims-vgpu](https://github.com/steelbrain/reims-vgpu) and `metal2vulkan`, with CPU
  rendering as fallback.
- **Hardware described, not emulated.** The display, touch, volume keys, speaker, and motion
  sensors (accelerometer, gyroscope, magnetometer, with device motion and which way up the
  phone is held, so the screen turns with it) are exposed directly to iOS as its own devices.

For technical details, see [docs/architecture.md](docs/architecture.md) and
[gpu/README.md](gpu/README.md).

## Requirements

The in-app setup guide checks your device automatically. See
[KNOWN-ISSUES.md](KNOWN-ISSUES.md) for current device and GPU compatibility.

| Requirement | Details |
| --- | --- |
| **Processor** | arm64 with LSE atomics (e.g. Google Tensor G5 on Pixel 10) |
| **Kernel** | Linux 4.19+ without pointer authentication. With it, Linux 5.13+ or a kernel with PAC key control backported (e.g. Android 5.10 GKI). |
| **Memory** | 6 GB RAM for iOS, 8 GB recommended. Support for 4 GB is experimental. Enable memory expansion if available. |
| **Free storage** | 50 GB free (~39 GB when using a local IPSW file) |
| **GPU** | Android 11 or later and a supported GPU ([KNOWN-ISSUES.md](KNOWN-ISSUES.md#gpu)). Pixel 10's PowerVR D-Series (`DXT-48-1536 MC1`) is supported. |
| **Firmware** | iOS 27.2.1 for iPhone 14, downloaded from Apple's servers during setup (Apple's software, under Apple's license; complying with that license is up to you) |

## Getting started

1. Build or download the latest `VetTVPocket-*.apk` from
   [Releases](https://github.com/Vet-TV/vettv-pocket/releases/latest), install it, and open it.
   (For CI release builds, add a base64-encoded keystore as the `ANDROID_KEYSTORE` repository
   secret so updates sign consistently.)
2. Follow the first-run setup guide:
   - **Check device:** checks processor, kernel, memory, storage, and GPU.
   - **Allow processes:** lifts Android's child-process ("phantom process") limit
     (Developer options on Android 13+, ADB on Android 12) and allows background running.
   - **Get firmware:** downloads the required firmware (~11 GB, resumable) from Apple's
     servers, or lets you pick a local IPSW file already on your phone.
   - **Prepare:** unpacks and prepares the firmware on the phone (about two minutes).
3. **Boot iOS.** The first boot takes a few minutes at the Apple logo, like setting up a
   newly restored iPhone. Later boots take under a minute and go straight to the Home Screen
   (there is no lock screen, and the side button does not lock).

### Troubleshooting & bug reports

Read [KNOWN-ISSUES.md](KNOWN-ISSUES.md) before opening an issue. Right after the problem,
before reopening the app (each boot overwrites the log), long-press VetTV Pocket's icon →
**Settings** → **Feedback and diagnostics** → **Share logs**. Attach the ZIP to a
[bug report](https://github.com/Vet-TV/vettv-pocket/issues/new/choose).

## Documentation

| Document | Contents |
| --- | --- |
| [docs/building.md](docs/building.md) | Building from source, deploying from a computer, and host-side firmware setup |
| [docs/development.md](docs/development.md) | Running tests, `ikernel` options, remote panel/audio tools, and debugging |
| [docs/architecture.md](docs/architecture.md) | System internals, Android app details, host links, and repository layout |
| [gpu/README.md](gpu/README.md) | Hardware rendering, GPU build, tests, and frame-rate benchmarks |
| [docs/gpu/README.md](docs/gpu/README.md) | GPU engineering notes and driver workarounds (including PowerVR / Pixel 10) |
| [KNOWN-ISSUES.md](KNOWN-ISSUES.md) | Known issues, device requirements, and GPU support status |
| [CONTRIBUTING.md](CONTRIBUTING.md) | Licensing rules, DCO sign-off, and clean-room policy |

## Legal & Attribution

VetTV Pocket is a fork of [tiann/iDroid](https://github.com/tiann/iDroid) maintained by
[VetTV Studios](https://www.vettvstudios.com). It is an independent project, not affiliated
with or endorsed by Apple, Google, or the upstream iDroid project.
iOS and iPhone are trademarks of Apple Inc.; Android is a trademark of Google LLC.

In compliance with upstream [TRADEMARKS.md](TRADEMARKS.md) (GPLv3 section 7(e)), this fork
uses its own app name (`VetTV Pocket`), Android package name (`com.vettvstudios.pocket`),
and original VetTV Studios icon and boot animation (`tools/gen_logo.py`, `BootAnimation.java`).

This repository contains no firmware and no code of Apple's. `kernel/gen/` holds names of
system calls and MIG routines taken from the tables in Apple's open-source XNU;
`gpu/bundle/compat/` declares a few calls and records as those sources give them, and names
one class of the firmware's IOGPU framework, for the link.

## License

Copyright (C) 2026 the iDroid authors and VetTV Studios contributors (each commit's author, in the git history).

VetTV Pocket is free software: you can redistribute it and/or modify it under the terms of the
GNU General Public License as published by the Free Software Foundation, either version 3
of the License, or (at your option) any later version ([LICENSE](LICENSE)). It is
distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the
implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. Each source file
names its license on its first line (`SPDX-License-Identifier`).

Other people's work in the repository and in the app stays under its own license:

- `gpu/patches/` holds changes to `reims-vgpu` and `metal2vulkan`, which are their authors'
  under the GNU GPL (version 2 or later) or LGPL (version 3 or later); the patches, and
  `gpu/bundle/compat/` that the bundle's build uses, carry those licenses
  (`GPL-2.0-or-later OR LGPL-3.0-or-later`). The app carries the two built from their
  sources at the commits `gpu/sources.lock` pins, with these patches.
- `tools/fwprep/aea/` is blacktop's, under the MIT license
  ([its LICENSE](tools/fwprep/aea/LICENSE)).
