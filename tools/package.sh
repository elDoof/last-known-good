#!/bin/bash
# Turns builds/ into the files of a release in builds/release/. Run tools/build.sh first. macOS only.
# Signs and notarises the app. IDENTITY is the name of the certificate, NOTARY the keychain profile made with
# `xcrun notarytool store-credentials`. The game installs only updates whose app carries the team in update_installer.gd.
# File names and layout are what installed games look for (src/update/), so do not change them.
set -euo pipefail
cd "$(dirname "$0")/.."
IDENTITY="${IDENTITY:-Developer ID Application}"
NOTARY="${NOTARY:-lkg-notary}"
OUT="$PWD/builds/release"
APP="builds/macos/LastKnownGood.app"
mkdir -p "$OUT"
rm -f "$OUT"/LastKnownGood-*

pack_mac() {
	codesign --force --deep --options runtime --timestamp --sign "$IDENTITY" "$APP"
	codesign --verify --deep --strict "$APP"
	ditto -c -k --keepParent "$APP" "$OUT/notarise.zip"
	xcrun notarytool submit "$OUT/notarise.zip" --keychain-profile "$NOTARY" --wait | tee "$OUT/notary.log"
	rm -f "$OUT/notarise.zip"
	grep -q "status: Accepted" "$OUT/notary.log"
	xcrun stapler staple "$APP"
	spctl --assess --type execute -v "$APP"
	ditto -c -k --keepParent "$APP" "$OUT/LastKnownGood-macos.zip"
}

export COPYFILE_DISABLE=1  # No ._ files for the other systems.
pack_mac > "$OUT/macos.log" 2>&1 & mac=$!
(cd builds/windows && zip -qr -X "$OUT/LastKnownGood-windows.zip" LastKnownGood* -x '*.DS_Store') & win=$!
tar --exclude .DS_Store --uid 0 --gid 0 --uname "" --gname "" -czf "$OUT/LastKnownGood-linux.tar.gz" -C builds/linux $(cd builds/linux && ls -d LastKnownGood*) & lin=$!
failed=0
wait $mac || { echo "FAILED macOS" >&2; tail -15 "$OUT/macos.log" >&2; failed=1; }
wait $win || failed=1
wait $lin || failed=1
ls -lh "$OUT"/LastKnownGood-*
exit $failed
