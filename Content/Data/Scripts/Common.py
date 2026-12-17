#
# Py library modules
#
import math

#
# Game engine API modules
#
import MsgSys, sgp, Net, Sound, o2ds, Item, ODB
import default
from default import *
import DI
import GameUnitSoldier, GameUnitFlyer, GameUnitVehicle, GameUnits, GameUnitBotAI, GamePlay, Message, Cmd
import Terrain, TerrainRenderer
from rsc import GetString as _
import CustomTexture

#
# Our own Py script modules
#

import SGPObject3D, Property, Camera

# 05.10.2k4 Sven Schlosser
# #3916  Server resets to defaults at the start of each round.
# 
# Globals to prevent reload configuration every time the map starts
lastGameMode = ""
firstRun = True
# ~#3916

#
# Classes
#

class Vector3 :
	def __init__(self, x, y, z) :
		self.x = x
		self.y = y
		self.z = z


class Quaternion :
	def __init__(self, x, y, z, w) :
		self.x = x
		self.y = y
		self.z = z
		self.w = w


def TupleToVector3(triple) :
	return Vector3(triple[0], triple[1], triple[2])


class GameArea :

	def __init__(self, x, z, half_edge) :
		self.x = x
		self.z = z
		self.half_edge = half_edge

	def GetCoords(self) :
		return self.x, self.z, self.half_edge

	def Prepare(self, create_items) :
		LOG("loading detail maps for (%f,%f) size %f" % (self.x, self.z, self.half_edge))

		# camera initialisation, set scene offset
		sgp.InitCamera(self.x, self.z)


		x = int(self.x)
		z = int(self.z)
		half_edge = int(self.half_edge)

		# load detail maps in this rectangle
		Terrain.PrepareArea(x - half_edge, z - half_edge, x + half_edge, z + half_edge, create_items)

		# position camera at some valid location (only while connecting to the server)
		if isonline :
			Camera.SetCameraMode(0)
			Camera.InitMode0(self.x, sgp.HeightAt(self.x, self.z) + 1.5, self.z)

		# Preobtain terrain data (will be limited to 4km x 4km in ScriptExtensionsTerrainRenderer.InitGameArea)
		TerrainRenderer.InitGameArea(x - half_edge, z - half_edge, x + half_edge, z + half_edge)



class Folders :

	def GetFolders(self) :
		return self.__dict__.values()


	def Setup(self) :
		self.teams = MsgSys.CreateFolder(0,"Teams")
		self.GameLogic = MsgSys.CreateFolder(0,"GameLogic")
		self.Interact = MsgSys.CreateFolder(folders.GameLogic,"Interact")
		self.RigidBody = MsgSys.CreateFolder(folders.GameLogic,"RigidBody")
		self.GameTickers = MsgSys.CreateFolder(0,"GameTickers")
		self.Chat = MsgSys.CreateFolder(0,"Chat")
		self.Shots = MsgSys.CreateFolder(folders.GameLogic,"Shots")
		self.players = Net.PlayersFolder()
		self.mappositions = MsgSys.CreateFolder(0, "Map Positions")
		self.waypoints = MsgSys.CreateFolder(0, "Waypoints")
		self.targetManager = MsgSys.CreateFolder(0, "TargetManager")
		self.votes = MsgSys.CreateFolder(0, "Votes")
		self.Items = MsgSys.GetFolderID("\\Items")
		self.WeaponBanks = MsgSys.CreateFolder( self.Items, "WeaponBanks" )
		self.itemfilters = MsgSys.CreateFolder(0, "Item Filters")
		self.objects = MsgSys.GetFolderID("\\Objects")
		self.config = MsgSys.GetFolderID("\\Config")
		self.weather = MsgSys.CreateFolder(0, "Weather")
		self.textures = MsgSys.GetFolderID("\\SceneGraph\\Data\\Texture")
		self.warehouse = MsgSys.CreateFolder( 0, "Warehouse")
		self.teamcashrequests = MsgSys.CreateFolder(self.warehouse, "Team Cash Requests")
		
		self.refillstations = MsgSys.CreateFolder(0, "RefillStations")
		
		self.terrain_modifications = MsgSys.GetFolderID("\\Modifications")
		self.terrain_states = MsgSys.GetFolderID("\\States")
		
		self.shothelper = MsgSys.CreateFolder( self.Items, "ShotHelper" )
		self.soldierControls = MsgSys.CreateFolder( 0,"SoldierControls")

class ScoreTableFlags :
	def __init__(self) :
		# bitmapped scoretable flags
		self.showTeamScore = 1
		self.showTeamCaps = 2
		self.fastRefreshRate = 4
		self.showPlayerScore = 8
		self.showPlayerCaps = 16
		self.showPlayerKills = 32


class Sounds :
	def __init__(self) :
		self.amb = Sound.InvalidSoundID
		self.frogs = Sound.InvalidSoundID

	def StopAll(self) :
		Sound.Stop(self.amb)
		self.amb = Sound.InvalidSoundID

		Sound.Stop(self.frogs)
		self.frogs = Sound.InvalidSoundID


class GfxChars :
	dash = "%0f%"
	pipe = "%10%"
	plus = "%11%"
	headingstyle = "|pal2|^1"
	cellstyle = "|pal1|^1"


class ScoreTableWindows :
	def __init__(self) :
		self.lteamframe = o2ds.CXMLGridView("clist.lteamframe")
		self.rteamframe = o2ds.CXMLGridView("clist.rteamframe")
		self.noteamframe = o2ds.CXMLGridView("clist.noteamframe")
		self.lteamtitle = o2ds.CXMLGridView("clist.lteamtitle")
		self.rteamtitle = o2ds.CXMLGridView("clist.rteamtitle")
		self.ltable = o2ds.CXMLGridView("clist.lplayerlist")
		self.rtable = o2ds.CXMLGridView("clist.rplayerlist")
		self.singletable = o2ds.CXMLGridView("clist.playerlist")
		self.title = o2ds.I2DWindow("clist.title")

		# three views for 3-team game modes (King Of The Hill), keyed by team id
		self.t3frames = [ o2ds.I2DWindow("clist.t%dframe" % tid) for tid in (1, 2, 3) ]
		self.t3titles = {}
		self.t3tables = {}
		for tid in (1, 2, 3) :
			self.t3titles[tid] = o2ds.I2DWindow("clist.t%dtitle" % tid)
			self.t3tables[tid] = o2ds.CXMLGridView("clist.t%dplayerlist" % tid)

		lflags = o2ds.TEXT_LEFT
		flags = o2ds.TEXT_CENTERX

		for table in (self.ltable, self.rtable, self.singletable) + tuple(self.t3tables.values()) :
			table.SetColumnState(0, 8, 1, flags)
			table.SetHeaderItemText(0, GfxChars.headingstyle + "%06%", flags)
			table.SetColumnState(1, 8, 1, flags)
			table.SetHeaderItemText(1, GfxChars.headingstyle + "%05%", flags)
			
			# 22.10.2k4 Sven Schlosser
			# Adding score
			table.SetColumnState(2, 15, 1, flags)
			table.SetHeaderItemText(2, GfxChars.headingstyle + "%04%", flags)
			# ~Adding score
			
			table.SetColumnState(3, 15, 1, flags)
			table.SetHeaderItemText(3, GfxChars.headingstyle + "%07%", flags)
			table.SetColumnState(4, 46, 1, lflags)
			table.SetHeaderItemText(4, GfxChars.headingstyle + _("ScoreTablePlayer"), lflags)
			table.SetColumnState(5, 15, 1, lflags)
			table.SetHeaderItemText(5, GfxChars.headingstyle + "%08%", lflags)

