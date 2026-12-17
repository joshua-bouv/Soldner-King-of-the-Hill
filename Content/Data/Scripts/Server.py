#---------------------------------------------------------------------------------------------------------
# Python modules
#---------------------------------------------------------------------------------------------------------
import xml.dom.minidom, time, os.path
import math, sys, types, traceback, urllib, ConfigParser, random



#---------------------------------------------------------------------------------------------------------
# Game engine API modules
#---------------------------------------------------------------------------------------------------------
import default, console
from default import *
import DI
import MsgSys
from MsgSys import *
import Net, rsc, Item
import TerrainRenderer, Terrain
import GameUnitSoldier, GameUnits, GamePlay, Cmd
import CustomTexture
import ScenarioManager
from rsc import GetString as _
import consolefilter





#---------------------------------------------------------------------------------------------------------
# Our own Py script modules
#---------------------------------------------------------------------------------------------------------
import SGPObject3D, Camera, Controller, Property, Common, KillMessages, Items, GenericItemEventHandler, GameModes
from GameModes.MapLoader import GameMap, GameMapPresets, GameMapPreset, GameMapModePreset, Init as MapLoader_Init
import admin, rcon
import gui

import AdvancedServerConfig
from AdvancedServerConfig import AdvancedServerInit, LoadAdvancedConfig, advanced_serverconfig




#
# Rank server stuff (support modules)
#
import RankedServerStats

#
# Import Python Plugin DLL
#
import pyRankSrv










#---------------------------------------------------------------------------------------------------------
# Classes
#---------------------------------------------------------------------------------------------------------

class DeadPlayer :
	def __init__(self) :
		self.pid = 0
		self.removetime = 0






#---------------------------------------------------------------------------------------------------------
# Globals
#---------------------------------------------------------------------------------------------------------

CheatCheckDelay = 0
CheatCheckItems = []
gamestatepid = 0
Scene = None
serverconfigpid = MsgSys.GetPropertyID(MsgSys.GetFolderID("\\Config"), "ServerConfig")
accountingpid = MsgSys.GetPropertyID(MsgSys.GetFolderID("\\Config"), "Accounting")
scoringpid = MsgSys.GetPropertyID(MsgSys.GetFolderID("\\Config"), "Scoring")
startupterminal = 0 # item pid of startup terminal (the one where player can equip self at team screen)
connectedToPortal = False	# See end of StartMap()

# dictionary: mapping clientids to game main property ids
cid2gm = {}

# list of dead soldiers, not assigned to any game main
deadplayers = []

currentgamemode = None
currentmapname = ""
lastpingtime = 0
standbytime = 0
gamestate = GamePlay.gamestateStandby
accountingpid = 0
maprestart_scheduled = False
maprestart_schedule_time = 0
maprestart_withmapcycle = False
mapcycle = []
mapcycle_index = 0 # index of _next_ map to load
mapcycle_mode = None
mapcycle_preset = None




#---------------------------------------------------------------------------------------------------------
# Functions start here
#---------------------------------------------------------------------------------------------------------

def OnQuitApp():
    """Called when user presses escape..."""
    console.Exec( "!quit" )

def Init(Name) :
	global Scene, gamestatepid, gamestate, accountingpid, mapcycle, mapcycle_index, mapcycle_mode, mapcycle_preset, shuffleweatherstates

	console.SetFilter( consolefilter.Filter )
	consolefilter.AllowSmilies = False
	console.Output( _( "Console.Welcome" ) )


	#--------------------------------------------------------
	# Enable Terrain Cache memory usage logging
	#--------------------------------------------------------
	console.Exec("!set config.telm 1")

	Scene = SGPObject3D.TheScene()
	sgproot = MsgSys.GetFolderID("\\Scenegraph")

	GenericItemEventHandler.Init()
	Common.Init()
	Controller.Init()

	Camera.Create(sgproot, "The_cam")
	Camera.SetCameraMode(1)


	#--------------------------------------------------------
	# TerrainGame plugin depends on scene light properties
	#--------------------------------------------------------
	Scene.NewPlugin("TerrainGame")


	#--------------------------------------------------------
	# These plug-ins depend on TerrainGame
	#--------------------------------------------------------
	Scene.NewPlugin("ColObjects")
	Scene.NewPlugin("GameUnitsPlugIn")
	Scene.NewPlugin("Scenario")
	CustomTexture.ScenarioPlugInLoaded()


	#--------------------------------------------------------
	# Find our own module and feed into rcon script
	#--------------------------------------------------------
	mname = globals()["__name__"] # this is the name of this script without the ".py" extension
	m = sys.modules.get(mname)
	rcon.SetMainModule(m)
	admin.SetMainModule(m)


	#--------------------------------------------------------
	# Prepare maploader
	#--------------------------------------------------------
	MapLoader_Init()


	#--------------------------------------------------------
	# find accounting property
	#--------------------------------------------------------
	accountingpid = MsgSys.GetPropertyID(MsgSys.GetFolderID("\\Config"), "Accounting")


	#--------------------------------------------------------
	# initialize server
	#--------------------------------------------------------
	AdvancedServerConfig.LoadServerConfig(serverconfigpid)
	Net.StartServer()


	gamestatepid = Common.CreateGameState(GamePlay.gamestateStandby)
	gs = Property.CAccess(gamestatepid)
	gamestate = gs.gamestate


	#--------------------------------------------------------
	# Initialize server and load advanced configs
	#--------------------------------------------------------
	AdvancedServerConfig.AdvancedServerInit(serverconfigpid)
	AdvancedServerConfig.LoadAdvancedConfig(serverconfigpid)
	Common.InitServer()


	#--------------------------------------------------------
	# Initialize Ranked-Server-System
	#--------------------------------------------------------
	RankedServerStats.Init()



	#--------------------------------------------------------
	# Get map-cycle from save file
	#--------------------------------------------------------
	mapcycle, mapcycle_mode, mapcycle_preset = Common.LoadMapCycle()

	LOG("Server Init done")

	#--------------------------------------------------------
	# Start map and gamemode.
	# Load first map from mapcycle if present.
	#--------------------------------------------------------
	NextRound(0, True, True)









#---------------------------------------------------------------------------------------------------------
# Start a "next" round (or simply the first)
#---------------------------------------------------------------------------------------------------------

