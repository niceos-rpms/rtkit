Name:           rtkit
Version:        0.11
Release:        1%{?dist}
Summary:        Realtime Policy and Watchdog Daemon
Summary(ru):    Демон политики realtime и watchdog

# RU: Демон распространяется под GPLv3+, клиентская реализация — под MIT.
# EN: The daemon is GPLv3+, the reference client implementation is MIT.
# RU: Файл LICENSE в исходниках может содержать неточное описание лицензии клиента.
# EN: The LICENSE file in sources may contain an inaccurate statement about the client's license.
License:        GPL-3.0-or-later AND MIT
URL:            http://git.0pointer.net/rtkit.git/
Source0:        http://0pointer.de/public/%{name}-%{version}.tar.xz
Source1:        rtkit.sysusers

Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/rtkit-mq_getattr.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/0001-SECURITY-Pass-uid-of-caller-to-polkit.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/rtkit-controlgroup.patch
# RU: Временно отключаем -Werror=format-security, иначе ломает сборку.
# EN: Temporarily disable -Werror=format-security; otherwise the build breaks.
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/format-security.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/0001-Fix-borked-error-check.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/0001-systemd-update-sd-daemon.-ch.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/0002-Remove-bundled-copy-of-sd-daemon.-ch.patch
Patch:         https://src.fedoraproject.org/rpms/rtkit/raw/rawhide/f/remove-debug-messages.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildRequires:  autoconf
BuildRequires:  automake
BuildRequires:  dbus-devel >= 1.2
BuildRequires:  libcap-devel
BuildRequires:  libtool
BuildRequires:  make
BuildRequires:  polkit-devel
BuildRequires:  systemd-devel
BuildRequires:  systemd-rpm-macros

Requires:       dbus
Requires:       polkit

%description
RealtimeKit is a D-Bus system service that changes the scheduling policy of
user processes/threads to SCHED_RR (i.e. realtime scheduling mode) on request.
It is intended to be used as a secure mechanism to allow real-time scheduling
to be used by normal user processes.

%description -l ru
RealtimeKit — системная служба D-Bus, которая по запросу изменяет политику
планирования пользовательских процессов/потоков на SCHED_RR (realtime).
Предназначена для безопасного предоставления realtime-планирования обычным
пользовательским процессам.

%prep
%autosetup -p1
 
%build
autoreconf -fvi
%configure --with-systemdsystemunitdir=%{_unitdir}
%make_build
./rtkit-daemon --introspect > org.freedesktop.RealtimeKit1.xml

%install
%make_install
install -Dm 0644 org.freedesktop.RealtimeKit1.xml \
    %{buildroot}%{_datadir}/dbus-1/interfaces/org.freedesktop.RealtimeKit1.xml
install -Dpm 0644 %{SOURCE1} %{buildroot}%{_sysusersdir}/rtkit.conf

# RU: Переносим D-Bus policy в /usr (статлес-подход).
# EN: Move the D-Bus policy file into /usr (stateless approach).
mkdir -p %{buildroot}%{_datadir}/dbus-1/system.d
mv %{buildroot}%{_sysconfdir}/dbus-1/system.d/org.freedesktop.RealtimeKit1.conf \
    %{buildroot}%{_datadir}/dbus-1/system.d/

rmdir %{buildroot}%{_sysconfdir}/dbus-1/system.d || :
rmdir %{buildroot}%{_sysconfdir}/dbus-1 || :
rmdir %{buildroot}%{_sysconfdir} || :

%post
%systemd_post rtkit-daemon.service
dbus-send --system --type=method_call --dest=org.freedesktop.DBus / org.freedesktop.DBus.ReloadConfig >/dev/null 2>&1 || :

%preun
%systemd_preun rtkit-daemon.service

%postun
%systemd_postun_with_restart rtkit-daemon.service

%files
%doc README GPL LICENSE rtkit.c rtkit.h
%attr(0755,root,root) %{_sbindir}/rtkitctl
%attr(0755,root,root) %{_libexecdir}/rtkit-daemon
%{_datadir}/dbus-1/system-services/org.freedesktop.RealtimeKit1.service
%{_datadir}/dbus-1/system.d/org.freedesktop.RealtimeKit1.conf
%{_datadir}/dbus-1/interfaces/org.freedesktop.RealtimeKit1.xml
%{_datadir}/polkit-1/actions/org.freedesktop.RealtimeKit1.policy
%{_unitdir}/rtkit-daemon.service
%{_mandir}/man8/*
%{_sysusersdir}/rtkit.conf

%changelog
* Mon Feb 02 2026 NiceOS Team <niceos@ncsgp.ru> - 0.11-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