#
# Globals
#

folders = Folders()
mapsounds = Sounds()
scoretableflags = ScoreTableFlags()
scoretablewindows = None
scoretablename = "clientList"
mapcyclefilename = "$0/bin/Config/mapcycle2.txt"

serverconfigpid = 0
accountingpid = 0
playercount = 0
lastscoretabletime = 0
serverChat = 0
gamestatepid = 0
highestfrags = 0
highestteamscore = 0
botcount = 0
isserver = False
isonline = False
currentgamearea = None
currentgamemap = ""
musicid = Sound.InvalidSoundID

spawnindex = 0
tankspawnindex = 0
helispawnindex = 0
vehiclespawnindex = 0

# messagetype values for SendMessage()
msgtypeChat = 0
msgtypeSystem = msgtypeChat + 1
msgtypeKill = msgtypeSystem + 1

#
# Functions private to this module start with an underscore ('_'). They should be called from
# this module only. From other Python code, only those functions not starting with an underscore
# should be called.
#
# This is not a Python language rule. It is meant as a convenience.
#



def Init() :

	global accountingpid, serverconfigpid

	_InitLights()

	folders.Setup()

	accountingpid = MsgSys.GetPropertyID(folders.config, "Accounting")
	serverconfigpid = MsgSys.GetPropertyID(folders.config, "ServerConfig")


def InitServer() :

	global serverChat, isonline, isserver

	isonline = True
	isserver = True

	Net.StartWebserver()

	#
	# Server chat property
	#

	serverChat = Property.Create(folders.Chat, "Server", DI.T_GEN_MESSAGE)
	chat = Property.CAccess(serverChat)
	chat.Lock()
	chat.ClientMsgFlags = 0
	chat.ServerMsgFlags = 0
	chat.Muted = 0
	chat.playerpid = 0
	chat.Unlock()

	CreateItemInteract()

	Item.InitItemFilters()


def InitClient() :

	global isonline, isserver

	isonline = False
	isserver = False

	Net.StartWebserver()


def SetOnline(online) :
	global isonline
	isonline = online


def _InitLights() :
	Scene = SGPObject3D.TheScene()

	Light1 = Scene.NewLightObject('sun')
	Light1.Lock()
	Light1.SetVector((0,0,-10),(1,-2,-3))
	Light1.SetColor(0xffffffffL,0xffffffffL,0xffffffffL)
	Light1.SetType(3)
	Light1.SetAtt(1,0,0)
	Light1.SetRTP(1000,0.3,0.5)
	Light1.Switch(1)
	Light1.Unlock()

	Light2 = Scene.NewLightObject('sun2')
	Light2.Lock()
	Light2.SetVector((0,0,-10),(-1,-2,3))
	Light2.SetColor(0xff0f0f0fL,0L,0xff0f0f0fL)
	Light2.SetType(3)
	Light2.SetAtt(1,0,0)
	Light2.SetRTP(1000,0.3,0.5)
	Light2.Switch(1)
	Light2.Unlock()


def Free() :

	global folders

	StopMusic()
	Sound.StopAllSounds()

	#
	# remove all players
	#

	props = MsgSys.GetPropertyList(folders.GameTickers)
	delprops = []
	for pid in props :
		if DI.getFCC(pid) == DI.T_GAMEMAIN : delprops.append(pid)

	for pid in delprops :
		DeleteGameMain(pid)


	#
	# remove remaining properties
	#

	for fid in (
		folders.Shots,
		folders.GameLogic,
		folders.soldierControls,
		folders.shothelper,
		folders.Interact,
		folders.Chat,
		folders.teams
		) :

		for pid in MsgSys.GetPropertyList(fid) : Property.Delete(pid)


def RemoveAllBots() :
	# T_BOTAI are deleted when gamemain is deleted!
	props = MsgSys.GetPropertyList(folders.GameTickers)
	delprops = []
	for pid in props :
		if DI.getFCC(pid) == DI.T_GAMEMAIN :
			gm = Property.CAccess(pid)
			if not IsHumanClientID(gm.clientid) :
				delprops.append(pid)

	for pid in delprops :
		DeleteGameMain(pid)


def Tick(gametime) :

	HandleSounds()


def HandleSounds() :
	global mapsounds

	if mapsounds.frogs == Sound.InvalidSoundID or not Sound.IsPlaying(mapsounds.frogs) :
		#LOG("frogs sound is not playing, restarting")
		#mapsounds.frogs = Sound.Play3D("frogs", 11380.9, 180.5, 11148.4, 0.3)
		pass


def MapBase() :
	x, z, half_edge = currentgamearea.GetCoords()
	y = sgp.HeightAt(x, z) + 0.3
	return Vector3(x, y, z)


def ClearMap() :
	LOG("Common.py ClearMap()...")

	global spawnindex, tankspawnindex, helispawnindex, vehiclespawnindex, lastscoretabletime

	spawnindex = 0
	tankspawnindex = 0
	helispawnindex = 0
	vehiclespawnindex = 0

	lastscoretabletime = 0

	# silence
	StopMapSounds()
	Sound.StopAllSounds()

	if isserver or not isonline :
		# restore default weight constraints in gamemains
		for gmpid in MsgSys.GetPropertyList(folders.GameTickers) :
		    if DI.getFCC(gmpid) == DI.T_GAMEMAIN : 
			gm = Property.CAccess(gmpid)
			gm.Lock()
			gm.allowedWeight = Item.heavyWeight
			gm.Unlock()

		# remove shots
		for pid in MsgSys.GetPropertyList(folders.Shots) :
			# delete rockets and projectiles; NOT instant shots - these are deleted with game mains
			fcc = DI.getFCC(pid)
			if fcc != DI.T_INSTANTSHOT :
				Property.Delete(pid)

		# remove game units + soldier controls
		for pid in MsgSys.GetPropertyList(folders.GameLogic) : Property.Delete(pid)
		for pid in MsgSys.GetPropertyList(folders.soldierControls) : Property.Delete(pid)

		# remove vehicle additional properties
		for pid in MsgSys.GetPropertyList(folders.RigidBody) : Property.Delete(pid)

		# remove remaining ODB items
		LOG("ClearMap: remove remaining ODB items")
		for pid in MsgSys.GetPropertyList(folders.Items) :
			Item.deleteItem(pid)

			# for a client, items might be server-controlled; force deletion
			if MsgSys.PropertyExists(pid) :
				Property.Delete(pid)

		# remove remaining shothelpers
		for pid in MsgSys.GetPropertyList(folders.shothelper) : Property.Delete(pid)

		LOG("ClearMap: remove remaining Commander Tasks")
		for pid in MsgSys.GetPropertyList(folders.GameTickers) :
			fcc = DI.getFCC(pid)
			if fcc == DI.T_COMMANDERTASK :
				Property.Delete(pid)

		# remove waypoints
		for pid in MsgSys.GetPropertyList(folders.waypoints) : Property.Delete(pid)

		# remove targets
		for pid in MsgSys.GetPropertyList(folders.targetManager) : Property.Delete(pid)

		# remove all votes
		for pid in MsgSys.GetPropertyList(folders.votes) : Property.Delete(pid)

		# remove outstanding team cash requests
		for pid in MsgSys.GetPropertyList(folders.teamcashrequests) : Property.Delete(pid)

		# remove transactions (should be none)
		for pid in MsgSys.GetPropertyList(folders.warehouse) : Property.Delete(pid)

		# remove refillstations
		for pid in MsgSys.GetPropertyList(folders.refillstations) : Property.Delete(pid)
		
		# clean up ai
		GameUnitBotAI.Reset()

	# terrain cleanup
	Terrain.ResetTEM()

	LOG("Common.py ClearMap() finished")