def NextRound(gametime, force_maprestart, obey_mapcycle) :

	global mapcycle_index, mapcycle_mode, mapcycle_preset, mapcycle

	preset   = None
	gamemode = None

	if obey_mapcycle :
		preset   = mapcycle_preset
		gamemode = mapcycle_mode

	serverconfig = Property.CAccess(serverconfigpid)
	newmap = True
	if not force_maprestart and currentgamemode and currentgamemode.playingrounds :
		currentgamemode.currentround += 1
		if not serverconfig.roundlimit or currentgamemode.currentround < serverconfig.roundlimit :
			newmap = False	# <- start next round on the same map
			LOG("-------------- starting round %d -------------------" % currentgamemode.currentround)

	mapname = None
	if newmap :
		# Fetch name of next map to be started.
		# Mapcycle overrides if desired.
		if obey_mapcycle and mapcycle :
                        # Perform mapcycle
                	if mapcycle_index >= len(mapcycle) : mapcycle_index = 0
                        mapname = mapcycle[mapcycle_index]
                        default.LOG("mapcycle: picking %s at %d" % (mapname, mapcycle_index))
     			mapcycle_index += 1
		else :
			# Use map given in server config (bypass mapcycle).
			mapname = serverconfig.gamemap

	res = StartMap(gametime, mapname, gamemode, preset, (mapcycle and obey_mapcycle))

	if mapcycle :
		# Skip erraneous maps until one complete cycle has been done.
		numfallbacks = len(mapcycle) - 1
		while not res and numfallbacks > 0 :
			# jump to next map
			if mapcycle_index >= len(mapcycle) : mapcycle_index = 0
			mapname = mapcycle[mapcycle_index]
			default.LOG("mapcycle fallback: picking %s at %d" % (mapname, mapcycle_index))
			mapcycle_index += 1
			numfallbacks -= 1
			res = StartMap(gametime, mapname, gamemode, preset, True)

                if not res :
                        # None of the maps in the cycle could be started
                        # Attempt to load the next map ignoring the player limit restriction.
      			if mapcycle_index >= len(mapcycle) : mapcycle_index = 0
      			mapname = mapcycle[mapcycle_index]
                        default.LOG("mapcycle fallback without size restriction: picking %s at %d" % (mapname, mapcycle_index))
                        mapcycle_index += 1
                        res = StartMap(gametime, mapname, gamemode, preset, False)		

	if not res :
		# Either the map from server config failed to load, or the entire mapcycle failed.
		# Hard-coded fallback map is: Riverside.
                if not res :
        		res = StartMap(gametime, "Siberia_mp_02_p", "Deathmatch")
		if not res :
			console.Exec("!quit")









#---------------------------------------------------------------------------------------------------------
# Start a "next" round (or simply the first)
#---------------------------------------------------------------------------------------------------------

def StartMap(gametime, mapname, gamemode = None, preset = None, consider_player_limits = False) :

	# an empty mapname means, keep current detailmaps but restart game round

	global deadplayers, gamestate, startupterminal, connectedToPortal, currentmapname
	global maprestart_scheduled, advanced_serverconfig

	LOG("----------------------------------- MAP RESTART -------------------------------------")

	maprestart_scheduled = False

	deadplayers = []

	gamemap = None
	mappid = 0
	if mapname :
		gamemap = GameMap(mapname)
		if not gamemap.valid :
			return False


	#
	#	lock server config
	#
	serverconfig = Property.CAccess(serverconfigpid)
	serverconfig.Lock()



	#--------------------------------------------------------
	# Refresh Ranked-Server-System connection
	#--------------------------------------------------------
	RankedServerStats.RefreshConnection()


	#
	#	set new game mode
	#
	if gamemode :
		serverconfig.gamemode = gamemode


	#
	#	read map preset
	#
	if preset :
		gmps = GameMapPresets( mapname )

		if gamemode == "FL" :
			gmmp = gmps.getMode( preset, "Conquest" )
		else :
			gmmp = gmps.getMode( preset, gamemode )

		if gmmp :
			gmmp.toServerConfig( serverconfig )


	serverconfig.Unlock()


	#
	#	check whether mode is allowed for map
	#
	if gamemap.isModeExcluded( serverconfig.gamemode ) :
		return False


        #
        # check whether the number of players is sufficient for this map
        #
        if consider_player_limits :
                num_players = len(cid2gm)
                mapcategory = ""
               	if gamemap.modeinfos.has_key(serverconfig.gamemode) :
                        mapcategory = gamemap.modeinfos[serverconfig.gamemode].size_category

                if mapcategory == "small" :
                        if num_players > advanced_serverconfig["small_upper"] :
                                return False
                elif mapcategory == "medium" :
                        if num_players < advanced_serverconfig["medium_lower"] or num_players > advanced_serverconfig["medium_upper"] :
                                return False
                elif mapcategory == "large" :
                        if num_players < advanced_serverconfig["large_lower"] or num_players > advanced_serverconfig["large_upper"] :
                                return False
                elif mapcategory == "extralarge" :
                        if num_players < advanced_serverconfig["xlarge_lower"] :
                                return False


	#
	# set gamestate to maprestart
	#

	gs = Property.CAccess(gamestatepid)
	gs.Lock()

	gs.serverconfig = serverconfigpid
	gs.gamestate = GamePlay.gamestateMapRestart
	gs.gamestate_trigger += 1

	if gamemap :
		gs.gamemap_mapresource = mapname
		gs.gamemap_mapname = gamemap.name
		gs.gamemap_maptitle = gamemap.maptitle
		gs.gamemap_mapfile = gamemap.mapfile
		gs.gamemap_gamearea_x = gamemap.gamearea_x
		gs.gamemap_gamearea_z = gamemap.gamearea_z
		gs.gamemap_gamearea_half_edge = gamemap.gamearea_half_edge
		gs.gamemap_desc_strid = gamemap.desc_strid
		gs.gamemap_picfilename = gamemap.picfilename
	else :
		gs.gamestate = GamePlay.gamestateRoundRestart

	gs.Unlock()


	#
	# make all players spectators; detach players from soldiers or vehicles
	#

	acct = Property.CAccess(accountingpid)

	for tid in MsgSys.GetPropertyList(Common.folders.warehouse) :
		trans = Property.CAccess(tid) 
		if trans :  
			if trans.GameMainID : 
				gm = Property.CAccess(trans.GameMainID) 
				gm.Lock() 
				for i in range(GameUnitSoldier.SPAWNWEAPONCOUNT) : 
					gm.spawning_weapons[i] = 0 
					gm.spawn_selected_weapon = 0 
					gm.Unlock() 
					
	# modes with keepcash keep players' cash while the same mode carries on to the next map
	keepcash = getattr(currentgamemode, "keepcash", 0) and currentgamemode.modename == serverconfig.gamemode

	for cid in cid2gm.keys() :

		gmpid = cid2gm[cid]
		gm = Property.CAccess(gmpid)

		#
		# reset player property
		#

		pl = Property.CAccess(gm.player)
		if pl :
			pl.Lock()
			pl.team = 0
			pl.Unlock()

		#
		# reset gamemain property
		#

		if gm.commanderMask :
			# deactivate commander mode before soldier is deleted
			gm.Lock()
			gm.commanderMask = 0
			gm.Unlock()

		gm = Property.CAccess(gmpid)
		gm.Lock()
		gm.team = 0
