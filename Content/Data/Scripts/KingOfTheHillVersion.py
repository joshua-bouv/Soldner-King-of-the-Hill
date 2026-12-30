#
# The mod's version, and the check of a server's title against it (home screen, server browser).
#

import re

VERSION = "1.17"

title = re.compile(r"king\s*of\s*the\s*hill.*?\b(v(\d+(?:\.\d+)+))", re.IGNORECASE)


def ServerVersion(name) :
	# the version in a King Of The Hill server's title, "" if it has none or it is the player's own
	found = title.search(name)
	if found and found.group(2) != VERSION :
		return found.group(2)
	return ""


def MarkTitle(name) :
	# the title for a server list, with another version in red
	if not ServerVersion(name) :
		return name
	end = title.search(name).end()
	start = title.search(name).start(1)
	return name[:start] + "^2" + name[start:end] + " (you have v" + VERSION + ")^1" + name[end:]


def JoinText(name) :
	return "|info|^9This server runs King Of The Hill ^1v%s^9. You have ^1v%s^9.\n\nThe game may not work properly. You can get the mod on ModDB:\nhttps://www.moddb.com/mods/sldner-king-of-the-hill\n\nJoin anyway?" % (ServerVersion(name), VERSION)