# Loads the map named mapname. If create_items is != 0 then the items found in the 
# detail maps will be created.
def LoadMap(mapname, gamearea, create_items = 1) :

	global currentgamearea, currentgamemap

	currentgamemap = mapname
	currentgamearea = gamearea

	_StartMap(create_items)

def OpenMap(mapname) :
	ClearMap()

	Terrain.CloseMap()

	LOG("OpenMap(): '%s'" % mapname)

	Terrain.OpenMap(mapname)



def RestartMap() :
	_StartMap(isserver or not isonline)	# create items only if we are authority


def _StartMap(create_items) :

	global mapsounds

	ClearMap()

	Terrain.CloseMap()

	LOG("_StartMap(): begin loading map '%s'" % currentgamemap)

	Terrain.OpenMap(currentgamemap)

	if currentgamearea :
		CustomTexture.SetCustomTextureMissionData(-1,-1,currentgamearea.z)

		currentgamearea.Prepare(create_items)

	# terrain specific sounds
	mapsounds.amb = Sound.Play2D("Atmo_Ambience1")

	LOG("_StartMap(): finished loading map")


def StopMapSounds() :
	mapsounds.StopAll()


def NewTeam(name, tid, alliance=0, maxmembers=0) :

	serverconfig = Property.CAccess(serverconfigpid)

	pid = Property.Create(folders.teams,name,DI.T_TEAM)
	team = Property.CAccess(pid)
	team.Lock()

	team.id = tid
	team.maxmembers = maxmembers
	team.textcolour = o2ds.COLOR_WHITE
	team.iconcolour = o2ds.TEAMCOLOR_WHITE
	if tid == 1 :
		team.textcolour = o2ds.USER_COLOR3
		team.iconcolour = o2ds.TEAMCOLOR_BLUE
	elif tid == 2 :
		team.textcolour = o2ds.COLOR_RED
		team.iconcolour = o2ds.TEAMCOLOR_RED
	team.score = 0
	team.caps = 0
	team.cash = 0
	if serverconfig :
		team.cash = serverconfig.start_team_amount
	team.avgping = 0
	team.alliance = alliance
	team.commanderId = 0

	team.Unlock()

	Net.AddNetProperty( pid, Net.localClient, Net.reliableOnly, Net.netflagAOISynchPriority)

	return pid


def CreateGameState(gamestate, gamename = "(none)") :

	gspid = Property.Create(folders.GameTickers,"Game State",DI.T_GAMESTATE)
	gs = Property.CAccess(gspid)
	gs.Lock()
	gs.serverconfig = 0
	gs.gamestate = gamestate
	gs.gamestarttime = 0
	gs.gamemodename = gamename
	gs.gamemode_type = GamePlay.gmtOther
	gs.scoretableflags = 0
	gs.Unlock()

	Net.AddNetProperty( gspid, Net.localClient, Net.reliableOnly )

	HaveNewGameState(gspid)

	return gspid


def HaveNewGameState(gspid) :
	global gamestatepid
	gamestatepid = gspid


def CreateGameMain(cid, playername, team=0) :

	name = "Main"
	#ping = 0
	plpid = 0

	# cid == Net.noClient means, this is a bot's game main.
	# cid == Net.localClient means, this is our player's game main in single player mode.

	if cid == Net.localClient or cid == Net.noClient :
		# create T_PLAYER property manually
		plpid = Net.CreatePlayer( cid, playername )
	else :
		# we are server; this is the game main of a connecting client.
		name = "Main_%d" % cid
		#ping = 999
		plpid = Net.PlayerProperty(cid)

	teampid = 0
	if team : teampid = FindTeam(team)

	#acct = Property.CAccess(accountingpid)
	gs = Property.CAccess(gamestatepid)
	serverconfig = Property.CAccess(gs.serverconfig)

	gmpid = Property.Create( folders.GameTickers, name, DI.T_GAMEMAIN )
	gm = Property.CAccess(gmpid)
	gm.Lock()
	gm.score = 0
	gm.cash = serverconfig.start_amount
	gm.kills = 0
	gm.deaths = 0
	gm.clientid = cid
	gm.hasPlayed = 0
	gm.interact = 0
	gm.player = plpid
	gm.spectator = 0
	gm.instantshot = 0
	gm.soldierunit = 0
	gm.tmTargetID = 0
	gm.respawnscheduled = 0
	gm.team = teampid
	gm.commanderMask = 0
	#gm.initial_bodyparts_penalty_given = 0
	#gm.suspendround = 0
	gm.spawn_with_weapons = 2
	gm.spawn_selected_weapon = 0
	gm.allowedWeight = Item.heavyWeight
	gm.respawntimer_active = 0
	gm.respawntimer_seconds = 0
	gm.respawncount = 0
	gm.teamchange_locked = 0
	#gm.hasAddOn = Net.HasAddOn( playername )
#	gm.playerClanTag = Net.playerClanTag
	
	for weaponSlot in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :	
		gm.spawning_weapons[weaponSlot] = GameUnitSoldier.GetWeaponKeyFromEquipment("Minimal", weaponSlot + 1)
	
	
	gm.Unlock()

	Net.AddNetProperty( gmpid, cid, Net.reliableOnly )

	return gmpid


def CreateGameMainAdditionals(gmpid) :

	gm = Property.CAccess(gmpid)
	cid = gm.clientid

	specpid = 0
	ianame = "Interact"
	chatname = "Player"
	shotname = "Instant Shot"
	if IsHumanClientID(cid) :
		ianame = "Interact %d" % cid
		chatname = "Chat %d" % cid
		shotname = "Instant Shot %d" % cid

	#
	# interaction properties
	#
	iapid = Property.Create( folders.Interact, ianame, DI.T_INTERACT )
	ia = Property.CAccess(iapid)
	ia.Lock()
	ia.gamemain = gmpid
	ia.wantScoreTable = 0
	ia.Unlock()

	Net.AddNetProperty( iapid, cid, Net.reliableOnly )

	#
	# chat stuff
	#
	clientchat = 0
	if (not isonline and cid == Net.localClient) or IsHumanClientID(cid) :
		clientchat = Property.Create(folders.Chat, chatname, DI.T_GEN_MESSAGE)
		tmp = Property.CAccess(clientchat)
		tmp.Lock()
		tmp.ClientMsgFlags = 0
		tmp.ServerMsgFlags = 0
		tmp.Muted = 0
		tmp.playerpid = gm.player
		tmp.Unlock()
		Net.AddNetProperty( clientchat, cid, Net.reliableOnly )

	#
	# maintain player property, create item-interact if required
	#
	pl = Property.CAccess(gm.player)
	pl.Lock()
	pl.iteminteract = 0
	if IsHumanClientID(cid) :
		pl.iteminteract = CreateItemInteract(cid)
		pl.netstate = Net.netstateConnecting
	else :
		pl.netstate = Net.netstateLocalConnection
	pl.gamemain = gmpid
	pl.team = gm.team
	pl.chat = clientchat
	pl.Unlock()

	#
	# instant shot property
	#
	shotpid = Property.Create( folders.Shots, shotname, DI.T_INSTANTSHOT )
	shot = Property.CAccess(shotpid)
	shot.Lock()
	shot.owner = 0
	shot.Unlock()
	Net.AddNetProperty( shotpid, cid, Net.reliableOnly, Net.netflagRetainProperty | Net.netflagUpdatesOnly )

	#
	# update game main
	#
	gm = Property.CAccess(gmpid)
	gm.Lock()
	gm.interact = iapid
	gm.spectator = 0
	gm.instantshot = shotpid
	gm.Unlock()


