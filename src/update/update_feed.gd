class_name UpdateFeed
extends RefCounted
## Reads what GitHub says about the newest release. Nothing in here touches the network or the disk.

const REPOSITORY := "elDoof/last-known-good"
const LATEST := "https://api.github.com/repos/%s/releases/latest" % REPOSITORY
const PAGE := "https://github.com/%s/releases/latest" % REPOSITORY
const DOWNLOADS := "https://github.com/%s/releases/download/" % REPOSITORY
const PACKAGES := {"macOS": "LastKnownGood-macos.zip", "Windows": "LastKnownGood-windows.zip", "Linux": "LastKnownGood-linux.tar.gz"}
const SHA256_LENGTH := 64


## The release as {version, url, size, sha256}, or {} when it is unusable, incomplete or not newer than `current`.
static func newer_release(answer: Variant, current: String, system: String) -> Dictionary:
	if not answer is Dictionary or answer.get("draft", true) or answer.get("prerelease", true):
		return {}
	var version := str(answer.get("tag_name", "")).trim_prefix("v")
	var assets: Variant = answer.get("assets")
	if not is_newer(version, current) or not PACKAGES.has(system) or not assets is Array:
		return {}
	for asset: Variant in assets:
		if asset is Dictionary and asset.get("name") == PACKAGES[system]:
			return _checked(asset, version)
	return {}


## A package counts only if it lies in our own repository and GitHub names its checksum.
static func _checked(asset: Dictionary, version: String) -> Dictionary:
	var url := str(asset.get("browser_download_url", ""))
	var digest := str(asset.get("digest", ""))
	var sha := digest.trim_prefix("sha256:").to_lower()
	if not url.begins_with(DOWNLOADS) or not digest.begins_with("sha256:") or sha.length() != SHA256_LENGTH or not sha.is_valid_hex_number():
		return {}
	return {"version": version, "url": url, "size": int(asset.get("size", 0)), "sha256": sha}


## Compares versions like 1.10.0 number by number. Anything else is never newer.
static func is_newer(version: String, current: String) -> bool:
	var ours := _numbers(current)
	var theirs := _numbers(version)
	if ours.is_empty() or theirs.is_empty():
		return false
	for i in 3:
		if theirs[i] != ours[i]:
			return theirs[i] > ours[i]
	return false


static func _numbers(version: String) -> Array[int]:
	var out: Array[int] = []
	var parts := version.split(".")
	if parts.size() != 3:
		return out
	for part in parts:
		if not part.is_valid_int() or int(part) < 0:
			return [] as Array[int]
		out.append(int(part))
	return out