#		gm.suspendround = 0
		gm.spawn_with_weapons = 0
		gm.respawntimer_active = 0
		gm.respawntimer_seconds = 0
		gm.respawncount = 0
		gm.teamchange_locked = 0

		isDead = 1
		if gm.spectator :
			#MsgSys.DeleteProperty(gm.spectator)
			#gm.spectator = 0
			gm.hasPlayed = 0

		if gm.soldierunit and not gm.spectator :
			#MsgSys.DeleteProperty(gm.soldierunit)
			#gm.soldierunit = 0
			gm.hasPlayed = 1
			isDead = 0
			LOG("gm has solderunit")

		if gamemap :
			# reset money if a new map is started (not while a mode that keeps cash carries on)
			if not keepcash :
				gm.cash = serverconfig.start_amount
			gm.score = 0
			gm.kills = 0
			gm.deaths = 0
			#gm.initial_bodyparts_penalty_given = 0
							
		#if serverconfig.teamkill_suspend == 1:
		#	if Net.GetTeamKills(cid) :
		#		# sit out the next round if there were teamkills
		#		gm.suspendround = 1

		# remember player's gear in order to equip him on next round			

		#if gm.soldierunit and not GameUnitSoldier.IsDead(gm.soldierunit) and gm.hasPlayed :
		if gm.hasPlayed and not isDead and gm.soldierunit and currentgamemode.spawnonce:
			gm.spawn_with_weapons = 1
			for i in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :
				LOG("for %d in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :" % i)

				# do not re-equip soldier with commanderkit
				if i == 4 :
					itempid = GameUnitSoldier.GetWeaponItem(gm.soldierunit, i + 1)
					type, subtype = Item.GetType(itempid)
					if type == "CommanderKit" :
						LOG("commander kit - dropped")
						gm.spawning_weapons[i] = 0
						continue

				# remember all other weapons
				gm.spawning_weapons[i] = GameUnitSoldier.GetWeaponODBKey(gm.soldierunit, i + 1)
				LOG("player %x remembering soldier weapon %d is %x '%s'" %
					(gmpid, i, gm.spawning_weapons[i], MsgSys.GetPropertyName(gm.spawning_weapons[i])))
		else :
			gm.spawn_with_weapons = 0
			for weaponSlot in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :	
				gm.spawning_weapons[weaponSlot] = GameUnitSoldier.GetWeaponKeyFromEquipment("Minimal", weaponSlot + 1)

		gm.hasPlayed = 0
		
		if gm.spectator :
			MsgSys.DeleteProperty(gm.spectator)
			gm.spectator = 0

		# store soldier unit id and reset it in property
		prevSoldier = gm.soldierunit
		gm.soldierunit = 0

		gm.Unlock()

		# don't destroy soldier during lock of GameMain !!!
		if prevSoldier != 0 :
			MsgSys.DeleteProperty(prevSoldier)
			isDead = 0
		
		Common.RemoveWaypoints(gmpid)

		Net.ClearTeamKills(cid)
		Common.SetNetState(cid, Net.netstateInitializing)

	# this is transmitted to all clients
	Common.RemoveAllBots()

	#
	# prepare clients for round restart
	#

	#
	# reset teams
	#

	if gamemap :
		Common.RemoveTeams()
	else :
		for tpid in MsgSys.GetPropertyList(Common.folders.teams) :
			team = Property.CAccess(tpid)
			team.Lock()
			team.commanderId = 0
			team.Unlock()

	#
	# every client performs the last step from synch procedure
	#

	for cid in cid2gm.keys() :
		if Common.IsHumanClientID(cid) :
			Net.ReSynchClient(cid)

	#
	# init new game mode and load map
	#

	if gamemap :
		# start new detail maps

		# setup new game mode
		NewGameMode(serverconfig.gamemode)
		currentgamemode.cashkept = keepcash

		# update serverconfig if wrong gamemode is detected!
		if currentgamemode.modename != serverconfig.gamemode :
			serverconfig = Property.CAccess(serverconfigpid)
			serverconfig.Lock()
			serverconfig.gamemode = currentgamemode.modename
			serverconfig.Unlock()

		# load new detailmap and create items
		res = currentgamemode.LoadMap(gamemap)
		if res :
			# map failed; fall back to Deathmatch mode - this mode MUST succeed!

			msg = "Failed to load map '%(mapname)s' and game mode '%(modename)s', reason: %(reason)s. Falling back to Deathmatch." % \
				{ "mapname" : gamemap.name, "modename" : currentgamemode.modename, "reason" : res }
			LOG_WARN(msg)
			admin.SetStatusMessage(msg)

			NewGameMode("Deathmatch")

			serverconfig = Property.CAccess(serverconfigpid)
			serverconfig.Lock()
			serverconfig.gamemode = currentgamemode.modename
			serverconfig.Unlock()

			currentgamemode.ConfigureForMap(gamemap)

		currentgamemode.CreateTeams()

	else :
		# restart detail maps

		Common.RestartMap()

	#
	# Albert 20091227, moved behind loading of game map to get weather settings also
	# every client performs the last step from synch procedure
	#

	#for cid in cid2gm.keys() :
	#	if Common.IsHumanClientID(cid) :
	#		Net.ReSynchClient(cid)


	#
	# advance weather time (not at startup)
	#
	if gametime != 0 :
                hh, mm, ss, w = Common.GetDaytime()
                timeinc = serverconfig.round_time_change
                # use night time increase when we are playing at night
                if hh >= 20 or hh < 7 :
                        timeinc = advanced_serverconfig["advancemins_night"]
                LOG("time skips %d minutes" % timeinc)
                mm += timeinc % 60
                hh += mm // 60 + timeinc // 60
                mm %= 60
                hh %= 24
        	
              	if advanced_serverconfig["bshuffleweather"] :
                        weatherStates = AdvancedServerConfig.GetShuffleWStates()
                        loops = 0
                        w = random.randint(0, 10)
                        while CheckWeatherExcludes(w, weatherStates) and loops < 30 :
                                loops += 1
                                w = random.randint(0, 10)
                
                Common.SetDaytime(hh, mm, ss, w)
                

	#
	# reset targets, spawn vehicles/items/bots. Vehicles are specified in MapLoader.py.
	#

	currentgamemode.StartNextRound()

	# create startup terminal; do not change item name, this is what the client is looking for
	startupterminal = Item.createItem("Startup Terminal", "Terminal_Startup", 0.0, 0.0, 0.0, 0, 0, 0)

	#
	# display some debugging information
	#

	#for cid in cid2gm.keys() :
	#	if Common.IsHumanClientID(cid) :
	#		# this will only print to logfile
	#		Net.DisplayAOI(cid)

	#
	# Initialize game state:
	# Setting the game state to "gamestateRunning" will be sent to all clients. They will fall back to
	# synch phase "clock". After their clocks are in synch, their AOI will be synched.
	# Finally, they will rejoin the game.
	#

	gamestate = GamePlay.gamestateWaiting
	if cid2gm :
		gamestate = GamePlay.gamestateRunning

	gs = Property.CAccess(gamestatepid)
	gs.Lock()
	gs.gamestate = gamestate
	gs.gamestate_trigger += 1
	gs.gamestarttime = gametime
	gs.gamemodename = currentgamemode.localized_modename
	gs.gamemodedesc = currentgamemode.localized_modedesc
	gs.scoretableflags = currentgamemode.scoretableflags
	gs.gamemode_type = currentgamemode.gamemodetype
	gs.Unlock()

	#
	# Update portal status (not strictly necessary every time, but can optimize this later)
	# First time is signal to connect to portal
	#
	Net.PortalStartMap( connectedToPortal )
	connectedToPortal = True



	global CheatCheckItems

	#--------------------------------------------------------------------------
	# Enumerate terminals
	#--------------------------------------------------------------------------
	CheatCheckItems = []
	allitems = MsgSys.GetPropertyList(Common.folders.Items)
	for ipid in allitems :
		itemtype, itemsubtype = Item.GetType(ipid)

		#--------------------------------------------------------------------------
		# Check if it's a terminal here
		#--------------------------------------------------------------------------
		if itemtype == "terminal" :
						
			itemname = MsgSys.GetPropertyName(ipid)

			#--------------------------------------------------------------------------
			# ...but exclude the Bunker-Terminals (staring with "B_...") !
			#--------------------------------------------------------------------------
			if itemname[0:2] != "B_" :

				#--------------------------------------------------------------------------
				# Get basic infos about the item, like position and rotation
				#--------------------------------------------------------------------------
				CheatCheckItems.append(ipid)


	#
	# Add "round start" event
	#
	RankedServerStats.WriteEvent(26, default.CurrentTime(), 0, 0)
	return True