def CreateSpectator(gmpid, pos, option) :
	# switch player to spectator mode.
	# option:
	#   0 : switch to freeflight spectator mode, stay in team
	#   1 : switch to freeflight spectator mode, leave team
	#   2 : switch to teamtracking spectator mode, stay in team
	# For options 0 and 1, pos is the starting position. With option 2, pos is ignored.

	gm = Property.CAccess(gmpid)

	specpid = Property.Create( folders.GameTickers, "Spectator_%d" % gm.clientid, DI.T_SPECTATOR )
	spec = Property.CAccess(specpid)
	spec.Lock()
	spec.player = gm.player
	if option == 2 :
		spec.mode = 1
		spec.trackedplayer = 0
	else :
		LOG("spawning spectator %x opt %d for player %d at (%f,%f,%f)" % (specpid, option, gm.clientid, pos.x, pos.y, pos.z))
		spec.mode = 0
		spec.pos.x = pos.x
		spec.pos.y = pos.y
		spec.pos.z = pos.z
	spec.Unlock()
	if option == 2 :
		# add without unreliable support
		Net.AddNetProperty( specpid, gm.clientid, Net.reliableOnly )
	else :
		# add with unreliable support
		Net.AddNetProperty( specpid, gm.clientid, 1000 )

	pl = Property.CAccess(gm.player)
	pl.Lock()
	if option == 1 : pl.team = 0
	pl.votedplayer = 0
	pl.Unlock()

	gm.Lock()
	gm.spectator = specpid
	gm.team = pl.team
	gm.soldierunit = 0
	gm.tmTargetID = 0
	gm.respawnscheduled = 0
	gm.respawntimer_active = 0
	gm.Unlock()

	return specpid


def CreateItemInteract(cid = Net.noClient) :

	itemiapid = Property.Create( folders.Interact, "Item Interact %d" % cid, DI.T_ITEM_INTERACT )
	ia = Property.CAccess(itemiapid)
	ia.Lock()
	ia.event = -1
	ia.Unlock()

	if IsHumanClientID(cid) :
		Net.AddNetProperty( itemiapid, cid, Net.reliableOnly, Net.netflagAOISynchPriority )

	return itemiapid


def DeleteGameMain(gmpid) :

	gm = Property.CAccess(gmpid)
	GameUnitSoldier.Eject(gm.soldierunit)

	DeleteGameMainAdditionals(gmpid)

	gm = Property.CAccess(gmpid)
	if MsgSys.PropertyExists(gm.soldierunit) :
		Property.Delete(gm.soldierunit)

	Property.Delete(gmpid)

	# remove this property after game main has been removed
	if gm.player and MsgSys.PropertyExists(gm.player) :
		Property.Delete(gm.player)


def DeleteGameMainAdditionals(gmpid) :

	gm = Property.CAccess(gmpid)
	gm.Lock()

	if gm.interact :
		Property.Delete(gm.interact)
	gm.interact = 0

	pl = Property.CAccess(gm.player)
	if pl :
		if pl.iteminteract and MsgSys.PropertyExists(pl.iteminteract) :
			Property.Delete(pl.iteminteract)
		if pl.chat :
			Property.Delete(pl.chat)

	if gm.spectator and MsgSys.PropertyExists(gm.spectator) :
		Property.Delete(gm.spectator)
	gm.spectator = 0

	if gm.instantshot :
		Property.Delete(gm.instantshot)
	gm.instantshot = 0

	gm.Unlock()

	# remove pending terminal transactions
	for pid in MsgSys.GetPropertyList(folders.warehouse) :
		tr = Property.CAccess(pid)
		if tr.GameMainID == gmpid :
			Property.Delete(pid)


def DeleteGameMains() :

	# remove AI first because they share the same folder with game mains
	#plist = MsgSys.GetPropertyList(folders.GameTickers)
	#for pid in plist :
	#	if DI.getFCC(pid) == DI.T_BOTAI : MsgSys.DeleteProperty(pid,1)

	# then remove game mains
	for pid in MsgSys.GetPropertyList(folders.GameTickers) :
		if MsgSys.PropertyExists(pid) :
			if DI.getFCC(pid) == DI.T_GAMEMAIN :
				DeleteGameMain(pid)

	# remove accidentally left-overs
	for pid in MsgSys.GetPropertyList(Net.PlayersFolder()) :
		Property.Delete(pid)

	# remove remaining mappositions by force
	for pid in MsgSys.GetPropertyList(folders.mappositions) :
		Property.Delete(pid)


def AddWaypoint(gmpid, attachtoitem, teampid, wpname = "Waypoint", wptype = GamePlay.wptypeDefault) :

	# attachtoitem can either be:
	# a) item id
	# b) Vector3 instance: position of waypoint

	x, y, z = 0.0, 0.0, 0.0
	if isinstance(attachtoitem, Vector3) :
		x, y, z = attachtoitem.x, attachtoitem.y, attachtoitem.z
		attachtoitem = 0
		LOG("Adding waypoint '%s' to gamemain %x team %x at (%f,%f,%f)" % (wpname, gmpid, teampid, x, y, z))
	else :
		if MsgSys.PropertyExists(attachtoitem) :
			fcc = DI.getFCC(attachtoitem)
			if fcc == DI.T_ITEM :
				x, y, z = Item.GetPosition(attachtoitem)
			elif fcc == DI.T_COMMANDERTASK :
				x, y, z, ok = Cmd.GetTaskPosition(attachtoitem)
				if not ok :
					mb = MapBase()
					x, y, z = mb.x, mb.y, mb.z
		LOG("Adding waypoint '%s' to gamemain %x '%s' team %x attached at %x" % (wpname, gmpid,
			MsgSys.GetPropertyName(gmpid), teampid, attachtoitem))

	gm = Property.CAccess(gmpid)
	wppid = Property.Create(folders.waypoints, "Waypoint_Pl_%d" % gm.clientid, DI.T_WAYPOINT)
	wp = Property.CAccess(wppid)
	wp.Lock()
	wp.position.x, wp.position.y, wp.position.z = x, y, z
	wp.player = gmpid
	wp.team = teampid
	wp.trackingitem = attachtoitem
	wp.name = wpname
	wp.type = wptype
	wp.lastupdatetime = default.CurrentTime()
	wp.Unlock()

	if MsgSys.PropertyExists(attachtoitem) :
		fcc = DI.getFCC(attachtoitem)
		if fcc == DI.T_COMMANDERTASK :
			task = Property.CAccess(attachtoitem)
			task.Lock()
			task.WayPointId = wppid
			task.Unlock()

	Net.AddNetProperty( wppid, Net.localClient, Net.reliableOnly )


def RemoveWaypoint(gmpid, taskpid) :
	# remove waypoints for commander task with taskpid.
	# gmpid may be zero which will delete waypoints for this task from all players.

	for wpid in MsgSys.GetPropertyList(folders.waypoints) :
		wp = Property.CAccess(wpid)
		if wp.trackingitem == taskpid and (not gmpid or wp.player == gmpid) :
			Property.Delete(wpid)


