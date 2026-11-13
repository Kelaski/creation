class_name GameVersion
extends RefCounted
## The game's version. A joiner sends it in the join handshake and the host turns away any other
## (NetSession). Bump it whenever builds can no longer play together.

const CURRENT: String = "0.1.0"