#--------------------------------------------------------------------------
# Determine whether the specified weather setting is for random weather cycle
#--------------------------------------------------------------------------
def CheckWeatherExcludes(w, weatherStates) :
        isexcluded = True
        for p in weatherStates :
                if w == p :
                        isexcluded = False
                        break

        return isexcluded                        
			

def NewGameMode(newmodename) :

	global currentgamemode

	modes = GameModes.ListGameModes()
	LOG("have %d game modes:" % len(modes.keys()))
	for m in modes.keys() : LOG("  %s" % m)

	if not modes.has_key(newmodename) :
		LOG_WARN("NewGameMode: cannot find game mode \"%s\", falling back to DM" % newmodename)
		newmodename = "Deathmatch"

	currentgamemode = modes[newmodename]
	currentgamemode.currentround = 0
	currentgamemode.cid2gm = cid2gm # so the new gamemode has a reference to a list of all players

	KillMessages.SetGameMode(currentgamemode)

	LOG("--------------------------- GAME START, MODE %s --------------------------" % currentgamemode.modename)
	#LOG("NEW GAME: gametype %s timelimit %d fraglimit %d teammode %d" % (gamemode,timelimit,fraglimit,teammode))







def MapRestart(obey_mapcycle = False) :
	# This function is called by the console command "!restart" (from webinterface).
	# It is also called by several other Py scripts.
	# Ignore mapcycle by default.

	global maprestart_scheduled, maprestart_schedule_time, maprestart_withmapcycle

	LOG("manually scheduling new map start")

	Common.SendGlobalMessage( Common.LocalizedMessageFormat( "Net.ServerRestart" ) )

	maprestart_scheduled = True
	maprestart_schedule_time = default.CurrentTime()
	maprestart_withmapcycle = obey_mapcycle






def CheckMapRestart(gametime) :
	if maprestart_scheduled and gametime - maprestart_schedule_time > 1000 :
		if gamestate != GamePlay.gamestateStandby :
			SaveRoundStats()
			NextRound(default.CurrentTime(), True, maprestart_withmapcycle)
			return True

	return False







def Run(gametime,ticks) :
	# this is called every render tick
	Scene.Iterate()






def GameLogicExecuted( gametime ):
	# this is reliably called every logic tick (16 times per second)
	pass






def GameTick(gametime) :
	# this is called every logic tick (16 times per second)
	# NB: Not called when game is not running

	global standbytime, gamestate


	#--------------------------------------------------------------------------------------
	# Flush dead bodies on battlefield
	#--------------------------------------------------------------------------------------
	FlushDeadBodies(gametime)

	#--------------------------------------------------------------------------------------
	# Handle running/idlestate for servers where no players are connected
	#--------------------------------------------------------------------------------------
	if gamestate == GamePlay.gamestateStandby :
		# standby mode
		if gametime - standbytime >= 8000 :
			NextRound(gametime, False, True)

	elif gamestate == GamePlay.gamestateWaiting :
		# we are waiting for the first player to join

		if CheckMapRestart(gametime) : return

	elif gamestate == GamePlay.gamestateRunning :
		# we are ingame

		if CheckMapRestart(gametime) : return

		# check for goals only if game is running, not when in standby mode

		how = currentgamemode.MapGoalsAchieved(gametime)

		if how :
			# switch to standby mode

			standbytime = gametime
			gamestate = GamePlay.gamestateStandby

			# determine winner team

			wteamid = currentgamemode.WinnerTeam(how)
			wteampid = Common.FindTeam(wteamid)

			# transmit winner/loser status (for client scoretables display)

			for tpid in MsgSys.GetPropertyList(Common.folders.teams) :
				team = Property.CAccess(tpid)
				team.Lock()
				if tpid == wteampid :
					team.winner_loser = 1
				else :
					team.winner_loser = 0
				team.Unlock()

			# distribute money

			acct = Property.CAccess(accountingpid)
			for gmpid in cid2gm.values() :
				gm = Property.CAccess(gmpid)
				if gm.team :
					if gm.team == wteampid :
						Common.AddCash(gmpid, acct.round_won)
					elif currentgamemode.spawnonce :
						Common.AddCash(gmpid, acct.round_won / 2)
				if currentgamemode.spawnonce and gm.soldierunit :
					if GamePlay.IsCommander(gmpid) :
						# player is commander
						Common.AddCash(gmpid, acct.commander_survived)
					else :
						Common.AddCash(gmpid, acct.round_survived)

			# the new game state is transfered to all clients. they will all go into standby mode.

			gs = Property.CAccess(gamestatepid)
			gs.Lock()
			gs.gamestate = gamestate
			gs.gamestate_trigger += 1
			gs.winnerteam = wteamid
			gs.Unlock()

			SaveRoundStats()

			LOG("GAMETICK: game round finished by goal %d, entering standby mode" % how)
			LOG("----------------------------------- GAME FINISHED -------------------------------------")
			return

		currentgamemode.Tick(gametime)

		CheckForRespawn(gametime)






def FlushDeadBodies(gametime) :
	# remove dead bodies after timeout

	global deadplayers

	removethese = []

	for dp in deadplayers :
		if gametime >= dp.removetime :
			removethese.append(dp)

	for dp in removethese :
		Property.Delete(dp.pid)
		deadplayers.remove(dp)






def CheckForRespawn(gametime) :

	# check for players to respawn: check respawn timers

	for gmpid in cid2gm.values() :
		gm = Property.CAccess(gmpid)
		if gm.respawnscheduled :
			if gametime - gm.respawntime >= 0 :
				# 2724: Set spectator mode in roundbased games to chat!
				if currentgamemode.spawnonce :
					currentgamemode.SpawnSpectator(gmpid, False)
					
					# Send suspend 2 next round message
					ia = Property.CAccess(gm.interact)
					ia.Lock()
					ia.textmessage = GamePlay.msgWaitUntilNextRound
					ia.Unlock()
					
					return

				# reset amount of cash when less than startup amount (not in a mode that keeps cash)
				serverconfig = Property.CAccess(serverconfigpid)
				gm.Lock()
				if not getattr(currentgamemode, "keepcash", 0) :
					gm.cash = max(gm.cash, serverconfig.start_amount) # set minimum cash on respawn
				gm.respawnscheduled = 0
				gm.soldierunit = 0
				gm.Unlock()

				# spawn player or spectator, or bring up player's teamscreen

				# activate respawn timer
				if serverconfig.respawntimer_start >= 0 :
					gm.Lock()
					gm.respawntimer_active = 1
					gm.respawntimer_starttime = gametime
					gm.respawntimer_seconds += serverconfig.respawntimer_increment
					# respawn timer is set to a maximum of twice the start amount
					gm.respawntimer_seconds = min(serverconfig.respawntimer_start, gm.respawntimer_seconds)
					gm.Unlock()

					# make client show the team screen
					ia = Property.CAccess(gm.interact)
					ia.Lock()
					ia.showteamscreen_trigger += 1
					ia.Unlock()
		else :
			# do not set respawn time if player is spectator, i.e. not in any team

			if gm.soldierunit and (gm.team or not gm.spectator) :
				if GameUnitSoldier.DeathFinished(gm.soldierunit) :
					serverconfig = Property.CAccess(serverconfigpid)
					gm.Lock()
					gm.respawntime = gametime + serverconfig.player_respawn_time * 1000
					gm.respawnscheduled = 1
					gm.Unlock()
				else :
					#LOG("RESPAWN: soldier %x is not dead yet" % gm.soldierunit)
					pass