def UpdateWaypoints(olditem, newitem) :

	# Waypoints are tracking items. Call this function if an item has been replaced with a new one.

	for wpid in MsgSys.GetPropertyList(folders.waypoints) :
		wp = Property.CAccess(wpid)
		if wp.trackingitem == olditem :
			wp.Lock()
			wp.trackingitem = newitem
			wp.Unlock()


def RemoveWaypoints(gmpid) :
	props = MsgSys.GetPropertyList(folders.waypoints)
	for pid in props :
		wp = Property.CAccess(pid)
		if wp.player == gmpid :
			Property.Delete(pid)


def CountDeadPlayers(teampid) :

	count = 0

	plist = MsgSys.GetPropertyList(folders.GameTickers)
	for pid in plist :
		if DI.getFCC(pid) != DI.T_GAMEMAIN : continue
		gm = Property.CAccess(pid)
		if gm.team == teampid :
			if gm.soldierunit :
				if GameUnitSoldier.IsDead(gm.soldierunit) :
					count += 1
			else :
				# also count spectators
				count += 1

	return count


def FindTeam(id) :
	props = MsgSys.GetPropertyList(folders.teams)
	for pid in props :
		team = Property.CAccess(pid)
		if team.id == id : return pid
	return 0


def RemoveTeams() :
	# remove team properties
	props = MsgSys.GetPropertyList(folders.teams)
	for pid in props : MsgSys.DeleteProperty(pid,1)


def StartRemoteUnits() :
	plist = MsgSys.GetPropertyList(folders.GameLogic)
	for pid in plist:
		if Net.IsRemoteControlled(pid) :
			GameUnits.StartUnit(pid)

def RespawnVehicle(fcc, desc, pos, rot = (0.0, 0.0, 0.0, 1.0), name = "", goaltype = "", purchaserID = 0, team = 0) :

	global tankspawnindex, helispawnindex, vehiclespawnindex

	vpid = 0

	qx, qy, qz, qw = rot[0], rot[1], rot[2], rot[3]

	if not name : name = desc

	if fcc == DI.T_FLYER :

		helispawnindex += 1
		vpid = GameUnitFlyer.Create(desc, pos.x, pos.y, pos.z, qx, qy, qz, qw, desc, team )
		
		# create goal item if supplied
		if goaltype :
			goalid = Item.createItem(name + "_GoalItem", goaltype, 0.0, 0.0, 0.0, vpid, 0, 0)
			
		Net.AddNetProperty( vpid, Net.localClient, Net.reliableOnly )
		
		LOG("RESPAWN: new flyer %x \"%s\" spawned at (%f,%f,%f)" % (vpid,MsgSys.GetPropertyName(vpid),pos.x,pos.y,pos.z) )

	elif fcc == DI.T_VEHICLE :

		# y is completely ignored! it is computed so the vehicle spawns right above terrain ground.

		vehiclespawnindex += 1
		vpid = GameUnitVehicle.Create(desc, pos.x, pos.y, pos.z, qx, qy, qz, qw, desc, team )

		#rbid=Property.Create(folders.RigidBody,"Vehicle_RB" + str(vehiclespawnindex),DI.T_RIGIDBODY)
		#tmp=Property.CAccess(rbid)
		#tmp.Lock()
		#tmp.SOID=vpid
		#tmp.Unlock()

		#rbctrlid=Property.Create(folders.RigidBody,"Vehicle_RBCTRL" + str(vehiclespawnindex),DI.T_RIGIDBODY_CTRL)
		#tmp=Property.CAccess(rbctrlid)
		#tmp.Lock()
		#tmp.SOID=vpid
		#tmp.Unlock()

		# create goal item if supplied
		if goaltype :
			goalid = Item.createItem(name + "_GoalItem", goaltype, 0.0, 0.0, 0.0, vpid, 0, 0)


		#Net.AddNetProperty( rbid, Net.localClient, Net.reliableOnly )
		#Net.AddNetProperty( rbctrlid, Net.localClient, Net.reliableOnly )
		Net.AddNetProperty( vpid, Net.localClient, Net.reliableOnly )

#		name = "DefaultCannon"
#		it0 = Item.createItem("DefaultCannon", name, 0, 0, 0, 0, Item.eGameUnit, 0)
#		Item.SetOwner(it0, vpid)

#		so = Property.CAccess(vpid)
#		so.Lock()
#		so.ItemID[0] = it0
#		so.Unlock()

		

        LOG("RESPAWN: new vehi %x \"%s\" spawned at (%f,%f,%f)" % (vpid,MsgSys.GetPropertyName(vpid),pos.x,pos.y,pos.z) )
		
	# LockForPurchaser from Vehicle works for vehicles AND flyers
        if vpid != 0 and purchaserID != 0 :
            GameUnitVehicle.LockForPurchaser(vpid, purchaserID)
		
	return vpid


def RespawnPlayer(gmpid, pos, roty, equipment = "", goaltype = "", delay = 0, forceYPos = 0) :
	# this is called when a player is to be respawned
	# roty = orientation in degrees: [0,360)

	global spawnindex, playercount

	gm = Property.CAccess(gmpid)
	cid = gm.clientid

	spawnindex += 1

	name = "Soldier"
	if cid == Net.localClient :
		# a client spawns a soldier, single player mode
		name = "Soldier_%d" % playercount
	elif cid == Net.noClient :
		# a client spawns a bot soldier, single player mode
		name = "Bot_Soldier_%d" % playercount
	else :
		# multiplayer
		name = "Pl_%d_S_%d" % (cid, playercount)
	playercount += 1

	# this must be done in order to have the new soldier spawn for his player
	Net.SetAOICenter(cid, pos.x, pos.y, pos.z)

	spid = GameUnitSoldier.Create('Soldier', pos.x, pos.y, pos.z, roty*math.pi/180.0, name, 0, delay, forceYPos)
	LOG("RESPAWN: client %ld, soldier spawning as %x (prev %x) at (%f,%f,%f) equipment '%s'" % (cid, spid,
		gm.soldierunit, pos.x, pos.y, pos.z, equipment))

	# create goal item if supplied
	if goaltype :
		goalid = Item.createItem(name + "_GoalItem", goaltype, 0.0, 0.0, 0.0, spid, 0, 0)
	
	# equip soldier before being announced to network:
	# either equip him with given equipment description, or return him his gear from last game round

	defaultequipment = "Minimal"
	if not equipment :
		#LOG("if !equipment")
		#if gm.hasPlayed:
			#LOG("hasPlayed")
			for i in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :
				weaponkey = gm.spawning_weapons[i]
				objectname = MsgSys.GetPropertyName(weaponkey)
				if objectname :
					Item.createItem(objectname + "_nextround", objectname, 0.0, 0.0, 0.0, spid, 0, 1)
		#else:
		#	LOG("hasNotPlayed")
		#	GameUnitSoldier.EquipSoldier(spid, defaultequipment)

	if equipment and equipment != "none" :
		GameUnitSoldier.EquipSoldier(spid, equipment)

	so = Property.CAccess(spid)

	Net.AddNetProperty( so.SoldierCtrlID, cid, 125 )
	Net.AddNetProperty( so.ShotHelperID, cid, Net.reliableOnly )
	Net.AddNetProperty( spid, cid, Net.reliableOnly )
	
	#
	# update game main from player
	#

	if gm.spectator :
		Property.Delete(gm.spectator)

	gm.Lock()
	gm.soldierunit = spid
	gm.tmTargetID = 0
	gm.spectator = 0
	gm.respawnscheduled = 0
	gm.respawncount += 1
	gm.spawn_with_weapons = 2
	
	# add default equipment to player
	for weaponSlot in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :	
		gm.spawning_weapons[weaponSlot] = GameUnitSoldier.GetWeaponKeyFromEquipment("Minimal", weaponSlot + 1)
	
	gm.respawntimer_active = 0
	gm.hasPlayed = 1
	gm.Unlock()

	# set weapon-mode to 3, he will draw a rifle if any, otherwise a pistol
	GameUnitSoldier.SetWeaponMode( spid, gm.spawn_selected_weapon )

	return spid


