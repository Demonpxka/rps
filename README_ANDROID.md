RPS Game — Android build instructions

This repository now includes a Kivy port of the Pygame RPS simulation in `main.py`.
Follow these steps to build an APK using Buildozer on Linux (WSL or a VM recommended).

Quick checklist:
- Use Ubuntu 20.04/22.04 or similar
- Install system dependencies (see Buildozer docs)

Install Buildozer (example using WSL/Ubuntu):

```bash
sudo apt update
sudo apt install -y python3-pip build-essential git zip unzip openjdk-11-jdk
python3 -m pip install --user --upgrade pip
python3 -m pip install --user buildozer
# add ~/.local/bin to PATH if needed
export PATH=$PATH:~/.local/bin
```

Initialize Buildozer and build:

```bash
cd /path/to/RPS
# ensure main.py is present
buildozer init
# edit buildozer.spec if needed (package name, requirements)
buildozer android debug
# or for release: buildozer android release
```

Notes:
- The build must run on Linux; Windows cannot run Buildozer natively.
- If you prefer, use a cloud CI image (GitHub Actions) with `buildozer` installed.
- You may need to add more Python requirements to `buildozer.spec` depending on features.

Testing on device:
- Connect your Android device via USB (enable developer mode + USB debugging)
- Buildozer can install the APK automatically with `buildozer android debug deploy run`

If you want, I can:
- Further port more features from `rps_pygame.py` (emoji rendering, UI polish, spawn controls).
- Produce a ready GitHub Actions workflow to build the APK in CI and attach artifacts.

CI build (GitHub Actions)
---------------------------------
I added a GitHub Actions workflow at `.github/workflows/build_apk.yml` which runs Buildozer on an Ubuntu runner. Push your branch to GitHub and trigger the workflow (or run it manually). The first run will download the Android SDK and NDK and can take a long time (30–60 minutes).

When the workflow completes it will upload the built APK as an artifact named `rps-apk`.