def OnSynchStep(cid,step) :
	# When a client has connected, this function is called repeatedly during synch phase "resources".
	# The first call will have the step variable set to 0. Subsequent calls will have step values
	# set to the previous call's return value. Return -1 to receive no more steps.

	# Synch phase value is 10.

	nextstep = -1

	if step == 0 :
		# synchronize all known folder ids

		folders = Common.folders.GetFolders()
		for fid in folders :
			LOG("synching folder id %x" % fid)
			Net.SynchFolderID( fid, cid )

		nextstep = 10

	elif step == 10 :
		#plpid = Net.PlayerProperty(cid)
		#Net.AddNetProperty( plpid, cid, Net.reliableOnly )

		nextstep = 20

	elif step == 20 :
		Net.SynchFolderContents(Common.folders.objects, cid)
		nextstep = 25

	elif step == 25 :
		Net.SynchFolderContents(Common.folders.textures, cid)
		nextstep = 30

	elif step == 30 :
		SynchGameMains(cid)

	return nextstep







def SynchGameMains(cid) :

	global cid2gm, gamestate

	#
	# set gamestate to "running" if this is the first player to join
	#

	if not cid2gm and gamestate == GamePlay.gamestateWaiting :
		gamestate = GamePlay.gamestateRunning
		gs = Property.CAccess(gamestatepid)
		gs.Lock()
		gs.gamestate = gamestate
		gs.gamestate_trigger += 1
		gs.gamestarttime = default.CurrentTime()
		gs.Unlock()

	#
	# create game main for the new client
	#

	plpid = Net.PlayerProperty(cid)
	pl = Property.CAccess(plpid)
	gmpid = Common.CreateGameMain(cid, pl.name)
	cid2gm[cid] = gmpid

	Common.CreateGameMainAdditionals(gmpid)

	currentgamemode.CreateWaypoints(gmpid)
	
	# update portal, new player is here...
	Net.PortalUpdateStatus()

	#
	# Add data to rank-server-file
	#
	RankedServerStats.WriteEvent(20, default.CurrentTime(), gmpid, 0)








def OnSynchAOI(cid) :
	# This is called after OnSynchStep(), after clock synch and before AOI is synchronized.
	# Synch phase value is 30.

	# set the client's net state to "init"
	Common.SetNetState(cid, Net.netstateInitializing)









def OnGameStart(cid) :
	# This is called when the client tells us it is ready.
	# Synch phase value is 100.

	currentgamemode.SpawnSpectator(cid2gm[cid], 1)

	# refresh these properties because they were not deleted in AOI but changed during round restart.
	#Net.SendFullUpdate(gamestatepid, cid)
	#for pid in MsgSys.GetPropertyList(Common.folders.teams) :
	#	Net.SendFullUpdate(pid, cid)

	# mark client being ingame
	Common.SetNetState(cid, Net.netstateIngame)









def OnJoinTeam(cid, newteam, preferredgoal) :
	# this is called when a player should join the new team.
	# newteam == -1 means, join spectators.
	# newteam == 0 means, join DM game (no teams present).
	# newteam >0 means, this is the new team's id.
	global advanced_serverconfig

	gmpid = cid2gm[cid]
	gm = Property.CAccess(gmpid)
	
	# be a spectator if either:j
	# - this is explicity wanted, e.g. the "spectator" console command, or
	# - spawn-once is enabled (ie one spawn per round), and the player is switching from a previous team
	# - player is suspended due to teamkills (do not spawn)

	serverconfig = Property.CAccess(serverconfigpid)
	gs = Property.CAccess(gamestatepid)

	oldteampid = gm.team

	# verify respawn timer
	if gm.respawntimer_active and serverconfig.respawntimer_start >= 0 :
		elapsed = (default.CurrentTime() - gm.respawntimer_starttime) / 1000
		timeout = serverconfig.respawntimer_start + gm.respawntimer_seconds
		if elapsed < timeout :
			# respawn too early - do nothing. (hacked client?)
			return


	#
	# Show a join message
	#
	elif not gm.respawntimer_active :
		# Show Rank-Status message
		if len(advanced_serverconfig["rankserver_loginname"]) > 0 and len(advanced_serverconfig["rankserver_loginpassword"]) > 0 :
			Common.SendMessage(gmpid, "^1Info: This server is configured to produce ranking data (see: ranks.soldnersecretwars.de)")

		# Show join message
		if len(advanced_serverconfig["admsg_server_join"]) :
			Common.SendMessage(gmpid, advanced_serverconfig["admsg_server_join"])


	#
	# Kick players exists twice on server
	#
	KickDuplicateClientNames(cid)



	# verify teamchange timer (only in team-based gamemodes, excluding Deathmatch)
	if newteam > 0 and gm.teamchange_locked :
		tm = Property.CAccess(oldteampid)
		if tm and tm.id != newteam : # player is intending to change to another team; pass if he stays in same team
			elapsed = (default.CurrentTime() - gm.teamchange_time) / 1000
			if elapsed < serverconfig.teamchange_disable_time :
				# do not respawn if teamchange timer is active
				return

	#
	# respawn action starts here
	#

	if newteam < 0 :
		#
		# be spectator (if not already spectating)
		#

		# spawn-once modes: no spectating allowed
		# (disable this block to enable tracking camera!)
		if currentgamemode.spawnonce :
			ia = Property.CAccess(gm.interact)
			ia.Lock()
			ia.textmessage = GamePlay.msgCannotSpectateSpawnOnce
			ia.message_trigger += 1
			ia.Unlock()
			return

		# moved out of lock scope, because radio item clear commander mask in game main and lock/unlock game main also
		if gm.soldierunit :
			GameUnitSoldier.Kill(gm.soldierunit)

		# this player is not commander any more
		GamePlay.ResignCommander(gmpid)

		gm = Property.CAccess(gmpid)
		gm.Lock()
		#gm.score = 0
		gm.respawnscheduled = 0
		oldspec = gm.spectator
		gm.spectator = 0
		gm.Unlock()

		if oldspec : Property.Delete(oldspec)
		Common.RemoveWaypoints(gmpid)

		if currentgamemode.spawnonce :
			# spawn-once modes: switch to teamtracking camera mode
			# (enable this line to enable tracking camera!)
			#currentgamemode.SpawnSpectator(gmpid, 2)
			pass
		else :
			# otherwise: set player to freeflight spectator mode
   		    currentgamemode.SpawnSpectator(gmpid, 1)