def AddBot(desc, botname, x, y, z, groupName, team=0, rotY=0, goaltype = "", dress="bloss-nich-nackich", equip="Bot_Guard", botType = "Soldier", items = () ) :

	global spawnindex, botcount

	propname = "Bot_Soldier" + str(botcount)

	if isserver :
		gmpid = CreateGameMain(Net.localClient, botname,team)
	else:
		gmpid = CreateGameMain(Net.noClient, botname,team)

	CreateGameMainAdditionals(gmpid)

	spawnindex += 1

	spid = GameUnitSoldier.Create(desc, x, y, z, rotY, propname, 1, 0 )

	# create goal item if supplied
	if goaltype :
		goalid = Item.createItem(desc + "_GoalItem", goaltype, 0.0, 0.0, 0.0, spid, 0, 0)

	botcount += 1

	if isserver :
		GameUnitSoldier.DressSoldier( spid, dress )
		GameUnitSoldier.EquipSoldier( spid, equip )
		# extra items on top of the equipment set (King Of The Hill bot loadouts)
		for item in items :
			try :
				Item.createItem(propname + "_" + item, item, 0.0, 0.0, 0.0, spid, 0, 1)
			except Exception, e :
				LOG("AddBot: item '%s' for '%s' raised %s" % (item, botname, e))

	so = Property.CAccess(spid)
	Net.AddNetProperty( so.SoldierCtrlID, Net.localClient, 125 )
	Net.AddNetProperty( so.ShotHelperID, Net.localClient, Net.reliableOnly )
	Net.AddNetProperty( spid, Net.localClient, Net.reliableOnly )

	gm = Property.CAccess(gmpid)
	gm.Lock()
	gm.soldierunit = spid
	gm.tmTargetID = 0
	gm.respawnscheduled = 0
	gm.Unlock()

	botid = GameUnitBotAI.Create( botType, propname, gmpid, groupName );
	return gmpid


def IsHumanClientID(cid) :
	return cid != Net.localClient and cid != Net.noClient


def SetNetState(cid, state) :
	pl = Property.CAccess(Net.PlayerProperty(cid))
	pl.Lock()
	pl.netstate = state
	pl.Unlock()


def _DisplayPlayers(players, ownplayer, gridview) :

	gridview.Clear()

	#
	# sort players by kills
	#

	scores = dict()
	for pid in players :
		pl = Property.CAccess(pid)
		score = 0
		gm = Property.CAccess(pl.gamemain)
		if gm :
			#score = gm.kills
			score = gm.score
			
		scores[pid] = score

	unsortedscores = scores.values()
	sortedscores = unsortedscores[:]
	sortedscores.sort()
	sortedscores.reverse()
	mains = scores.keys()
	sortedmains = list()

	for sc in sortedscores :
		ind = unsortedscores.index(sc)
		sortedmains.append(mains[ind])
		unsortedscores.pop(ind)
		mains.pop(ind)

	#
	# print players
	#

	owngm = Property.CAccess(ownplayer)

	for row, pid in enumerate(sortedmains) :

		pl = Property.CAccess(pid)
		# 26 Apr 2004 \pat: Added safety check because of occasional WCHECK
		if not pl:	continue

		clanname = ""
#		if gm.playerClanTag :
#			clanname = gm.playerClanTag + " "
			
		usingname = ""
		playername = GfxChars.cellstyle + clanname + pl.name
		kills = 0
		deaths = 0
		xscore = 0
		cash = 0
		playerflag = " "


		if pl.gamemain :
			gm = Property.CAccess(pl.gamemain)

			# 26 Apr 2004 \pat: Added safety check because of occasional WCHECK
			if gm:			
				kills = gm.kills
				deaths = gm.deaths
				cash = gm.cash
				xscore = gm.score

				if gm.soldierunit :
					# only the own team may see vehicle status
					if gm.team == owngm.team :
						controlledunit = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
						if gm.team and not gm.spectator and controlledunit :
							usingname = GameUnitVehicle.GetGameName(controlledunit)
#				elif gm.suspendround :
#					usingname = "suspended"
				elif gm.spectator :
					usingname = "spectator"
				else :
					usingname = "not playing"

				tm = Property.CAccess(gm.team)
				if tm :
					# playername colour
					if tm.textcolour > 0 :
						playername = GfxChars.cellstyle + "^%1X" % tm.textcolour + clanname + pl.name

					# display commander icon for own team
					if GamePlay.IsCommander(pl.gamemain) and owngm and owngm.team == gm.team :
						playername = "|cmds|^1%04%^?" + playername


				if usingname :
					playername = playername + " (" + usingname + ") "

#                                if gm.hasAddOn :
#                                        playername = playername + " |task|%10%"

				if GameUnitSoldier.CurrentGoalItem(gm.soldierunit) :
					playerflag = "+"

		ping = str(pl.ping)
		if pl.netstate == Net.netstateConnecting :
			ping = "(connect)"
		elif pl.netstate == Net.netstateInitializing :
			ping = "(init)"


		gridview.AddRow(pid)
		gridview.SetItemText(pid, 0, GfxChars.cellstyle + str(kills))
		gridview.SetItemText(pid, 1, GfxChars.cellstyle + str(deaths))
		gridview.SetItemText(pid, 2, GfxChars.cellstyle + str(xscore))
		gridview.SetItemText(pid, 3, GfxChars.cellstyle + str(cash))
		gridview.SetItemText(pid, 4, playername)
		gridview.SetItemText(pid, 5, GfxChars.cellstyle + ping)


