# webkord

A WebKitGTK wrapper around Discord's web client. Currently supporting any systems that support WebKitGTK, so definitely Linux, possibly *BSD, and probably not for Windows and MacOS.

If you're using NixOS, simply run `nix-shell` while setting this directory as the working directory and then run `python3.12 ./demo.py`.

If you're using any other Linux Distribution, you need the following dependencies (untested, create an issue if this doesn't work):
- `python3-gi` ([Debian Unstable](https://packages.debian.org/sid/python3-gi), Arch users should use [pip](https://pypi.org/project/PyGObject/) (?))
- `gir1.2-webkit2-4.1` ([Debian Unstable](https://packages.debian.org/sid/gir1.2-webkit2-4.1), [AUR](https://aur.archlinux.org/packages/webkit2gtk-4.1-imgpaste))
- `gir1.2-gtk-3.0` ([Debian Unstable](https://packages.debian.org/sid/gir1.2-gtk-3.0), [AUR](https://aur.archlinux.org/packages/gtk3-classic))

Expect some things to break along with increased memory usage, unfortunately. I will try to address this issue as I continue to develop this project.