#	elif gm.suspendround or \
#	   (currentgamemode.spawnonce and (default.CurrentTime() - gs.gamestarttime > serverconfig.spawnonce_allow_time * 1000)) :
	elif (currentgamemode.spawnonce and (default.CurrentTime() - gs.gamestarttime > serverconfig.spawnonce_allow_time * 1000)) :
		#
		# notify client why he cannot join
		#

		ia = Property.CAccess(gm.interact)
		ia.Lock()
		ia.textmessage = GamePlay.msgCannotSpawnTimeoutPassed
		ia.message_trigger += 1
		ia.Unlock()

	else :
		#
		# remove spectator, insert new team
		#

		newteampid = Common.FindTeam(newteam)
		if currentgamemode.spawnonce and newteampid == oldteampid :
			# player wants to play in same team again? this is not allowed in spawnonce-modes!
			ia = Property.CAccess(gm.interact)
			ia.Lock()
			ia.textmessage = GamePlay.msgNotAllowedInCurrentGame
			ia.message_trigger += 1
			ia.Unlock()
			return

		if gm.spectator :
			Property.Delete(gm.spectator)

		# moved out of lock scope, because radio item clear commander mask in game main and lock/unlock game main also
		if gm.soldierunit :
			GameUnitSoldier.Kill(gm.soldierunit)
			OnPlayerDeath_GameMain(gmpid)

		# lose commander status when changing teams
		if newteam > 0 and newteampid != oldteampid :
			GamePlay.ResignCommander(gmpid)

		# write new team
		pl = Property.CAccess(gm.player)
		pl.Lock()
		pl.votedplayer = 0
		if newteam > 0 :
			pl.team = newteampid
		else : # newteam == 0
			# join no team, e.g. in deathmatch mode
			pl.team = 0
		pl.Unlock()

		# have a copy of team property id in gamemain property
		gm = Property.CAccess(gmpid)
		gm.Lock()
		#gm.score = 0
		gm.respawnscheduled = 0
		gm.spectator = 0

		# changing into same team is like a suicide; increase death count
		# this is True whether gm.team is 0 or a valid team property id !
		# (in Deathmatch there are no teams; teampid is always zero)
		if gm.soldierunit and newteampid == oldteampid :
			gm.deaths += 1

		gm.soldierunit = 0
		gm.team = pl.team
		gm.Unlock()

		# remove previous waypoints
		Common.RemoveWaypoints(gmpid)

		res = currentgamemode.RespawnPlayer(gmpid, preferredgoal)
		if res :
			# respawn successful!

			# lock teamchange if player has joined the other team
			if newteam > 0 and newteampid != oldteampid :
				gm = Property.CAccess(gmpid)
				gm.Lock()
				gm.teamchange_locked = 1
				gm.teamchange_time = default.CurrentTime()
				gm.Unlock()

			# have waypoints for this player
			currentgamemode.CreateWaypoints(gmpid)
		else :
			ia = Property.CAccess(gm.interact)
			ia.Lock()
			ia.textmessage = GamePlay.msgCannotSpawnForAnyReason
			ia.message_trigger += 1
			ia.Unlock()


	# recalculate teamscore of previous team

	if oldteampid :
		Common.ComputeTeamScore(oldteampid)

  
def JoinSpecTrackingMode(cid, newteam, preferredgoal) :
      	gmpid = cid2gm[cid]
	gm = Property.CAccess(gmpid)
	if not gm : return
	if gm.soldierunit :
        	GameUnitSoldier.Kill(gm.soldierunit)

	gm.Lock()
	gm.respawnscheduled = 0
	oldspec = gm.spectator
	gm.spectator = 0
	gm.Unlock()

	if oldspec : Property.Delete(oldspec)
	Common.RemoveWaypoints(gmpid)

	currentgamemode.SpawnSpectator(gmpid, 2)






def OnPlayerDeath_GameMain(gmpid) :
	# Additional helper function:
	# When player changes teams, his soldier is killed. In this case, this function is not called
	# because by the soldier's death, his gamemain is unknown.
	# This function is called upon regular death though.

	gm = Property.CAccess(gmpid)
	if not gm : return

	# turn off commander mode, retain commander status
	gm.Lock()
	gm.commanderMask = 0
	gm.spawn_selected_weapon = 0
	gm.hasPlayed = 0
	gm.Unlock()

	# remove commander tasks
	if Common.IsHumanClientID(gm.clientid) :
		if GamePlay.IsCommander(gmpid) :
			# delete commander tasks
			GamePlay.DeleteCommanderTasks(gmpid)
		else :
			# delete all tasks belonging to this player
			for taskpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
				fcc = DI.getFCC(taskpid)
				if fcc == DI.T_COMMANDERTASK :
					task = Property.CAccess(taskpid)
					if task and task.OwnerGMId == gmpid :
						Property.Delete(taskpid)









def OnPlayerDeath(soldierpid, gametime) :
	# this is called when a soldier dies; take care of the dead body

	global deadplayers

	gmpid = GameUnitSoldier.GetGameMain(soldierpid)

	isbot = False
	so = Property.CAccess(soldierpid)
	if so and so.BotID :
		isbot = True

	#
	# do not remove corpses from hostage bots
	#
	if isbot :
		goalid = GameUnits.GetGoalItem(soldierpid)
		if goalid :
			itemtype, itemsubtype = Item.GetType(goalid)
			if itemsubtype == "soldier" :
				return

	# add soldier to list of bodies to remove
	ds = DeadPlayer()
	ds.pid = soldierpid
	ds.removetime = gametime + 30000
	deadplayers.append(ds)

	# notify current game mode
	# (gmpid is zero if player has changed teams)
	if gmpid :
		# do more death actions depending on gamemain property
		OnPlayerDeath_GameMain(gmpid)

		# call game mode hook (this is NOT called when a player changes teams)
		currentgamemode.OnPlayerDeath(gmpid)









def SwitchTrackedPlayer(gmpid) :
	# in tracking camera mode, switch to next alive player

	owngm = Property.CAccess(gmpid)
	spec = Property.CAccess(owngm.spectator)
	if not spec or spec.mode != 1 : return

	players = list(MsgSys.GetPropertyList(Common.folders.players))

	#
	# find currently tracked player
	#

	index = -1
	if spec.trackedplayer :
		try :
			index = players.index(spec.trackedplayer)
		except :
			index = -1

	#
	# find next player to be tracked
	#

	for r in range(len(players)) :
		index += 1
		if index >= len(players) : index = 0
		plpid = players[index]
		pl = Property.CAccess(plpid)
		if gmpid != pl.gamemain and owngm.team == pl.team :
			gm = Property.CAccess(pl.gamemain)
			if gm and gm.soldierunit and not GameUnitSoldier.IsDead(gm.soldierunit) :
				# we have found our candidate
				spec.Lock()
				spec.trackedplayer = plpid
				spec.Unlock()
				break







def AddMobileSpawnpoint(vehiclepid, teamid) :
	currentgamemode.AddMobileSpawnpoint(vehiclepid, teamid)







def RemoveMobileSpawnpoint(vehiclepid, displaymsg) :
	currentgamemode.RemoveMobileSpawnpoint(vehiclepid, displaymsg)







def OnNewCommanderTask(taskpid) :
	# this is called when a new commander task is assigned: add new waypoint for this task

	# create waypoint for the assigned player
	task = Property.CAccess(taskpid)
	Common.AddWaypoint(task.OwnerGMId, taskpid, 0, MsgSys.GetPropertyName(taskpid), GamePlay.wptypeCommanderTask)







def OnRespawnVehicle(pid, desc) :
	# this is called when a new vehicle has to be spawned.

	currentgamemode.RespawnVehicle(pid)