def ScoreTable(gametime, ownplayer, flags = 0) :

	global lastscoretabletime, scoretablewindows

	#tabstate = Controller.KeyTest(0)
	if 0 : # tabstate <> 0 :
		# key down or up

		gm = Property.CAccess(gamemain)
		ia = Property.CAccess(gm.interact)
		ia.Lock()
		if tabstate > 0 :
			# request ping updates for all clients
			ia.wantScoreTable = 1
		else :
			# stop requesting
			ia.wantScoreTable = 0
		ia.Unlock()


	gs = Property.CAccess(gamestatepid)

	if not o2ds.Is2DWindowVisible(scoretablename) :
		if gs.gamestate == GamePlay.gamestateStandby :
			
			o2ds.Show2DWindow(scoretablename, "true")
		else :
			return


	refreshrate = 1000
	if gs.scoretableflags & scoretableflags.fastRefreshRate :
		refreshrate = 250

	# refresh scoretable window contents once per second
	if gametime - lastscoretabletime < refreshrate : return

	lastscoretabletime = gametime

	serverconfig = Property.CAccess(gs.serverconfig)

	if not scoretablewindows :
		scoretablewindows = ScoreTableWindows()
	sname = unicode(serverconfig.servername, "latin-1").encode("utf-8")
	scoretablewindows.title.SetUniText( "^1|font|%s\n|pal1|%s - %s" % (sname, gs.gamemap_mapname, _(gs.gamemodename)))

	allplayers = MsgSys.GetPropertyList(folders.players)

	#
	# display current votes if there are any
	#

	votes = MsgSys.GetPropertyList(folders.votes)
	if False :
	#if votes :
		out = ""
		for vpid in votes :

			vote = Property.CAccess(vpid)
			if vote.vote_state == Net.votestateRunning :

				timeleft = serverconfig.vote_timeout - (gametime - vote.starttime) // 1000
				if timeleft < 0 : timeleft = 0
				time_mm = timeleft // 60
				time_ss = timeleft % 60

				if vote.team :
					#
					# this is a team vote and can only be seen by its team members.
					# collect all voices of all players in this team
					#
					#votevoices = {}
					numvoices = 0
					for plpid in allplayers :
						pl = Property.CAccess(plpid)
						if pl.team == vote.team :
					#		if not votevoices.has_key(plpid) :
					#			votevoices[plpid] = 0
							if pl.votedplayer :
								numvoices += 1
					#			if votevoices.has_key(pl.votedplayer) :
					#				votevoices[pl.votedplayer] += 1
					#			else :
					#				votevoices[pl.votedplayer] = 1

					out += _("ElectionVote") % { "desc" : vote.desc, "numvotes" : numvoices,
						"mm" : time_mm, "ss" : time_ss } + "\n"
					#for plpid in votevoices.keys() :
					#	pl = Property.CAccess(plpid)
					#	out += "  %s: %d\n" % (pl.name, votevoices[plpid])
				else :
					#
					# this vote is a global vote and not related to a team
					#
					out += _("VoteYesNo") % { "desc" : vote.desc, "yes" : vote.votes_yes,
						"no" : vote.votes_no, "mm" : time_mm, "ss" : time_ss } + "\n"

		out += "\n"
		#scoretablewindows.votetext.SetUniText(out)
	else :
		#scoretablewindows.votetext.SetUniText(_("NoVoteInProgress"))
		pass

	#
	# display teams
	#

	teams = MsgSys.GetPropertyList(folders.teams)
	tlen = len(teams)

	if tlen == 0 :

		#out = _("ScoreTablePlayers2") % len(allplayers)
		#scoretablewindows.teamtext.SetUniText(out)

		if len(allplayers) :
			_DisplayPlayers(allplayers, ownplayer, scoretablewindows.singletable)

		if not scoretablewindows.noteamframe.Visible() :
			scoretablewindows.noteamframe.Show()
			scoretablewindows.lteamframe.Hide()
			scoretablewindows.rteamframe.Hide()
			for frame in scoretablewindows.t3frames : frame.Hide()

	else :

		threeteams = FindTeam(3) != 0 # 3-team game modes (King Of The Hill)

		if threeteams :
			if not scoretablewindows.t3frames[0].Visible() :
				scoretablewindows.noteamframe.Hide()
				scoretablewindows.lteamframe.Hide()
				scoretablewindows.rteamframe.Hide()
				for frame in scoretablewindows.t3frames : frame.Show()

		else :
			if scoretablewindows.t3frames[0].Visible() :
				for frame in scoretablewindows.t3frames : frame.Hide()
				scoretablewindows.lteamframe.Show()
				scoretablewindows.rteamframe.Show()

			if scoretablewindows.noteamframe.Visible() :
				scoretablewindows.noteamframe.Hide()
				scoretablewindows.lteamframe.Show()
				scoretablewindows.rteamframe.Show()

		teammembers = { 0:[] }
		for tpid in teams :
			teammembers[tpid] = []

		#
		# sort players by team
		#

		for plpid in allplayers :
			pl = Property.CAccess(plpid)
			# add human players only (exclude bots)
			#if not isonline or pl.netstate != Net.netstateLocalConnection :
			teammembers[pl.team].append(plpid)

		#
		# print teams
		#

		teamtitlehandles = { 1 : scoretablewindows.lteamtitle, 2 : scoretablewindows.rteamtitle }
		teamtablehandles = { 1 : scoretablewindows.ltable, 2 : scoretablewindows.rtable }
		if threeteams :
			teamtitlehandles = scoretablewindows.t3titles
			teamtablehandles = scoretablewindows.t3tables

		for tid, titlehandle in teamtitlehandles.items() :
			tpid = FindTeam(tid)
			team = Property.CAccess(tpid)

			if team :

				players = teammembers[tpid]

				scorestring = ""
				capsstring = ""
				teamcolour = ""
				winnerloser = ""

				if gs.scoretableflags & scoretableflags.showTeamScore :
					scorestring = _("Score") + ":%-4d" % team.score
				if gs.scoretableflags & scoretableflags.showTeamCaps :
					capsstring = _("Captures") + ":%-4d" % team.caps
				if team.id > 0 : teamcolour = "^%1X" % team.textcolour

				if gs.gamestate == GamePlay.gamestateStandby :
					winnerloser = " - "
					if team.winner_loser :
						winnerloser += _("Scoretable.Winner")
					else :
						winnerloser += _("Scoretable.Loser")

				out = "%s%s^?%s\n%s:%d \t%s \t%s\t\t%s:%-6d\n" % (
					teamcolour, MsgSys.GetPropertyName(tpid), winnerloser,
					_("ScoreTablePlayers"), len(players), scorestring, capsstring, _("Cash"),
					team.cash)

				titlehandle.SetUniText(out)

				_DisplayPlayers(players, ownplayer, teamtablehandles[tid])

		#
		# print spectators
		#
		#players = teammembers[0]
		#if len(players) :
		#	_DisplayPlayers(players, ownplayer)

		#
		# highlight own player
		#
		for tid in (1, 2, 3) :
			if teamtablehandles.has_key(tid) :
				row = teamtablehandles[tid].FindItemByUserData(ownplayer)
				if row != o2ds.INVALIDINDEX :
					teamtablehandles[tid].SelectItem(row)
					break


def Score(fromplayer, toplayer) :

	if DI.getFCC(toplayer) != DI.T_GAMEMAIN : return

	fromgm = Property.CAccess(fromplayer)
	togm = Property.CAccess(toplayer)
	if not fromgm or not togm : return

	fromteam = Property.CAccess(fromgm.team)

	points = 1

	if fromplayer == toplayer :
		# suicide
		points = -1
	else :
		toteam = Property.CAccess(togm.team)
		if fromteam and toteam and fromteam.alliance == toteam.alliance :
			# teamkill
			points = -1

	PlayerScore(fromplayer, points)


def GetTopScores() :
	return highestfrags, highestteamscore


def ComputeTeamScore(teampid) :

	if not teampid : return

	tm = Property.CAccess(teampid)
	tm.Lock()

	tm.score = 0

	props = MsgSys.GetPropertyList(folders.GameTickers)
	for gmpid in props :
		if DI.getFCC(gmpid) != DI.T_GAMEMAIN : continue
		gm = Property.CAccess(gmpid)
		if gm.team == teampid :
			tm.score += gm.score

	tm.Unlock(Net.netprioLow)


def PlayerScore(gmpid, points) :

	global highestfrags, highestteamscore

	gm = Property.CAccess(gmpid)
	gm.Lock()
	gm.score += points
	highestfrags = max(gm.score, highestfrags)
	gm.Unlock()

	if gm.team :
		tm = Property.CAccess(gm.team)
		tm.Lock()
		tm.score += points
		highestteamscore = max(tm.score, highestteamscore)
		tm.Unlock()

