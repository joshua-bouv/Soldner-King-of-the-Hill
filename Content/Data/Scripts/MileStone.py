#
# Python services
#

import random

#
# Game engine API modules
#

import DI
from DI import getFCC
import default
from default import *
import MsgSys, sgp, Net, Sound, o2ds, Item, console
import TerrainRenderer, Terrain
import GameUnits, GameUnitBotAI, StateMachine, GamePlay, Trigger, Message, Cmd, GameUnitSoldier, CustomTexture
import ScenarioManager
from rsc import GetString as _

#
# Our own Py script modules
#

import SGPObject3D, Camera, Reticle, Controller, Property, Common
import Items, GenericItemEventHandler, Missions
import menusystem, toggles
import menusystem.shared
import consolefilter
import KingOfTheHillZone
import math, GameUnitVehicle



#
# Import X-Fire helper DLL
#

import pyXfire



#
# Import G15 Display helper DLL
#

import pyG15logi






#
# Classes
#

class DeadPlayer :
	def __init__(self) :
		self.gmpid = 0
		self.removetime = 0

class Dimension :
	def __init__(self, ltwh) :
		self.l, self.t, self.w, self.h = ltwh


class WindowCollection :
	def __init__(self) :
		self.cashwindow = o2ds.I2DWindow("hud.money")

		self.teamscore = o2ds.I2DWindow("hud.teamscore")
		self.teamscore1 = o2ds.I2DWindow("hud.teamscore1")
		self.teamscore2 = o2ds.I2DWindow("hud.teamscore2")
		self.teamscore3 = o2ds.I2DWindow("hud.teamscore3")

		# King Of The Hill Zone status box; kingofthehill is set in OnGameStart
		self.kothstatus = o2ds.I2DWindow("hud.kothstatus")
		self.kothsquad = o2ds.I2DWindow("hud.kothsquad")
		self.kothsquadtime = 0		# when the squad list was last written (HandleKotHSquad)
		self.kingofthehill = False
		self.kothdrill = 0			# your team's drill item (KotHDrillLine)
		self.kothdrillscan = -10000
		self.kothhotmarker = 0		# your team's Hot Zone commander marker (KotHHotZoneCentre)
		self.kothhotscan = -10000

		self.timerwindow = o2ds.I2DWindow("timer")
		self.scoretable = o2ds.I2DWindow(Common.scoretablename)
		self.flagstatus = o2ds.I2DWindow("flagstatus")
		self.teamcashrequests = o2ds.I2DWindow("teamcashrequests_pending")

		## [rk]
		self.m_dlgVoteOrdinary		= o2ds.I2DWindow( "dlg.vote.ordinary"		)
		self.m_dlgDressBot		= o2ds.I2DWindow( "dlg.dress.bot"		)
		self.m_dlgConfigureSquad	= o2ds.I2DWindow( "dlg.configure.squad"		)
		self.m_dlgConfigureScenario	= o2ds.I2DWindow( "dlg.configure.scenario"	)

		self.FixConsole()


	def HideHUDWindows(self) :
		self.cashwindow.Hide()
		self.teamscore.Hide()
		self.kothstatus.Hide()
		self.kothsquad.Hide()
		self.HideOverlayWindows()
		self.teamcashrequests.Hide()


	def HideOverlayWindows(self) :
		self.scoretable.Hide()
		self.HideFlagStatus()
		# 28 Apr 2004 [pd] : Close chat console
		self.consoleInput.Hide()


		## [rk]
		self.m_dlgVoteOrdinary		.Hide()
		self.m_dlgDressBot		.Hide()
		self.m_dlgConfigureSquad	.Hide()
		self.m_dlgConfigureScenario	.Hide()

		# King Of The Hill build menu; looked up here, as it may have failed to load
		try :
			o2ds.I2DWindow( "dlg.koth.build" ).Hide()
			menusystem.kothbuildmenu.preview.Stop()
		except :
			pass

	def HideFlagStatus(self) :
		self.flagstatus.Hide()		
	
	def ShowHUDWindows(self) :
		self.cashwindow.Show()
		self.teamscore.Show()
		if self.kingofthehill :
			self.kothstatus.Show()
			self.kothsquad.Show()
		self.teamcashrequests.Show()
	
	def FixConsole(self) :
		# prepare chat console size manually

		# 28 Apr 2004 [pd] : Close chat console
		self.consoleInput = o2ds.I2DWindow( "consoleInputParent" )
		self.chatconsole = o2ds.I2DWindow("chatParent")
		self.hud_lowerleft = o2ds.I2DWindow("hud_LowerLeft")
		self.hud_lowerright = o2ds.I2DWindow("hud_LowerRight")
		self.useDialog = o2ds.I2DWindow( "useDialog" )

		left = Dimension(self.hud_lowerleft.GetScreenDimension())
		right = Dimension(self.hud_lowerright.GetScreenDimension())
		chatcon = Dimension(self.chatconsole.GetScreenDimension())

		d = 0
		newdim = Dimension((left.l + left.w + d, chatcon.t, 0, chatcon.h))
		newdim.w = right.l - d - newdim.l
		self.chatconsole.SetScreenDimension(newdim.l, newdim.t, newdim.w, newdim.h)

		##	NB:
		##	The above alignment might only work because the window is never
		##	relayouted, since it only adjusts the screen rectangle and not
		## 	the actual base size of window. 

		#LOG("chatconsole old (%d %d %d %d) new (%d %d %d %d) lowerleft (%d %d %d %d) lowerright (%d %d %d %d)" %
		#	(chatcon.l, chatcon.t, chatcon.w, chatcon.h, newdim.l, newdim.t, newdim.w, newdim.h,
		#	left.l, left.t, left.w, left.h, right.l, right.t, right.w, right.h))

		##	Adjust useDialog to match up with the console

		visible = self.useDialog.Visible()
		if not visible:				# Assert it's visible, to make sure we get valid coordinates
			self.useDialog.Show()
		l, t, w, h = self.useDialog.GetScreenDimension()
		self.useDialog.MoveTo( l, newdim.t - h )
		if not visible:
				self.useDialog.Hide()		

	def HandleScoreWindow(self) :
		owncolour = o2ds.COLOR_WHITE
		gm = Property.CAccess(gamemain)
		if gm :
			team = Property.CAccess(gm.team)
			if team :
				owncolour = team.textcolour

		if self.cashwindow.Visible() :
			cash = 0
			if gm : cash = gm.cash
			text = "^%1X%s: %s" % (owncolour, _("Cash"), ("$%d" % cash).rjust(6))
			self.cashwindow.SetUniText(text)

		if self.teamscore.Visible() :
			t1colour = 1
			t1caps = 0
			t2colour = 1
			t2caps = 0
			team = Property.CAccess(Common.FindTeam(1))
			if team :
				t1colour, t1caps = team.textcolour, team.caps
			team = Property.CAccess(Common.FindTeam(2))
			if team :
				t2colour, t2caps = team.textcolour, team.caps

			self.teamscore1.SetUniText( "^%1X%4d" % ( t1colour, t1caps ) )
			self.teamscore2.SetUniText( "^%1X%4d" % ( t2colour, t2caps ) )

			# third team, only in 3-team game modes (King Of The Hill)
			team = Property.CAccess(Common.FindTeam(3))
			if team :
				self.teamscore3.SetUniText( "^%1X%4d" % ( team.textcolour, team.caps ) )
			else :
				self.teamscore3.SetUniText("")

			o2ds.I2DWindow( "hud.teamscoreDesc" ).SetUniText("^%1X%s: " % (owncolour, _("Captures")))


	def HandleKingOfTheHill(self, gametime) :
		# King Of The Hill status box: leader and countdown, each team's count in the Zone, and
		# whether you're in the Zone
		if not self.kingofthehill or not self.kothstatus.Visible() : return

		gs = Property.CAccess(gamestatepid)
		if not gs or gs.gamestate != GamePlay.gamestateRunning or self.scoretable.Visible() :
			# the scoreboard covers the box
			self.kothstatus.SetUniText("")
			return

		# the server sends the leader and countdown in winnerteam, and each team's count in its winner_loser
		leadertid, holdvalue = KingOfTheHillZone.UnpackLeaderState(gs.winnerteam)
		secondsleft = KingOfTheHillZone.HOLD_TIME // 1000 - (holdvalue - 1)
		text = "No team holds the Zone"
		if holdvalue > 0 :
			# the Zone ticks with no leader too
			text = "No team holds the Zone: next point in %d s" % secondsleft
		contributions = []
		for tid in (1, 2, 3) :
			tpid = Common.FindTeam(tid)
			team = Property.CAccess(tpid)
			if not team : continue
			name = MsgSys.GetPropertyName(tpid)
			if tid == leadertid and holdvalue > 0 :
				text = "^%1X%s holds the Zone: point in %d s^?" % (team.textcolour, name, secondsleft)
			contribution = KingOfTheHillZone.ContributionFromField(team.winner_loser)
			contributions.append("^%1X%s %d^?" % (team.textcolour, name.replace("Team ", ""), contribution))
		text += "\n" + "   ".join(contributions)
		drill = self.KotHDrillLine(gametime)
		if drill :
			text += "\n" + drill

		pos = KingOfTheHillZone.LivingSoldierPosition(Property.CAccess(gamemain))
		if pos is not None :
			# the client works out the Hot Zone's position from the round clock, as the server does
			mapname = KingOfTheHillZone.MapFromName(gs.gamemap_mapname)
			centre = KingOfTheHillZone.ZoneCentre(mapname)
			radius = KingOfTheHillZone.ZoneRadius(mapname)
			hotcentre = self.KotHHotZoneCentre(centre, radius, gs, gametime)
			if KingOfTheHillZone.InZone(pos, hotcentre, KingOfTheHillZone.HOT_ZONE_RADIUS) :
				text += "\nYou are in the Hot Zone (counts double)"
			elif KingOfTheHillZone.InZone(pos, centre, radius) :
				text += "\nYou are in the Zone"
			else :
				text += "\nYou are outside the Zone"

		self.kothstatus.SetUniText(text)


	def HandleKotHSquad(self, gametime) :
		# your squad: its size and orders, and each bot's name, distance or vehicle, and health
		if not self.kingofthehill or 0 <= gametime - self.kothsquadtime < 250 : return
		self.kothsquadtime = gametime
		squad = []
		gs = Property.CAccess(gamestatepid)
		if gs and gs.gamestate == GamePlay.gamestateRunning and gamemain :
			for pid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
				gm = DI.getFCC(pid) == DI.T_GAMEMAIN and Property.CAccess(pid)
				if gm and gm.teamchange_time == gamemain and gm.respawntimer_seconds >= 512 :
					squad.append(KingOfTheHillZone.UnpackSquadState(gm.respawntimer_seconds) + (pid, gm))
		if not squad :
			self.kothsquad.SetUniText("")
			return
		squad.sort()
		place, holdfire, hold, health, pid, gm = squad[0]
		lines = [ "Squad %d/%d: %s%s" % (len(squad), KingOfTheHillZone.FIRETEAM_SIZE, hold and "holding" or "following", holdfire and ", cease fire" or "") ]
		here = KingOfTheHillZone.LivingSoldierPosition(Property.CAccess(gamemain))
		for place, holdfire, hold, health, pid, gm in squad :
			where = ""
			pos = KingOfTheHillZone.LivingSoldierPosition(gm)
			if pos is not None :
				vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
				if vpid :
					where = "in " + Common.GetGameName(GameUnitVehicle.GetRootKey(vpid))
				elif here is not None :
					where = "%d m" % (math.hypot(pos.x - here.x, pos.z - here.z) * 10)
			lines.append("%s  %s  ^%d%d^?" % (GamePlay.GetPlayerName(pid).replace("bot_", ""), where, health < 30 and 2 or health < 60 and 5 or 3, health))
		self.kothsquad.SetUniText("\n".join(lines))


	def KotHDrillLine(self, gametime) :
		# your team's drill: the server puts its state in the item's third user value (KingOfTheHill.SendDrillStatus)
		gm = Property.CAccess(gamemain)
		tid = gm and [ t for t in (1, 2, 3) if Common.FindTeam(t) == gm.team ]
		if not tid :
			return ""
		if not (self.kothdrill and MsgSys.PropertyExists(self.kothdrill)) :
			self.kothdrill = 0
			if 0 <= gametime - self.kothdrillscan < 2000 :
				return ""
			self.kothdrillscan = gametime
			prefix = "KingOfTheHill Drill %d " % tid[0]
			for pid in MsgSys.GetPropertyList(Common.folders.Items) :
				if str(MsgSys.GetPropertyName(pid)).startswith(prefix) :
					self.kothdrill = pid
			if not self.kothdrill :
				return ""
		v = Item.GetUserValue(self.kothdrill, 2)
		if v < 0 or v % 4 == 3 :
			return ""
		return "Your drill: " + KingOfTheHillZone.DrillStatusText(v % 4, (v // 4) % 1024, v // 4096)


	def KotHHotZoneCentre(self, centre, radius, gs, gametime) :
		# A drill bends the Hot Zone's path, so the server moves it and sends it in your team's Hot Zone
		# commander marker (type 10, positions from the game area's centre). Without one, work it out from
		# the round clock, as the server does until a drill runs.
		gm = Property.CAccess(gamemain)
		if gm :
			try :
				kind = KingOfTheHillZone.HOT_ZONE_MARKER_KIND
				tg = self.kothhotmarker and MsgSys.PropertyExists(self.kothhotmarker) and Property.CAccess(self.kothhotmarker)
				if not (tg and tg.type == kind and tg.teamID == gm.team) :
					tg = None
					self.kothhotmarker = 0
					if not 0 <= gametime - self.kothhotscan < 2000 :
						self.kothhotscan = gametime
						for pid in MsgSys.GetPropertyList(Common.folders.targetManager) :
							t = Property.CAccess(pid)
							if t and t.type == kind and t.teamID == gm.team :
								self.kothhotmarker, tg = pid, t
								break
				if tg :
					m = Common.MapBase()
					return KingOfTheHillZone.GroundPoint(tg.position.x + m.x, tg.position.z + m.z)
			except Exception :
				pass
		return KingOfTheHillZone.HotZoneCentre(centre, radius, gs.gamestarttime, gametime)


	def HandleTimer(self, gametime) :
		if gamestatepid and serverconfig and serverconfig.timelimit :
			self.timerwindow.Show()
			gs = Property.CAccess(gamestatepid)
			remaining = serverconfig.timelimit * 60 - (gametime - gs.gamestarttime) / 1000
			remaining = max(0, remaining)
			out = "%3u:%02u" % (remaining / 60, remaining % 60)
			self.timerwindow.SetUniText(out)
		else :
			self.timerwindow.Hide()


	def HandleTeamCashRequests(self, gametime) :

		show = False
		if GamePlay.IsCommander(gamemain) :
			tcr = MsgSys.GetPropertyList(Common.folders.teamcashrequests)
			if tcr :
				show = True

		if show :
			if not self.teamcashrequests.Visible() :
				self.teamcashrequests.Show()
			self.teamcashrequests.SetUniText("|vote|^1\\1|font|%d" % len(tcr))
		else :
			if self.teamcashrequests.Visible() :
				self.teamcashrequests.Hide()

#
# Globals
#

Scene = None
Light1 = None
Light2 = None
deadplayers = list()

death = 0
isonline = False
gamemain = 0
gamestatepid = 0
localconfigpid = MsgSys.GetPropertyID(MsgSys.GetFolderID("\\Config"), "Config")
serverconfig = None     # obtained when connecting to a server
mission = None
allwindows = None
xfire_update_delay = 0

test_iswet = 0






#
# Functions start here
#




def XfireServerNameToPlainText(servername) :
	pos = 0
	retval = ""
	while pos < len(servername) :
		if servername[pos] == "^" and pos+1 < len(servername) :
			pos += 2
		else :
			retval += servername[pos]
			pos += 1
	return retval




def ShowXfireData( playername, server, map):
	xFire_Info = dict()

	xFire_Info[ _("xfire.map") ]		=	map
	xFire_Info[ _("xfire.server") ]		=	XfireServerNameToPlainText(server)
	xFire_Info[ _("xfire.PlayerName") ]	=	playername
	
	pyXfire.SetXfireInfo(xFire_Info)





def UpdateXfireData(showstats = 0, skip_xfire = 0):
	global gamemain

	#---------------------------------------------------------------------------------------------
	# Make sure we play online
	#---------------------------------------------------------------------------------------------
	if isonline :

		#---------------------------------------------------------------------------------------------
		# X-Fire Update - Preset default values
		#---------------------------------------------------------------------------------------------
		params = dict()
		PlayerStats = ""
		gs = Property.CAccess(gamestatepid)
		if not gs:
			return

		serverconfig = Property.CAccess(gs.serverconfig)

		params['servername']	= XfireServerNameToPlainText(serverconfig.servername)
		params['teamsize']		= len(MsgSys.GetPropertyList(Common.folders.players))
		params['maxteamsize']	= serverconfig.maxclients
		params['mapname']		= gs.gamemap_mapname
		params['gamemode']		= _(gs.gamemodename)


		#---------------------------------------------------------------------------------------------
		# Show stats also? make sure gamemain is valid...
		#---------------------------------------------------------------------------------------------
		if showstats and gamemain:

			#
			# get gamemain of player
			#
			gm = Property.CAccess( gamemain )

			#
			# setup values
			#
			params[ 'score' ]	=	gm.score
			params[ 'cash' ]	=	gm.cash
			params[ 'kills' ]	=	gm.kills
			params[ 'deaths' ]	=	gm.deaths


			#
			# do we have a team???
			#
			if gm.team :
				#
				# get gamemain of player
				#
				team = Property.CAccess(gm.team)

				#
				# setup values
				#
				params['teamcash']	=	team.cash


			#
			# build localized string
			#
			PlayerStats = " - (" + _("xfire.PlayerStats") % params + ")"



		#---------------------------------------------------------------------------------------------
		# Update X-Fire data
		#---------------------------------------------------------------------------------------------
		if not skip_xfire :
			ShowXfireData( console.GetUserName() + PlayerStats, _("xfire.ServerInfo") % params, _("xfire.MapInfo") % params )


		#---------------------------------------------------------------------------------------------
		# Convert all items to string-values and show values on screen
		#---------------------------------------------------------------------------------------------
		for key in params.keys() :
			params[key] = str(params[key])

		pyG15logi.UpdateScrInfo(params)









def OnServerInfoReply( serverInfo ):
	menusystem.OnServerInfoReply( serverInfo )





def OnQuitApp():
	"""Called when user presses escape..."""
	if not gamestatepid :
		# we're about to connect to a LAN server;
		# if escape is pressed, do the following:
		#   - stop connecting, cease network activity
		#   - start single player mode which opens main menu
		Net.ClientDisconnect()
	else :
		# forward to main menu escape handler
		menusystem.OnEscape()




# Ugly, but needed to close single-player menus easily
def MenuHide():
	menusystem.Hide( True )
	Common.StopMusic()




def ShowTeamScreen(fromserver) :
	allwindows.HideOverlayWindows()	
	menusystem.ShowTeamScreen(fromserver)




def cgitest(Para) :
	teststring="<h1>Die Paramater waren:" + Para + "</h1>"
	return teststring




def Init(Name) :
	global Scene, allwindows

	console.SetFilter( consolefilter.Filter )
	console.Output( _( "Console.Welcome" ) )

	# Enable Terrain Cache memory usage logging
	console.Exec("!set config.telm 1")

	# load all resources
	Scene = SGPObject3D.TheScene()
	sgproot = MsgSys.GetFolderID("\\Scenegraph")

	GenericItemEventHandler.Init()
	Common.Init()
	Controller.Init()

	# Create Camera
	Camera.Create(sgproot, "The_cam")
	Camera.SetCameraMode(1)

	# create reticle
	Reticle.Create(sgproot)

	# Load plugins
	Scene.NewPlugin("TerrainGame")

	# These plug-ins depend on TerrainGame
	Scene.NewPlugin("ColObjects")
	Scene.NewPlugin("GameUnitsPlugIn")
	Scene.NewPlugin("Names")
	Scene.NewPlugin("Scenario")
	CustomTexture.ScenarioPlugInLoaded()

	Common.InitClient()

	# Init the menu system
	menusystem.Init()
	allwindows = WindowCollection()

	# Start in single player mode
	SinglePlayerMode()

	# Install our toggle handler
	o2ds.SetToggleCallback( toggles.ToggleHandler )	

	# Makes sure windows are ready to go...
	o2ds.FinalizeApp()

	# X-Fire Update
	ShowXfireData( "---(No Login)---", "---(Lobby)---", "")

	pyG15logi.Init()

	Sound.Play2D("Voice_Soldner")
	
	# Debug message to confirm file is loaded
	console.Output("[DEBUG] MileStone.py loaded successfully!")





def Run(gametime, ticks) :
	# this is called every render tick

	#allwindows.HandleTimer(gametime)
	#allwindows.HandleTeamCashRequests(gametime)

	Scene.Iterate()    # pre draw event, render






def GameLogicExecuted( gametime ) :

	# This is reliably called every logic tick

	# Tick the menu system
	# Must be done here, since GameTick isn't called during connect to server
	# If that ever changes, move this back to GameTick
	menusystem.Tick(gametime)


	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	global xfire_update_delay, isonline

	xfire_update_delay += 1

	if xfire_update_delay >= 250 :
		UpdateXfireData(isonline)
		xfire_update_delay = 0







def GameTick(gametime) :
	# this is called every game logic tick

	# NB: Since it is called in GameState.cpp:EventHandler:evExecuteGameLogic,
	# it only seems to be called if the gamestate exists

	global death, serverconfig

	# [CP] moved from run
	allwindows.HandleTimer(gametime)
	allwindows.HandleTeamCashRequests(gametime)

	Common.Tick(gametime)
	if mission : mission.Tick(gametime)


	if not gamestatepid : return
	gs = Property.CAccess(gamestatepid)
	if gs.gamestate == GamePlay.gamestateMapRestart :
		# we are waiting for the server to finish loading the new map
		return
	serverconfig = Property.CAccess(gs.serverconfig)


	if not menusystem.Visible() :
		Common.ScoreTable(gametime, Net.LocalHumanPlayer())

	allwindows.HandleScoreWindow()
	allwindows.HandleKingOfTheHill(gametime)
	allwindows.HandleKotHSquad(gametime)
	menusystem.kothbuildmenu.preview.Tick(gs.gamestate == GamePlay.gamestateRunning)


	if gs.gamestate == GamePlay.gamestateStandby :
		# standby mode: show idle screen, skip gameplay
		return


	CheckDeath(gametime)


	#cpu = CPUCount()
	#LOG("GAMETICK mark 90 cpu %d" % (CPUCount() - cpu) )


	# test environment sounds
	#EnvironmentTest()









def EnvironmentTest() :
	global test_iswet

	mb = Common.MapBase()
	gm = Property.CAccess( gamemain )

	if gm.spectator :
		spec = Property.CAccess(gm.spectator)
		pos = spec.Position
	elif gm.soldierunit :
		so = Property.CAccess(gm.soldierunit)
		if so.SGPObjectPropertyID :
			obj = Property.CAccess(so.SGPObjectPropertyID)
			pos = obj.Position
		else :
			return
	else :
		return

	if pos.x >= mb.x - 1 and pos.x <= mb.x + 1 and pos.z >= mb.z - 1 and pos.z <= mb.z + 1 :
	#if 1 :
		if not test_iswet :
			Sound.SetEnvironment("village")
			test_iswet = 1
	else :
		if test_iswet :
			Sound.SetDefaultEnvironment()
			test_iswet = 0






def CheckDeath(gametime) :
	global death, deadplayers

	#
	# check respawn for own player
	#

	if death : # always False during MP game
		#LOG("GAMETICK: soldier %x death gametime %lu" % (gamemain, gametime))
		gm = Property.CAccess(gamemain)
		if gm.respawnscheduled and gametime - gm.respawntime >= 0 :
			death = 0
			oldpid = gm.soldierunit
			mission.RespawnPlayer()
			Property.Delete(oldpid)

	#
	# check bot corpses
	#

	removethese = list()
	# deadplayers list is always empty during multiplayer mode (Sven)
	for dp in deadplayers :
		if gametime - dp.removetime >= 0 :
			removethese.append(dp)
			gm = Property.CAccess(dp.gmpid)
			if gm and gm.soldierunit :
				soldierpid = gm.soldierunit
				gm.Lock()
				gm.soldierunit = 0
				gm.tmTargetID = 0
				gm.Unlock()
				Property.Delete(soldierpid)

	for dp in removethese : deadplayers.remove(dp)

	#
	#
	#







def OnPreConnect() :
	# this is called when the connection is about to be established.

	CleanGame()

	if not Common.IsMusicPlaying() :
		Common.PlayMusic("loadertune")





def CleanGame() :
	# cleanup/prepare the map and all items and game units

	global gamemain, gamestatepid, isonline, serverconfig, deadplayers, mission

	deadplayers = list()

	isonline = False
	Common.SetOnline(isonline)

	# OnGameStart sets this again for the next game
	if allwindows :
		allwindows.kingofthehill = False
		allwindows.kothstatus.Hide()
		allwindows.kothsquad.Hide()

	# remove game mains
	Common.DeleteGameMains()
	gamemain = 0
	serverconfig = None
	mission = None


	# remove misc properties (only as the client)

	# chat properties (especially the server chat property)
	for pid in MsgSys.GetPropertyList(Common.folders.Chat) :
		Property.Delete(pid)

	# remove interact and item-interact properties
	for pid in MsgSys.GetPropertyList(Common.folders.Interact) :
		Property.Delete(pid)

	# remove remaining shots:
	# instant shots from other clients!
	# remember, T_GAMEMAIN.instantshot is marked protected and thus not seen by DeleteGameMains()
	for pid in MsgSys.GetPropertyList(Common.folders.Shots) :
		Property.Delete(pid)

	# remove server config
	pid = MsgSys.GetPropertyID(Common.folders.config, "ServerConfig")
	if pid :
		Property.Delete(pid)

	# remove item filters
	for pid in MsgSys.GetPropertyList(Common.folders.itemfilters) :
		Property.Delete(pid)


	Common.ClearMap()

	Common.RemoveTeams()

	FindGameState() # make sure we find it
	if gamestatepid :
		Property.Delete(gamestatepid)
		gamestatepid = 0
		Common.HaveNewGameState(gamestatepid)

	TerrainRenderer.ResetWeather()

	ScenarioManager.EnableItemEventListener(1)
	ScenarioManager.NextGame()

	# hide significant hud windows
	allwindows.HideHUDWindows()

	menusystem.OnPreConnect()





def OnPreConnectFail() :
	menusystem.OnPreConnectFail()




def OnConnectFailed( host, port ) :
	menusystem.OnConnectFailed( host, port )




def SendChallenge( number ) :
	menusystem.SendChallenge( number )




def CmdChallengeAckOK(challenge) :
	menusystem.CmdChallengeAckOK(challenge)




def CmdChallengeAckFail( code, reason, challenge ) :
	menusystem.CmdChallengeAckFail( code, reason, challenge )




def OnSynchPhase( phase, message ) :
	menusystem.OnSynchPhase( phase, message )




def OnDisconnect( code, reason ) :
	# X-Fire Update
	ShowXfireData( console.GetUserName(), "---(Lobby)---", "")
	menusystem.OnDisconnect( code, reason )




def OnConnect(mapfile, gamearea) :
	# this is called right after synch phase "resources".

	global isonline

	isonline = True
	Common.SetOnline(isonline)

	#
	# load map as the server requests
	#

	# load map named mapname and no NOT create items because they are created from server
	x, z, half_edge = gamearea
	Common.LoadMap(mapfile, Common.GameArea(x, z, half_edge), 0)

	SetIdleScreen(Common.MapBase())

	menusystem.OnConnect()






def FindGameState() :

	global gamestatepid

	plist = MsgSys.GetPropertyList(Common.folders.GameTickers)
	for pid in plist:
		fcc = getFCC(pid)
		if fcc == DI.T_GAMESTATE :
			gamestatepid = pid
			LOG("FindGameState: new gamestate is %x" % gamestatepid)

	Common.HaveNewGameState(gamestatepid)






def OnGameStart() :
	# this is called when the network game is about to start. All synch phases have been completed.

	global gamemain

	#
	# find gamestate
	#

	FindGameState()
	if not gamestatepid : raise RuntimeError, "Could not find game state"

	gs = Property.CAccess(gamestatepid)


	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(0)
	pyG15logi.HideSlashScreen()



	# King Of The Hill is recognised by its mode name
	allwindows.kingofthehill = gs.gamemodename == "GMKingOfTheHill"

	# show teamscore in Conquest- and Capture-type modes (King Of The Hill is Capture-type)
	if gs.gamemode_type == GamePlay.gmtConquest or gs.gamemode_type == GamePlay.gmtCapture :
		allwindows.teamscore.Show()
	else :
		allwindows.teamscore.Hide()

	if allwindows.kingofthehill :
		allwindows.kothstatus.Show()
		allwindows.kothsquad.Show()
	else :
		allwindows.kothstatus.Hide()
		allwindows.kothsquad.Hide()

	# always show player's cash
	allwindows.cashwindow.Show()

	LOG("current gamemode: '%s'" % _(gs.gamemodename))
	LOG("current gamemap: '%s'" % gs.gamemap_mapname)

	#
	# find our own game main
	#

	plist = MsgSys.GetPropertyList(Common.folders.GameTickers)
	for pid in plist:
		fcc = getFCC(pid)
		if fcc == DI.T_GAMEMAIN and not Net.IsRemoteControlled(pid) :
			gamemain = pid
			LOG("OnGameStart: new game main is %x" % gamemain)
			break

	if not gamemain : raise RuntimeError, "Could not find our own game main"

	#
	# start all units except soldiers
	#

	Common.StartRemoteUnits()

	# we are spectator, so we don't have an active unit now

	menusystem.OnGameStart(gamemain)






def SinglePlayerMode( show_menu = 1 ) :
	# the client is going into single player mode.
	# the scene tree is rebuilt. the network connection is down.

	global Scene, gamemain, mission, gamestatepid

	default.StartGameTime()

	#
	# cleanup
	#

	# disable sniper zoom
	console.Exec("!zoom 0")

	# clean up
	Common.StopMusic(0.0)
	CleanGame()

	#
	# pick mission
	#

	allmissions = Missions.ListMissions()
	LOG("have %d missions:" % len(allmissions.keys()))
	for m in allmissions.keys() : LOG("  %s" % m)

	config = Property.CAccess(localconfigpid)
	mname = config.mission

	if not allmissions.has_key(mname) :
		LOG_WARN("SinglePlayerMode: cannot find mission \"%s\", falling back to Sandbox" % mname)
		mname = "Siberia" #"Sandbox"

	mission = allmissions[mname]
	mission.Launch()

	gamestatepid = mission.GetGameState()
	gamemain = mission.GetHeroGameMain()

	#
	# start all vehicle units
	#

	for pid in MsgSys.GetPropertyList(Common.folders.GameLogic) : GameUnits.StartUnit(pid)

	#
	# show main menu and start music
	#

	menusystem.SinglePlayerMode(gamemain)
	
	if 0 != show_menu:
		if not menusystem.Visible() and not o2ds.I2DWindow( "campaign" ).Visible():
			menusystem.Display()
		Camera.SetCameraMode(101) # enforce ObjectOfInterest camera mode (is not set when disconnected in teamscreen)
		
	Common.PlayMusic("loadertune")

	default.FinishGameStart()






def SetIdleScreen(pos) :
	# pos is a Vector3 instance

	LOG("SetIdleScreen: entering idle screen @ (%f,%f,%f)" % (pos.x, pos.y, pos.z))

	Camera.SetCameraMode(0)
	Camera.InitMode0(pos.x, pos.y, pos.z)






def OnPlayerDeath(gmpid, gametime) :
	# called when the currently controlled soldier dies

	global death

	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(1)

	if gmpid == gamemain :

		#
		# This is the main player
		#

		LOG("OnPlayerDeath: own soldier \"%s\" has died, waiting for respawn" % MsgSys.GetPropertyName(gmpid))

		if not isonline :
			death = 1

			# when in single player mode, schedule respawn to a future time
			gm = Property.CAccess(gamemain)
			gm.Lock()
			gm.respawntime = gametime + serverconfig.player_respawn_time * 1000
			gm.respawnscheduled = 1
			gm.spawn_selected_weapon = 0
			gm.Unlock()

		Reticle.SetEnabled(0)

		# disable sniper zoom
		console.Exec("!zoom 0")

		LOG("OnPlayerDeath: player %x is dead" % gmpid)
		menusystem.OnPlayerDeath()

	else :
		#
		# This is for all others (bots)
		#

		if not isonline :
			ds = DeadPlayer()
			ds.gmpid = gmpid
			ds.removetime = gametime + 30000
			deadplayers.append(ds)
			LOG("OnPlayerDeath: bot player %x \"%s\" has died" % (gmpid, MsgSys.GetPropertyName(gmpid)))

	#
	# remove commandermode task if player is commander
	# (ST) SP only!!!
	#

	if not isonline :
		# check if player commander
		if GamePlay.IsCommander(gmpid) :
			# delete commander tasks
			GamePlay.DeleteCommanderTasks(gmpid)





def OnPlayerDie() :
	# called when own player dies

	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(1)

	menusystem.OnPlayerDie()






def OnSpectate(specpid = 0) :
	# this is called when entering spectator mode

	LOG("OnSpectate: entering spectator mode with pid %x" % specpid)

	allwindows.HideFlagStatus()

	# hide team selection screen (MP only, SP leaves menu as is)
	if isonline and gamemain :
		menusystem.HideTeamScreen()

	# we become spectator during synch phase; in this case, do not stop music
	# gamemain is set at the very end of synch phase
	#if gamemain :
	#        Common.StopMusic()





def OnRespawn(newpid) :
	# this is called when a new soldier is respawned for us (either in single player mode or from the server)

	global death

	death = 0

	# enable sniper zoom
	console.Exec("!zoom 1")

	# hide team selection screen (MP only, SP leaves menu as is)
	if isonline :
		menusystem.HideTeamScreen()
	else:
	# Make sure the player has a real name in SP mode (defaults to Rekrut)
		allowed = console.AreNameChangesAllowed()
		console.AllowNameChanges( True )
		console.SetUserName( console.GetUserName() )
		console.AllowNameChanges( allowed )

	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(1)

	# Sound & music
	if isonline :
		Common.StopMusic()






def OnRespawnVehicle(pid, desc) :
	# neues vehikel erzeugen (siehe Server.py)

	pass





def OnScore(fromplayer, toplayer, weaponname) :
	# fromplayer is a gmpid
	# toplayer is either a gmpid or a vehicle/flyer pid

	LOG("player %x hits %x with '%s'" % (fromplayer, toplayer, weaponname))

	Common.Score(fromplayer, toplayer)

	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(1)







def AddMobileSpawnpoint(vehiclepid, teamid) :
	pass





def RemoveMobileSpawnpoint(vehiclepid, displaymsg) :
	pass





def OnGameFinished() :
	# this is called when a game round has ended (standby mode).
	# leave all our units and switch to idle mode.

	# if we receive the gamestate creation during standby mode, isonline is false

	LOG("-------------------------- GAME FINISHED -------------------------------")

	menusystem.OnRoundFinished()

	Common.StopMapSounds()

	# play winner or loser sound
	sndname = ""
	gs = Property.CAccess(gamestatepid)
	if gs and gs.winnerteam :
		gm = Property.CAccess(gamemain)
		if gm and gm.team :
			sndname = Sound.GetLocalizedSoundName("Z4") # winner sound
			team = Property.CAccess(gm.team)
			if team.id != gs.winnerteam :
				sndname = Sound.GetLocalizedSoundName("Z5") # loser sound
	if sndname :
		Sound.Play2D(sndname)


	o2ds.Show2DWindow("timer", "false")
	o2ds.Show2DWindow(Common.scoretablename, "true")

	#---------------------------------------------------------------------------------------------
	# X-Fire Update
	#---------------------------------------------------------------------------------------------
	UpdateXfireData(1)

	console.Exec("!zoom 0")






def OnMapRestart(roundrestartonly) :
	# roundrestartonly = True: this is called when the next round is started by the server.
	# roundrestartonly = False: this is called when the server is loading a new map. the game is about to be restarted.

	global gamemain, gamestatepid

	# hide windows
	allwindows.HideHUDWindows()
	menusystem.OnMapRestart()

	if roundrestartonly :

		# restart current map: terrain objects are reset
		Common.RestartMap()

	else :

		LOG("------------------------------ MAP RESTART -----------------------------------")

		# clear and load map

		# load map named mapname and do NOT create items because they are created from server
		if not gamestatepid :
			FindGameState()
		gs = Property.CAccess(gamestatepid)
		Common.LoadMap(gs.gamemap_mapfile, Common.GameArea(gs.gamemap_gamearea_x, gs.gamemap_gamearea_z, gs.gamemap_gamearea_half_edge), 0)


	# reinitialize AOI; when AOI is synched, OnGameStart() is called.
	Net.ReSynchServer()

	gamemain = 0
	gamestatepid = 0






def SwitchMission(mname) :

	config = Property.CAccess(localconfigpid)
	config.Lock()
	config.mission = mname
	config.Unlock()

	SinglePlayerMode(0)	# No Menu!






def ShutDown() :

	# X-Fire Update
	ShowXfireData( console.GetUserName(), "---(Lobby)---", "")
	pyG15logi.ShowSlashScreen()

	console.SetFilter( None )
	Net.Disconnect()
	Common.Free()
	Terrain.CloseMap()
	Scene.ShutDown()
	Property.Free()
	Camera.Delete()
	menusystem.Shutdown()

	#import gc
	#LOG("have %d garbage objects" % len(gc.get_objects()))
	#for g in gc.get_objects() :
	#	LOG("gc: *%s*" % repr(g))





def AddBot(desc, botname, x, y, z, groupName, team, rotY, goaltype, dress, equip, botType ) :
	return Common.AddBot( desc, botname, x, y, z, groupName, team, rotY, goaltype, dress, equip, botType )




def RespawnVehicleF(fcc, desc, x, y, z, rot = (0.0, 0.0, 0.0, 1.0), name = "", goaltype = "", purchaserID = 0, team = 0) :
	return Common.RespawnVehicle(fcc, desc, Common.Vector3( x, y, z ), rot, name, goaltype, purchaserID, team)



def SetSharedKeys( private, public ) :
    menusystem.shared.PackageInfo.PrivateKey = "%s" % private
    menusystem.shared.PackageInfo.PublicKey = "%s" % public

	
def HideHUDWindows() :
	allwindows.HideHUDWindows()
	
def ShowHUDWindows() :
	allwindows.ShowHUDWindows()
