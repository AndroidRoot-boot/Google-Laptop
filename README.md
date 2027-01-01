# Google Laptop Connect

Windows XP companion for connecting a tablet to a Windows laptop over the same Wi-Fi network.

## Windows XP download

**Download:** [Google-Laptop-Companion.exe](https://github.com/AndroidRoot-boot/Google-Laptop/releases/download/windows-xp-latest/Google-Laptop-Companion.exe)

The 32-bit Windows XP build is published after the GitHub Actions workflow succeeds. If the release is not available yet, check [Build status](https://github.com/AndroidRoot-boot/Google-Laptop/actions/workflows/windows-companion.yml).

## Screen viewing from the tablet

1. Run the companion on the Windows XP laptop and click **Start Connect**.
2. On the tablet, open `http://LAPTOP-IP:47622/screen` (replace `LAPTOP-IP` with the laptop's local Wi-Fi IP).
3. The tablet refreshes the laptop screen while the connection is running.
4. Click **Stop Connect** on the laptop to stop the server and screen sharing immediately.

Screen viewing is available only while the user has started the companion connection. Use only on a trusted local Wi-Fi network. This feature provides viewing only, not remote keyboard or mouse control.