def OnTouchGoalItem(gmpid, item, gametime) :
	currentgamemode.OnTouchGoalItem(gmpid, item, gametime)








def OnDropGoalItem(gmpid, itempid, gametime) :
	currentgamemode.OnDropGoalItem(gmpid, itempid, gametime)








def SaveRoundStats() :
	# save round statistics in XML format. scoretable information (teams, score, kills, deaths, names, ...)

	#
	# Add "round finished" event
	#
	RankedServerStats.WriteEvent(27, default.CurrentTime(), 0, 0)

	gs = Property.CAccess(gamestatepid)
	serverconfig = Property.CAccess(serverconfigpid)
	if not serverconfig.roundstats : return

	#
	# create document
	#
	di = xml.dom.minidom.getDOMImplementation(None)
	doc = di.createDocument(None, "xml", None)

	#
	# game information
	#
	gamenode = doc.createElement("game")
	doc.documentElement.appendChild(gamenode)
	gamenode.setAttribute("servername", serverconfig.servername)
	gamenode.setAttribute("map", gs.gamemap_mapname)
	gamenode.setAttribute("gamemode", currentgamemode.modename)
	gamenode.setAttribute("roundtime", str((default.CurrentTime() - gs.gamestarttime) / 1000))

	#
	# teams
	#
	for team in currentgamemode.teams :
		tm = Property.CAccess(team.pid)
		teamnode = doc.createElement("team")
		gamenode.appendChild(teamnode)
		teamnode.setAttribute("name", team.name)
		teamnode.setAttribute("id", str(team.tid))
		teamnode.setAttribute("score", str(tm.score))
		teamnode.setAttribute("caps", str(tm.caps))
		teamnode.setAttribute("cash", str(tm.cash))

		#
		# players in this team
		#
		for gmpid in cid2gm.values() :
			gm = Property.CAccess(gmpid)
			if gm.team == team.pid :
				pnode = doc.createElement("player")
				teamnode.appendChild(pnode)
				pl = Property.CAccess(gm.player)
				pnode.setAttribute("name", pl.name)
				pnode.setAttribute("score", str(tm.score))
				pnode.setAttribute("kills", str(gm.kills))
				pnode.setAttribute("deaths", str(gm.deaths))
				pnode.setAttribute("cash", str(gm.cash))
				if tm.commanderId == gmpid :
					pnode.setAttribute("commander", "yes")

	#
	# players not in any team
	#
	for gmpid in cid2gm.values() :
		gm = Property.CAccess(gmpid)
		if not gm.team :
			pnode = doc.createElement("player")
			gamenode.appendChild(pnode)
			pl = Property.CAccess(gm.player)
			pnode.setAttribute("name", pl.name)
			pnode.setAttribute("score", str(tm.score))
			pnode.setAttribute("kills", str(gm.kills))
			pnode.setAttribute("deaths", str(gm.deaths))
			pnode.setAttribute("cash", str(gm.cash))

	#
	# perform filename substitutions and save xml to file
	#
	t = time.gmtime()
	fullname = os.path.normpath(serverconfig.roundstats)
	dirname = os.path.dirname(fullname)
	fname = os.path.basename(fullname)
	fname = fname.replace("%s", serverconfig.servername)
	fname = fname.replace("%d", "%04d%02d%02d" % (t[0], t[1], t[2]))
	fname = fname.replace("%t", "%02d%02d%02d" % (t[3], t[4], t[5]))
	fname = fname.replace("%h", default.ComputerName())

	# replace illegal characters
	for ch in ("\\", "?", "|", "*", "<", ">", ":", "/", '"') :
		fname = fname.replace(ch, "_")

	try :
		fullname = os.path.join(dirname, fname)
		LOG("saving round stats XML to '%s'" % fullname)
		f = file(fullname, "w")
		doc.writexml(f, "", "\t", "\n")
	except :
		LOG("cannot save round stats file '%s'" % fullname)








def OnDisconnect(cid) :

	# remove all objects from the disconnected client

	#
	# if player was controlling a vehicle, leave the vehicle so it stops.
	# finally, delete gamemain property as well.
	#
	if cid2gm.has_key(cid) :

		gmpid = cid2gm[cid]

		#
		# Add data to rank-server-file
		#
		RankedServerStats.WriteEvent(21, default.CurrentTime(), gmpid, 0)

		# lose commander status
		GamePlay.ResignCommander(gmpid)

		gm = Property.CAccess(gmpid)
		if gm.soldierunit :
			GameUnitSoldier.DropGoalItem(gm.soldierunit)

		Common.DeleteGameMain(gmpid)

		del cid2gm[cid]

		# remove waypoints
		Common.RemoveWaypoints(gmpid)

		# re-compute teamscore
		if gm.team :
			Common.ComputeTeamScore(gm.team)








def OnScore(fromplayer, toplayer, weaponname) :
	# fromplayer = gmpid of player causing the hit (anad earning score)
	# toplayer = either a) gmpid of player being hit, or b) vehicle/flyer being hit, or c) zero in case of a suicide
	# projectile = ignored
	# damage = ignored

	# target is a player or a vehicle?
	hitplayer = DI.getFCC(toplayer) == DI.T_GAMEMAIN

	# ignore bots, unless the mode shows their deaths (botkillmessages); they score only with scorebotdeaths
	botvictim = False
	if hitplayer :
		gm = Property.CAccess(toplayer)
		if gm and not Common.IsHumanClientID(gm.clientid) :
			if not getattr(currentgamemode, "botkillmessages", 0) :
				return
			botvictim = True

	# compute score of both players
	if not botvictim or getattr(currentgamemode, "scorebotdeaths", 0) :
		currentgamemode.HandleScore(fromplayer, toplayer, weaponname)

	#
	# send kill message to selected clients
	# (don't send anything if serverconfig.killmessages is 0)
	#

	serverconfig = Property.CAccess(serverconfigpid)

	if True :
		#
		# new killmessages
		#

		if serverconfig.killmessages == 2 :
			# send message to all clients

			msg = KillMessages.PublicMessage_2(fromplayer, toplayer, weaponname)
			if msg :
				Common.SendGlobalMessage(msg, Common.msgtypeKill)

		elif serverconfig.killmessages == 1 :
			# send message to clients from killer's team

			msg = KillMessages.PublicMessage_2(fromplayer, toplayer, weaponname)
			if msg :
				# send message to target player
				if hitplayer and not botvictim :
					Common.SendMessage(toplayer, msg, "", Common.msgtypeKill)

				# send message to all team members including the killer himself
				fromgm = Property.CAccess(fromplayer)
				if fromgm :
					for gmpid in cid2gm.values() :
						if not hitplayer or gmpid != toplayer :
							gm = Property.CAccess(gmpid)
							if fromgm.team == gm.team :
								Common.SendMessage(gmpid, msg, "", Common.msgtypeKill)

	else :
		#
		# old-style killmessages
		#

		if serverconfig.killmessages == 2 :
			# send message to all clients

			msg = KillMessages.PublicMessage(fromplayer, toplayer, weaponname)
			if msg :
				Common.SendGlobalMessage(msg, Common.msgtypeKill)

		elif serverconfig.killmessages == 1 :
			scorer_msg, victim_msg = KillMessages.PrivateMessages(fromplayer, toplayer)

			if scorer_msg :
				Common.SendMessage(fromplayer, scorer_msg, "", Common.msgtypeKill)

			if victim_msg and hitplayer :
				Common.SendMessage(toplayer, victim_msg, "", Common.msgtypeKill)

			# send a public message to all teammates of the scorer (excluding scorer and target)

			team_msg = KillMessages.PublicMessage(fromplayer, toplayer, weaponname)
			if team_msg :
				fromgm = Property.CAccess(fromplayer)
				if fromgm :
					for gmpid in cid2gm.values() :
						if gmpid != fromplayer and (not victim_msg or (hitplayer and gmpid != toplayer)) :
							gm = Property.CAccess(gmpid)
							if fromgm.team == gm.team :
								Common.SendMessage(gmpid, team_msg, "", Common.msgtypeKill)

	#
	# check teamkill which might invoke the autokicker
	#

	if fromplayer != toplayer and hitplayer and not botvictim :
		fromgm = Property.CAccess(fromplayer)
		togm = Property.CAccess(toplayer)
		if fromgm and togm and fromgm.team and fromgm.team == togm.team and togm.hasModifiedData == 0 :
			if Net.HandleTeamKill(fromgm.clientid, togm.clientid) :
				params = { "player" : GamePlay.GetPlayerName(fromplayer) }
				Common.SendGlobalMessage( Common.LocalizedMessageFormat( "Net.KickedForTeamkills", repr(params) ) )
				Common.SendGlobalMessage( Common.LocalizedMessageFormat( "notificationabuse" ) )

