# Install RiseupVPN on Fedora with DNF

[![Copr build status](https://copr.fedorainfracloud.org/coprs/amatin/riseup-vpn/package/riseup-vpn/status_image/last_build.png)](https://copr.fedorainfracloud.org/coprs/amatin/riseup-vpn/package/riseup-vpn/)

This repository packages RiseupVPN as a native Fedora RPM through the [amatin/riseup-vpn Copr project](https://copr.fedorainfracloud.org/coprs/amatin/riseup-vpn/). Every build compiles directly from stable upstream source tags in [LEAP bitmask-vpn](https://0xacab.org/leap/bitmask-vpn) using the `riseup` provider configuration.

> **Disclaimer**: This is an unofficial community package. Neither Riseup nor the LEAP Encryption Access Project endorses or maintains this repository.

## Install on Fedora

Fedora Copr builds packages for Fedora 43, Fedora 44, Fedora 45, and Rawhide on both `x86_64` and `aarch64`.

Enable the Copr repository and install `riseup-vpn` with DNF:

```bash
sudo dnf copr enable amatin/riseup-vpn
sudo dnf install riseup-vpn
```

After you enable the repository, RiseupVPN also appears in GNOME Software and KDE Discover through the bundled AppStream metadata (`net.riseup.vpn.metainfo.xml`). If you prefer an offline install without enabling Copr, you can download the Copr-signed `.rpm` packages from [GitHub Releases](https://github.com/AM069/riseup-vpn-copr/releases).

## What makes this package clean

This repository focuses on a single package so it doesn't interfere with core Fedora system libraries or tools:

- **Updated Riseup CA certificate**: Backports upstream commit [c5175433](https://github.com/leapcode/bitmask-vpn/commit/c51754337dcfa75e388574c29bc1d085f60ee63f) onto `0.25.8` to replace the expired November 2026 certificate with the new LEAP Root CA (valid through November 2031); on each new release, the updater inspects upstream's `riseup-ca.crt` with OpenSSL and removes this patch only when upstream ships a valid certificate
- **Single-package Copr**: Ships only `riseup-vpn`, so `dnf upgrade` never overwrites official Fedora packages
- **Offline Copr builds**: Compiles inside Fedora Copr's offline mock environment using upstream's vendored Go modules (`GOTOOLCHAIN=local` and `GOFLAGS="-mod=vendor"`)
- **Fedora 42+ Polkit alignment**: Installs `bitmask-root` into `%{_sbindir}` and aligns `se.leap.bitmask.policy` to `%{_sbindir}/bitmask-root`, avoiding `pkexec` path mismatches after the `/usr/sbin` merge
- **No root `%post` scriptlets**: RPM owns every binary, icon, desktop entry, AppStream file, and Polkit policy cleanly
- **Daily upstream tracking**: A scheduled GitHub Actions workflow in [update-upstream.yml](.github/workflows/update-upstream.yml) checks upstream stable tags each day, updates `riseup-vpn.spec` and `net.riseup.vpn.metainfo.xml`, and triggers a Copr rebuild

## Configure automatic rebuilds

Manual commits and the daily GitHub Actions updater each trigger Copr differently, so set both webhooks in your repository settings:

1. Open [amatin/riseup-vpn integrations](https://copr.fedorainfracloud.org/coprs/amatin/riseup-vpn/integrations/) in Fedora Copr.
2. Copy the GitHub webhook URL into **Settings** > **Webhooks** in this GitHub repository to rebuild on manual pushes.
3. Copy the Custom webhook URL for `riseup-vpn` into **Settings** > **Secrets and variables** > **Actions** as `COPR_WEBHOOK_URL`. GitHub doesn't trigger repository webhooks for commits pushed by `GITHUB_TOKEN`, so the daily workflow calls this URL directly.

## Build and test locally

You can generate the source RPM (SRPM) and test a full chroot build on your Fedora workstation with `mock`.

Install the local RPM build tools, create the SRPM, and rebuild it for Fedora 45:

```bash
sudo dnf install rpm-build mock curl make
make -f .copr/Makefile srpm outdir=./srpm
mock -r fedora-45-x86_64 --rebuild ./srpm/riseup-vpn-*.src.rpm
```
