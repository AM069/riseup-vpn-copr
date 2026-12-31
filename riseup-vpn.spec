%global upstream_name bitmask-vpn
%global upstream_url  https://github.com/leapcode/%{upstream_name}
%global debug_package %{nil}
# Disable LTO because libgoshim.a is a Go c-archive linked into the Qt6 binary
%global _lto_cflags   %{nil}
%{!?_metainfodir: %global _metainfodir %{_datadir}/metainfo}

%if 0%{?suse_version}
%if 0%{?suse_version} >= 1699
%global dist_tag .tw
%else
%global dist_tag .lp%{suse_version}
%endif
%else
%global dist_tag %{?dist}
%endif

Name:           riseup-vpn
Version:        0.25.8
Release:        3%{dist_tag}
Summary:        Easy, fast, and secure VPN service from riseup.net

License:        GPL-3.0-or-later
URL:            https://riseup.net/en/vpn
Source0:        %{upstream_url}/archive/%{version}/%{upstream_name}-%{version}.tar.gz
Source1:        net.riseup.vpn.metainfo.xml

# Update expired Riseup CA certificate (LEAP Root CA valid 2026-11-03 to 2031-11-03)
# Upstream commit: https://github.com/leapcode/bitmask-vpn/commit/c51754337dcfa75e388574c29bc1d085f60ee63f
Patch0:         0001-update-expired-riseup-ca.patch

ExclusiveArch:  x86_64 aarch64

BuildRequires:  desktop-file-utils
BuildRequires:  gcc
BuildRequires:  gcc-c++
BuildRequires:  make
BuildRequires:  pkgconfig(gl)
BuildRequires:  python3

%if 0%{?suse_version}
BuildRequires:  AppStream
BuildRequires:  go >= 1.22
BuildRequires:  qt6-base-devel
BuildRequires:  qt6-declarative-devel
BuildRequires:  qt6-svg-devel
BuildRequires:  qt6-tools-linguist
%else
BuildRequires:  appstream
BuildRequires:  golang >= 1.22
BuildRequires:  qt6-qtbase-devel
BuildRequires:  qt6-qtdeclarative-devel
BuildRequires:  qt6-qtsvg-devel
BuildRequires:  qt6-qttools-devel
%endif

Requires:       hicolor-icon-theme
Requires:       iptables
Requires:       openvpn
Requires:       polkit
Requires:       python3

%if 0%{?suse_version}
Requires:       iproute2
Requires:       procps
Requires:       qt6-declarative-imports
%else
Requires:       iproute
Requires:       procps-ng
Requires:       qt6-qtbase-gui
Requires:       qt6-qtdeclarative
Requires:       qt6-qtsvg
%endif

%description
RiseupVPN is a preconfigured build of the open-source Bitmask VPN client for
riseup.net.

The service does not require a user account, does not keep logs, and is funded
entirely by user donations.

%prep
%autosetup -p1 -n %{upstream_name}-%{version}

# Use system Python path for the privileged helper script
sed -i '1s|^#!/usr/bin/env python3|#!/usr/bin/python3|' pkg/pickle/helpers/bitmask-root

# Match the canonical sbindir path so pkexec authorizes bitmask-root across
# distributions with either separate /usr/sbin or unified /usr/sbin -> /usr/bin
sed -i 's|/usr/sbin/bitmask-root|%{_sbindir}/bitmask-root|g' pkg/pickle/helpers/se.leap.bitmask.policy

# Honor distro compiler and linker hardening flags (PIE, RELRO, FORTIFY_SOURCE, stack-protector)
cat >> bitmask.pro <<'EOF'
QMAKE_CFLAGS_RELEASE += $$(RPM_OPT_FLAGS)
QMAKE_CXXFLAGS_RELEASE += $$(RPM_OPT_FLAGS)
QMAKE_LFLAGS_RELEASE += $$(RPM_LD_FLAGS)
EOF

