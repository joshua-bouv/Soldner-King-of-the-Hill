import types
from default import LOG

# tuple of gamemodes (Py modules) to import
gamemodes = "Deathmatch", "TeamDeathmatch", "CTF", "Conquest", "CTV", "Rescue", "SuperConquest", "Frontline", "KingOfTheHill"#, "BotConquest", "BombRun", "KingOfHills","Extract"

# Not every game mode may be present. We are making sure that every present game mode is imported.
for gm in gamemodes :
	try : exec "import " + gm
	except ImportError : pass

def ListGameModes() :
	modules = list()
	for k, o in globals().items() :
		if type(o) == types.ModuleType and o.__dict__["__name__"].split(".")[0] == "GameModes" :
			if o.__dict__.has_key("Create") and type(o.__dict__["Create"]) == types.FunctionType :
				modules.append(o)
				LOG("ListGameModes(): GameModes module '%s'" % k)
	modes = [ mod.Create() for mod in modules ]
	return dict( [(m.modename, m) for m in modes] )