# Huffel 24-08-2010: Commander score on target killed
def HandleCommScore(commanderID) :
        if DI.getFCC(commanderID) == DI.T_GAMEMAIN :
              	serverconfig = Property.CAccess(serverconfigpid)
      		acct = Property.CAccess(accountingpid)
		scor = Property.CAccess(scoringpid)
		points = scor.comm_score
		Common.AddScore(commanderID, points)

		RankedServerStats.WriteEvent(28, default.CurrentTime(), commanderID, 0, "", 0, points)
		

# Huffel 2012-12-05: Update player model info in ranking
def OnPlayerModelChanged(playerID, addon0, addon1, addon2, addon3, boots, hands, head, helmet, lower, upper) :
        if DI.getFCC(playerID) == DI.T_GAMEMAIN :
                # addon0 = glasses
                # addon1 = backpack
                # addon2 = kneepads
                # addon3 = badge
                # concatenate player model info into a string and send it as weapon name
                ucs_config =  "%d;%d;%d;%d;%d;%d;%d;%d;%d" % (head, upper, lower, boots, hands, helmet, addon0, addon1, addon2)
                RankedServerStats.WriteEvent(29, default.CurrentTime(), playerID, 0, ucs_config, 0, 0)


def CreateAdminHTML(uri, baselink) :
	return admin.CreateAdminHTML(uri, baselink)








def OnRConCommand(gmpid, cmd) :
	# This function is called whenever a client submits an rcon command.
	# gmpid is the client's gamemain who sent it, and cmd is a string comprised of the password and the command string.
	# We need to verify the password and then dispatch the command.

	cmdparts = cmd.split(" ", 1)
	if len(cmdparts) < 1 : return

	argparts = cmd.split(" ")

	serverconfig = Property.CAccess(serverconfigpid)
	
	# general public rcon commands
	if argparts[0] == "version" :
		rcon.DispatchCommand(cmdparts[0], gmpid, True)
	
	elif argparts[0] == "ranking" :
		if argparts[1] == "visible" :
			cmd = "ranking visible"
			rcon.DispatchCommand(cmd, gmpid, True) 
		elif argparts[1] == "invisible" : 
			cmd = "ranking invisible"
			rcon.DispatchCommand(cmd, gmpid, True) 
		else : return 	
		
	# public rcon commands, workaround to list server settings for advanced server settings + nicer user list
	elif argparts[0] == "list" and argparts[1] == "settings" and admin.spm_allow_public_commands.has_key("list settings") and admin.spm_allow_public_commands["list settings"] :
		cmd = "list settings"
		LOG("player %x (%s) executing public workaround rcon '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmd))
		rcon.DispatchCommand(cmd, gmpid, True)
	
	elif argparts[0] == "list" and argparts[1] == "users" and admin.spm_allow_public_commands.has_key("list users") and admin.spm_allow_public_commands["list users"] :
		cmd = "list users"
		LOG("player %x (%s) executing public workaround rcon '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmd))
		rcon.DispatchCommand(cmd, gmpid, True)
	
	elif argparts[0] == "list" and argparts[1] == "mapcycle" and admin.spm_allow_public_commands.has_key("list mapcycle") and admin.spm_allow_public_commands["list mapcycle"] :
		cmd = "list mapcycle"
		LOG("player %x (%s) executing public workaround rcon '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmd))
		rcon.DispatchCommand(cmd, gmpid, True)

	# game mode commands any player can use (e.g. King Of The Hill's "build"); no admin rights
	elif hasattr(currentgamemode, "OnPlayerCommand") and currentgamemode.OnPlayerCommand(gmpid, argparts) :
		LOG("player %x (%s) game mode command '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmd))


	# do not execute rcon commands if rconpassword is not set!
	elif not serverconfig.rconpw or cmdparts[0] != serverconfig.rconpw :
		# Wrong password
		LOG("player %x (%s) wrong rcon password, cmd: '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmd))
		gm = Property.CAccess(gmpid)
		if gm :
			ia = Property.CAccess(gm.interact)
			ia.Lock()
			ia.textmessage = GamePlay.msgWrongPassword
			ia.message_trigger += 1
			ia.Unlock()
		return
	# execute rcon command
	else :
		LOG("player %x (%s) executing rcon '%s'" % (gmpid, GamePlay.GetPlayerName(gmpid), cmdparts[1]))
		rcon.DispatchCommand(cmdparts[1], gmpid)









def ShutDown() :
	Common.Free()
	Terrain.CloseMap()
	Scene.ShutDown()
	Camera.Delete()







def RespawnVehicleF(fcc, desc, x, y, z, rot = (0.0, 0.0, 0.0, 1.0), name = "", goaltype = "", purchaserID = 0, team = 0) :
	return Common.RespawnVehicle(fcc, desc, Common.Vector3( x, y, z ), rot, name, goaltype, purchaserID, team)






def KickDuplicateClientNames(cid) :

	#
	# If given CID is part of global player list, check if name appears twice
	#
	if cid2gm.has_key(cid) :
		src_gmpid = cid2gm[cid]
		gm = Property.CAccess(src_gmpid)
		src_pl = Property.CAccess(gm.player)
		for gmpid in cid2gm.values() :

			#
			# If it's not CID to check for, check if name appears twice in player list
			#
			if src_gmpid != gmpid :
				gm = Property.CAccess(gmpid)
				pl = Property.CAccess(gm.player)
				if pl.name.lower() == src_pl.name.lower() :
					console.Exec("!kick %s Playername missmatch" % str(pl.cid) )


	#
	# iterate over key/value pairs and kick gmpid's appears twice (or more) in list
	#
	for (xcid, xgmpid) in cid2gm.items():
		for (ycid, ygmpid) in cid2gm.items():
			if xcid != ycid and xgmpid == ygmpid :
				console.Exec("!kick %s Playername missmatch" % str(ycid) )