%build
export PROVIDER=riseup
export VENDOR_PATH=providers
export VERSION=%{version}
export RELEASE=yes
export PATH="%{_libdir}/qt6/bin:%{_libexecdir}/qt6:${PATH}"
export QMAKE="$(command -v qmake6)"
export LRELEASE="$(command -v lrelease6 || command -v lrelease || echo %{_libdir}/qt6/bin/lrelease)"

%if 0%{?suse_version}
export RPM_OPT_FLAGS="%{optflags}"
export RPM_LD_FLAGS="-Wl,-z,relro -Wl,-z,now -pie"
%else
export RPM_OPT_FLAGS="%{optflags}"
export RPM_LD_FLAGS="%{?build_ldflags}"
%endif

# Offline Go build using the upstream vendored dependencies
export GOTOOLCHAIN=local
export GOFLAGS="-mod=vendor"
export GOCACHE="${PWD}/.gocache"

# gui/build.sh passes these unquoted; keep them clean single tokens
export CC=gcc
export CXX=g++
export AR=ar
export LD=gcc
unset CGO_CFLAGS CGO_LDFLAGS LDFLAGS

make gen_providers_json
make relink_vendor
make build

%install
install -Dm 0755 build/qt/release/%{name} \
    %{buildroot}%{_bindir}/%{name}
install -Dm 0755 pkg/pickle/helpers/bitmask-root \
    %{buildroot}%{_sbindir}/bitmask-root
install -Dm 0644 pkg/pickle/helpers/se.leap.bitmask.policy \
    %{buildroot}%{_datadir}/polkit-1/actions/se.leap.bitmask.policy

install -Dm 0644 providers/riseup/assets/icon.png \
    %{buildroot}%{_datadir}/icons/hicolor/256x256/apps/%{name}.png
install -Dm 0644 providers/riseup/assets/icon.svg \
    %{buildroot}%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
install -Dm 0644 %{SOURCE1} \
    %{buildroot}%{_metainfodir}/net.riseup.vpn.metainfo.xml

install -d %{buildroot}%{_datadir}/applications
cat > %{buildroot}%{_datadir}/applications/net.riseup.vpn.desktop <<'EOF'
[Desktop Entry]
Version=1.0
Type=Application
Name=RiseupVPN
Comment=VPN client for riseup.net
Comment[de]=VPN-Client für riseup.net
Comment[es]=Cliente VPN para riseup.net
Exec=riseup-vpn %U
Terminal=false
Icon=riseup-vpn
Categories=Network;
StartupNotify=true
Keywords=encryption;vpn;riseup;leap;bitmask;
EOF

%check
desktop-file-validate %{buildroot}%{_datadir}/applications/net.riseup.vpn.desktop
appstreamcli validate --no-net %{buildroot}%{_metainfodir}/net.riseup.vpn.metainfo.xml

%files
%license LICENSE
%doc README.md CHANGELOG
%{_bindir}/%{name}
%{_sbindir}/bitmask-root
%{_datadir}/applications/net.riseup.vpn.desktop
%{_datadir}/icons/hicolor/256x256/apps/%{name}.png
%{_datadir}/icons/hicolor/scalable/apps/%{name}.svg
%{_datadir}/polkit-1/actions/se.leap.bitmask.policy
%{_metainfodir}/net.riseup.vpn.metainfo.xml

%changelog
* Thu Dec 31 2026 AM069 <47285814+AM069@users.noreply.github.com> - 0.25.8-3
- Honor distro compiler and linker hardening flags (PIE, Full RELRO, FORTIFY_SOURCE)

* Thu Dec 31 2026 AM069 <47285814+AM069@users.noreply.github.com> - 0.25.8-2
- Add EPEL 10 (RHEL/CentOS/Alma/Rocky 10) and openSUSE (Tumbleweed/Leap 16) support

* Wed Dec 30 2026 AM069 <47285814+AM069@users.noreply.github.com> - 0.25.8-1
- Initial Fedora Copr package for RiseupVPN 0.25.8 with upstream CA fix (c5175433)
