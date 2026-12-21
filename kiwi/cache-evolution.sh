#!/bin/bash
# Keep one complete local repository. A partial build must never become a cache hit.
set -euo pipefail
cache=${1:?}/cache/evolution
output=$2
image=$3
builder=$(dirname "$0")/build-evolution-rpms.sh
docker image inspect "$image" >/dev/null 2>&1 || docker pull "$image"

inputs() {
	docker image inspect --format '{{.Id}}' "$image"
	sha256sum <"$builder"
	for package in evolution-data-server evolution evolution-ews; do
		git ls-remote --exit-code "https://gitlab.gnome.org/GNOME/$package.git" HEAD
		git ls-remote --exit-code "https://src.fedoraproject.org/rpms/$package.git" refs/heads/f45
	done
}

key=$(inputs | sha256sum)
if [[ -f $cache/key && $(cat "$cache/key") == "$key" ]] &&
	(cd "$cache" && sha256sum --quiet -c checksums); then
	echo "== Reusing verified Evolution RPMs"
	cp -a "$cache"/*.rpm "$cache/repodata" "$output/"
	exit 0
fi

sed 's/\r$//' "$builder" | docker run --rm -i -v "$output:/rpms:z" "$image" bash -s
# An upstream branch can advance while rpmbuild is running.
after=$(inputs | sha256sum)
if [[ $key == "$after" ]]; then
	rm -rf -- "$cache"
	mkdir -p "$cache"
	cp -a "$output"/*.rpm "$output/repodata" "$cache/"
	(cd "$cache" && sha256sum *.rpm repodata/* >checksums)
	echo "$key" >"$cache/key"
fi
