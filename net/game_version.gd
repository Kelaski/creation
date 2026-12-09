class_name GameVersion
extends RefCounted
## The version players must share to play together: the release tag (BuildVersion), so builds of
## the same release match and any other release does not. The editor and checks have no
## version.txt: they are "dev" and match each other only. A joiner sends it in the join handshake
## and the host turns away any other (NetSession); Steam lobbies carry it for the browser and
## Quick Play.

const DEV: String = "dev"


static func current() -> String:
	var tag: String = str(BuildVersion.current().get("tag", ""))
	return tag if tag != "" else DEV
