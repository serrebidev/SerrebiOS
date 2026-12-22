#!/bin/bash
# Rebuild the three matching GNOME development packages with Fedora's packaging.
# SerrebiOS-Repo-DNF sets RELEASE to its release number, for the packages that keep installed systems current.
set -euo pipefail

dnf -qy install curl git rpm-build 'dnf5-command(builddep)' createrepo_c xz
work=$(mktemp -d)
trap 'rm -rf -- "$work"' EXIT
top="$work/rpmbuild"
mkdir -p "$top"/{SOURCES,SPECS} /rpms

for package in evolution-data-server evolution evolution-ews; do
	echo "== $package"
	fedora="https://src.fedoraproject.org/rpms/$package/raw/f45/f"
	spec="$top/SPECS/$package.spec"
	source="$work/$package"
	git clone --quiet --depth 1 "https://gitlab.gnome.org/GNOME/$package.git" "$source"
	commit_time=$(git -C "$source" show -s --format='%ct')
	revision="$commit_time.git$(git -C "$source" rev-parse --short=12 HEAD)"
	version=$(sed -nE 's/^[[:space:]]*VERSION ([0-9]+\.[0-9]+\.[0-9]+)[[:space:]]*$/\1/p' "$source/CMakeLists.txt" | head -n 1)
	test -n "$version"
	printf '3.63\n%s\n' "$version" | sort -VC

	curl -fsSL --retry 3 "$fedora/$package.spec" -o "$spec"
	sed -i -E "s/^Version:.*/Version: $version/; s/^Release:.*/Release: ${RELEASE:-0.1.$revision}%{?dist}/; s#^Source:.*#Source: %{name}-%{version}.tar.xz#" "$spec"
	sed -i '/^%changelog$/,$d' "$spec"
	# The DNF repository serves x86_64 file names only.
	[[ -z ${RELEASE:-} ]] || sed -i '/^BuildArch:[[:space:]]*noarch/d' "$spec"
	if [[ $package == evolution-data-server ]]; then
		# The development branch bumps these SONAMEs and removes the old certificate prompter.
		sed -i -E \
			-e 's/(libebackend-1\.2\.so\.)11/\112/; s/(libecal-2\.0\.so\.)3/\14/; s/(libedataserver-1\.2\.so\.)28/\129/' \
			-e '/\/(evolution-user-prompter(\.service)?|%\{dbus_service_name_user_prompter\}\.service|module-trust-prompt\.so|pixmaps\/evolution-data-server)$/d' \
			-e 's/^%doc README /%doc README.md /' "$spec"
	elif [[ $package == evolution ]]; then
		# Evolution no longer builds its private copy of libgnomecanvas.
		sed -i -e '/^Provides: bundled(libgnomecanvas)/d' -e '/\/evolution\/libgnomecanvas\.so$/d' "$spec"
	else
		# EWS now installs public headers and pkg-config descriptions for its libraries.
		sed -i '/^%prep/i\
%package devel\
Summary: Development files for Evolution EWS\
Requires: %{name}-core%{?_isa} = %{version}-%{release}\
\
%description devel\
Headers and pkg-config files for the Evolution EWS libraries.\
' "$spec"
		cat >>"$spec" <<'SPEC'

%files devel
%{_includedir}/evolution-ews
%{_libdir}/pkgconfig/evolution-ews*.pc
%{_libdir}/pkgconfig/evolution-microsoft365.pc
SPEC
	fi
	git -C "$source" archive --prefix="$package-$version/" HEAD | xz -T2 >"$top/SOURCES/$package-$version.tar.xz"
	sed -nE 's/^(Source[0-9]+|Patch[0-9]*):[[:space:]]+([^[:space:]#]+).*$/\2/p' "$spec" |
	while read -r asset; do
		curl -fsSL --retry 3 "$fedora/$asset" -o "$top/SOURCES/$asset"
	done
	dnf -qy builddep "$spec"
	SOURCE_DATE_EPOCH=$commit_time rpmbuild -bb --define 'debug_package %{nil}' --define "_topdir $top" "$spec"
	find "$top/RPMS" -name '*.rpm' ! -name '*debuginfo*' ! -name '*debugsource*' -exec cp -t /rpms -- {} +
	createrepo_c --update /rpms
	# The next package must link to this snapshot. Install development headers only in this builder.
	if [[ $package != evolution-ews ]]; then
		dnf -qy --refresh --repofrompath="evolution-edge,file:///rpms" --setopt=evolution-edge.gpgcheck=0 \
			install "$package-devel-$version"
	fi
done