##
## Special formatter for sending messages to be formatted & localized on client
##
## First parameter is stringtable index
## Second paramter is expression that evaluates to arguments
##
## see consolefilter.py
##
def LocalizedMessageFormat( stringTableIndex, parameterString = "" ):
	try:	return "[fmt]~~%s~~%s" % ( stringTableIndex, parameterString )
	except:	return stringTableIndex

def SendTeamMessage(msg, teampid, messagetype = msgtypeSystem) :
	# send a message to a team

	for pid in MsgSys.GetPropertyList(folders.players) :
		pl = Property.CAccess(pid)
		if pl.team == teampid :
			SendMessage(pl.gamemain, msg, "", messagetype)
			break


def SendGlobalMessage(msg, messagetype = msgtypeSystem) :
	# send global system message to all clients
	# this is NOT a server chat message! (see admin.py/ChatPage() for details on how to send server chat messages)

	chat = Property.CAccess(serverChat)
	chat.Lock()
	chat.message_from_player = 0
	chat.message_to_player = 0
	chat.Data = msg
	chat.ClientMsgFlags = 2	# CHAT_CLIENTFLAGS_ORIGINATING
	chat.ServerMsgFlags = 1	# CHAT_SERVERFLAGS_FROM_SERVER
	if messagetype == msgtypeChat :
		pass
	elif messagetype == msgtypeSystem :
		chat.ServerMsgFlags |= 2 # CHAT_SERVERFLAGS_SYSTEM_MESSAGE
	elif messagetype == msgtypeKill :
		chat.ServerMsgFlags |= 4 # CHAT_SERVERFLAGS_KILL_MESSAGE
	chat.Unlock(Net.netprioLow)


def SendMessage(gmpid, msg = "", sndname = "", messagetype = msgtypeSystem) :

	gm = Property.CAccess(gmpid)
	if gm :
		if sndname :
			ia = Property.CAccess(gm.interact)
			if ia :
				ia.Lock()
				ia.soundname = sndname
				ia.soundtrigger += 1
				ia.Unlock(Net.netprioLow)

		if msg :
			pl = Property.CAccess(gm.player)
			if pl :
				chat = Property.CAccess(pl.chat)
				if chat :
					chat.Lock()
					chat.message_from_player = 0
					chat.message_to_player = 0
					chat.Data = msg
					chat.ClientMsgFlags = 0 # omitting CHAT_CLIENTFLAGS_ORIGINATING
					chat.ServerMsgFlags = 1	# CHAT_SERVERFLAGS_FROM_SERVER
					if messagetype == msgtypeChat :
						pass
					elif messagetype == msgtypeSystem :
						chat.ServerMsgFlags |= 2 # CHAT_SERVERFLAGS_SYSTEM_MESSAGE
					elif messagetype == msgtypeKill :
						chat.ServerMsgFlags |= 4 # CHAT_SERVERFLAGS_KILL_MESSAGE
					chat.Unlock(Net.netprioLow)


def SendTeamSound(sndname, teampid) :

	# use a teampid of 0 to send to all clients
	# don't send anything if sndname is empty

	if sndname :
		for pid in MsgSys.GetPropertyList(folders.GameTickers) :
			fcc = DI.getFCC(pid)
			if fcc == DI.T_GAMEMAIN :
				gm = Property.CAccess(pid)
				if IsHumanClientID(gm.clientid) and (not teampid or gm.team == teampid) :
					ia = Property.CAccess(gm.interact)
					ia.Lock()
					ia.soundname = sndname
					ia.soundtrigger += 1
					ia.Unlock(Net.netprioLow)


def PlayMusic(musicname) :

	global musicid

	StopMusic(0.0)
	musicid = Sound.Play2D(musicname)


def IsMusicPlaying() :
	return musicid != Sound.InvalidSoundID


def StopMusic(fade_duration = 4.0) :
	# fade music which is automatically stopped when duration has passed

	global musicid

	if musicid != Sound.InvalidSoundID :
		if fade_duration == 0.0 :
			Sound.Stop(musicid)
		else :
			Sound.FadeOut(musicid, fade_duration)
		musicid = Sound.InvalidSoundID


def AddCash(gmpid, amount, teamtoo = True) :
	GamePlay.AddCash(gmpid, amount, int(teamtoo))
	
def AddScore(gmpid, amount) :
	GamePlay.AddScore(gmpid, amount)


def GetDaytime() :
	wpid = TerrainRenderer.GetWeatherProperty()
	w = Property.CAccess(wpid)
	return w.iDateHour, w.iDateMinute, w.iDateSecond, w.StateA


def SetDaytime(hh, mm = 0, ss = 0, weather = -1) :
	wpid = TerrainRenderer.GetWeatherProperty()
	w = Property.CAccess(wpid)
	w.Lock()
	w.iDateHour = hh
	w.iDateMinute = mm
	w.iDateSecond = ss
	if weather >= 0 :
		w.StateA = weather
		w.StateB = weather
	w.Unlock()


def GetGameName(odbkey) :
	# Get displayable name for item or vehicle

	gamename = MsgSys.GetPropertyName(odbkey)
	key = ODB.OpenSubKey(odbkey, "Item")
	if key :
		name = ODB.QueryValue(key, "sGameName")
		LOG("get gamename mark 2 %x '%s'" % (key, name))
		if name :
			gamename = name
	else :
		key = ODB.OpenSubKey(odbkey, "Vehicle")
		if key :
			name = ODB.QueryValue(key, "sGameName")
			if name :
				gamename = name
	return gamename


def LoadMapCycle() :
	try :
		f = file(default.CreatePathName(mapcyclefilename), "r")
		mode = f.readline()
		preset = f.readline()
		fmaps = f.readlines()
		f.close()

		if fmaps and fmaps != "" :
			maps = [ m.strip() for m in fmaps ] # strip newlines
			# With 33940 we introduced player number dependent map cycles, with 33950 we reconfigured it
			# so there is no additional flag saved if this feature is turned on insead the server simply
			# saves the player limits for map categories
			# Here we check if the mapcycle contains the old flag for the function and ignore it
			# only needed to make 33940 mapcycle files fully compatible with 33950 servers
			if maps[0] == "True" or maps[0] == "False" :
                                maps.pop(0)
			default.LOG("mapcycle loaded, %d maps:" % len(maps))
			for m in maps :
				default.LOG("  %s" % m)
                else :
                        default.LOG("mapcycle not loaded, reason: no maps in mapcycle defined")
			maps = []
			mode = ""
			preset = ""
                        
	except IOError, err :
		# cannot load file
		default.LOG("mapcycle not loaded, reason: %s" % err)
		maps = []
		mode = ""
		preset = ""
	return maps, mode.strip(), preset.strip()


def SaveMapCycle(maps, mode = "", preset = "") :
	# add newlines because writelines() does not add them automatically
        if maps and maps != "" :
                wmaps = [ m + "\n" for m in maps ]
                try :
                        f = file(default.CreatePathName(mapcyclefilename), "w")
                        f.writelines(mode +"\n")
                        f.writelines(preset +"\n")
                        f.writelines(wmaps)
                        f.close()
                        default.LOG("mapcycle saved, %d maps:" % len(maps))
                        for m in maps : default.LOG("  %s" % m)
                except IOError, err :
                        default.LOG("mapcycle not saved, reason: %s" % err)
        else :
                try :
                        default.LOG("empty mapcycle saved, reason: no maps found")
                        f = file(default.CreatePathName(mapcyclefilename), "w")
                        f.close()
                except IOError, err :
                        default.LOG("mapcycle not saved, reason: %s" % err)
