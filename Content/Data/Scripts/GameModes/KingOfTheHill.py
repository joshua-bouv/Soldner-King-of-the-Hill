import math
import os
import random
import sgp
import ScenarioManager
import GameUnitBotAI
import KingOfTheHillZone
import KingOfTheHillUtil as Util
from KingOfTheHillZone import (HOLD_TIME, DROP_CASH, DROP_SURVIVE_CASH, DROP_SURVIVE_TIME, DROP_HOT_TIMES, DROP_LOAD_TIME, MONEY_SOUND, ZONE_MONEY_SOUND, CASH_FILE, CASH_SAVE_INTERVAL,
	ZONE_RADIUS, HOT_ZONE_RADIUS, ZONE_MARKER_ITEM, ZONE_RING_MARKERS, HOT_ZONE_RING_MARKERS, HOT_ZONE_MOVE_TIME,
	ZONE_SCAN_TIME, HOT_ZONE_MARKER_TIME, DRILL_TICK_TIME, BOT_TICK_TIME, BOT_BALANCE_TIME, CASH_CHECK_TIME, BUILD_CHECK_TIME, GOAL_CHECK_TIME,
	BUILDABLE, BUILD_LADDERS, BUILD_DESTROYED_TIME, BUILD_UNDO_REFUND, BUILD_TIME, BUILD_COOLDOWN,
	DRILL_TRUCK_LOAD, DRILL_MAX_RUN, DRILL_COOLDOWN, DRILL_TOOL_RANGE, DRILL_PULL_SPEED, DRILL_BOT_SPREAD,
	BOT_ORDER_ARRIVED,
	DIRECTOR_PLAN_TIME, DIRECTOR_SHARES, DIRECTOR_HOT_NEAR, DIRECTOR_HOT_LEAD, DIRECTOR_HOLD_STAY, DIRECTOR_ATTACK_PER_TARGET, DIRECTOR_ATTACK_REACH,
	DIRECTOR_RETARGET, DIRECTOR_ORDER_TIMEOUT, DIRECTOR_MAX_LEG, DIRECTOR_STEEP_WAIT, DIRECTOR_STEEP_WALK,
	DIRECTOR_SPOT_TRIES,
	BOT_LEAVE_DELAY, BOT_BASE_RADIUS, BOT_MOBILE_SPAWN_CHANCE,
	BOT_CHUTE_FALL, BOT_CHUTE_TIMEOUT, BOT_BOARD_TIMEOUT, BOT_BOARD_CLEAR, BOT_TRUCK_MOVED, BOT_TRUCK_STAND, BOT_TRUCK_STOPPED, BOT_WAIT_HOP_MIN, BOT_WAIT_HOP_MAX, BOT_WAIT_REHOP, BOT_WAIT_REORDER, BOT_WAIT_ROUTE, BOT_WAIT_ROUTE_TIMEOUT, BOT_BOARD_ENTER_RANGE, BOT_BOARD_ENTERING, BOT_BOARD_SIDE, BOT_BOARD_REWALK, BOT_BOARD_FAR, BOT_BOARD_FAR_REWALK, BOT_BOARD_FAR_STEP, BOT_BOARD_FAR_TIMEOUT, BOT_SHUTTLES, BOT_SHUTTLE_HEADING, BOT_SHUTTLE_DROP_HOT, BOT_SHUTTLE_DROP_SPREAD, BOT_SHUTTLE_SPEED, BOT_SHUTTLE_DROP_NEAR,
	BOT_SHUTTLE_DROP_SPEED, BOT_SHUTTLE_DROP_HEIGHT, BOT_SHUTTLE_LANDINGS, BOT_SHUTTLE_FILL_TIME, BOT_SHUTTLE_WAIT_TIME, BOT_WAKE_TIME, BOT_SHUTTLE_RESPAWN, BOT_SHUTTLE_PLAYER_RESPAWN, BOT_SHUTTLE_BOX_MARGIN,
	BOT_SHUTTLE_CLIMB_LIMIT, BOT_SHUTTLE_CLIMB_DISTANCE, BOT_SHUTTLE_PATH_STEP, BOT_SHUTTLE_CORRIDOR, BOT_SHUTTLE_ROUTE_TRIES, BOT_SHUTTLE_VIA_NEAR,
	BOT_EQUIPMENT, BOT_PILOT_ARMOUR, BOT_PILOT_TYPE, BOT_STINGER, BOT_STINGER_LOCK,
	BOT_GUNSHIPS, BOT_GUNSHIP_FIRST, BOT_GUNSHIP_AGAIN, BOT_GUNSHIP_STAY, BOT_GUNSHIP_LIFE, BOT_GUNSHIP_TAKEOFF, BOT_GUNSHIP_STUCK, BOT_GUNSHIP_PASS, BOT_GUNSHIP_NEAR, BOT_GUNSHIP_ORDER_TIME, BOT_GUNSHIP_AWAY, BOT_GUNSHIP_CLEAR, BOT_GUNSHIP_AHEAD, BOT_GUNSHIP_SPEED,
	BOT_GUNSHIP_GUNS, BOT_GUNSHIP_RANGE, BOT_GUNSHIP_LOOK_TIME, BOT_GUNSHIP_FIRE_TIME, BOT_GUNSHIP_TARGET_TIME, BOT_GUNSHIP_SCATTER, BOT_GUNSHIP_LEAD, BOT_GUN_HURTS,
	BOT_STINGER_AGAIN, BOT_STINGER_LOCK_TIME, BOT_STINGER_FLARE, BOT_STINGER_FLARE_TIME, BOT_PAD_CLEAR, BOT_PAD_HOLD, BOT_PAD_ABANDONED, BOT_PAD_PLAYER,
	BOT_CARS, BOT_CAR_MAPS, BOT_CAR_HEAVY, BOT_CAR_NO_HEAVY, BOT_CAR_ARMOUR, BOT_CAR_ANSWER, BOT_CAR_REST, BOT_CAR_DRIVER, BOT_CAR_BLIND, BOT_CAR_FIRST, BOT_CAR_AGAIN, BOT_CAR_NEXT, BOT_CAR_PAST, BOT_CAR_THERE, BOT_CAR_AWAY, BOT_CAR_ORDER_AGAIN, BOT_CAR_STUCK, BOT_CAR_WAIT, BOT_CAR_UNSEEN, BOT_CAR_GUNS, BOT_CAR_RANGE, BOT_CAR_LEAD,
	BOT_GUNNER_RANGE, BOT_GUNNER_SCATTER, BOT_GUNNER_FIRST, BOT_GUNNER_BURST, BOT_GUNNER_PAUSE, BOT_GUNNER_LEAD, BOT_GUNNER_WEAPONS, BOT_GUNNER_GUNS,
	BOT_BOAT, BOT_BOAT_SEATS, BOT_BOAT_FILL_TIME, BOT_BOAT_FIRST_ORDER, BOT_BOAT_NEXT, BOT_BOAT_THERE, BOT_BOAT_STOPPED, BOT_BOAT_MOVED, BOT_BOAT_EMPTY, BOT_BOAT_LATE, BOT_BOAT_AGAIN,
	ZONE_MARKER_KIND, HOT_ZONE_MARKER_KIND, DRILL_MARKER_KIND, BASE_MARKER_KIND,
	FIRETEAM_CALL_RANGE, FIRETEAM_LOST_RANGE, FIRETEAM_LOST_TIME, FIRETEAM_FIGHT_RANGE, FIRETEAM_CLEAR_RANGE, FIRETEAM_HALT, FIRETEAM_FOLLOW, FIRETEAM_LET_GO, FIRETEAM_CEASE_FIRE, FIRETEAM_OPEN_FIRE,
	FIRETEAM_HOLD, FIRETEAM_HOLD_RANGE, FIRETEAM_HOLD_BACK, FIRETEAM_HOLD_TIME, FIRETEAM_LOOK_STEP,
	FIRETEAM_LOOK_NEAR, FIRETEAM_LOOK_TIME, FIRETEAM_WAKE_TIME, FIRETEAM_WAKE_RANGE,
	FIRETEAM_WAKE_SHOT, FIRETEAM_WAKE_AGAIN, BOT_LOOK_TIME, BOT_RELOAD_TIME)
from KingOfTheHillRoads import CAR_ROUTES
from KingOfTheHillGround import Ground
from BaseGameMode import *



#
# King of the Hill: three teams fight over the Zone in the middle of the map.
# The team leading the Zone scores every HOLD_TIME; most points when the time is up wins.
# Settings are in KingOfTheHillZone.py; helpers that don't use the mode's state in KingOfTheHillUtil.py.
#


def Create() :
	return KingOfTheHill()


# players' cash, saved by name across restarts and map changes (the server makes a new mode for every map)

cashstore = None		# lower-case name -> (name, cash)
cashdirty = False		# changed since the last save
lastcashsave = 0		# game time of the last save

def CashStore() :
	# loads the saved cash on first use
	global cashstore
	if cashstore is None :
		cashstore = {}
		path = default.CreatePathName(CASH_FILE)
		if not os.path.exists(path) and os.path.exists(path + ".new") :
			path = path + ".new"
		if os.path.exists(path) :
			try :
				f = open(path, "r")
				for line in f.readlines() :
					parts = line.rstrip("\r\n").split("\t", 1)
					if len(parts) == 2 and parts[1] :
						try :
							cashstore[parts[1].lower()] = (parts[1], int(parts[0]))
						except ValueError :
							pass
				f.close()
				LOG("KingOfTheHill: cash: read %d players from %s" % (len(cashstore), path))
			except Exception, e :
				LOG("KingOfTheHill: cash: reading %s raised %s" % (path, e))
		else :
			LOG("KingOfTheHill: cash: no %s yet; everyone starts at start_amount" % path)
	return cashstore

def SaveCashStore() :
	# write a temp file, then swap it in, so a crash can't lose the old one
	path = default.CreatePathName(CASH_FILE)
	try :
		f = open(path + ".new", "w")
		for name, cash in CashStore().values() :
			f.write("%d\t%s\n" % (cash, name))
		f.close()
		if os.path.exists(path) :
			os.remove(path)
		os.rename(path + ".new", path)
	except Exception, e :
		LOG("KingOfTheHill: cash: writing %s raised %s" % (path, e))
		return False
	return True


class KingOfTheHill (TeamGameMode) :

	def __init__(self) :
		TeamGameMode.__init__(self)

		self.modename = "King Of The Hill"
		self.localized_modename = "GMKingOfTheHill"
		self.localized_modedesc = "GMDescKingOfTheHill"
		self.playingrounds = 0
		self.spawnonce = 0
		self.scoretableflags = Common.scoretableflags.showTeamCaps
		# Capture's mode type, so the spawn map offers mobile spawn points
		self.gamemodetype = GamePlay.gmtCapture

		# bot deaths show in the kill feed and score like player deaths
		self.botkillmessages = 1
		self.scorebotdeaths = 1

		# players keep their cash between maps (see KeepCash)
		self.keepcash = 1
		self.cashkept = 0
		self.cashapplied = None		# players whose cash we've set (KeepCash)
		self.lastkeepcash = 0
		self.lastgoalcheck = 0
		# no money benefactor
		self.supports_moneyspirit1 = False
		# the third team, everyone's enemy
		self.teams.append(Team("Team White", 3, 3))

		# the mode's state, for its one round
		self.zonecentre = None
		self.zoneradius = ZONE_RADIUS
		self.zonemarker = 0
		self.zoneringmarkers = []
		self.hotzonemarkers = []
		self.cmdmarkers = {}		# team pid -> commander's Zone marker
		self.cmdhotmarkers = {}		# team pid -> commander's Hot Zone marker
		self.hotzonecentre = None
		self.mapname = ""			# key into MAPS
		self.mapspawns = {}			# team id -> { spawn group : points }, from the map XML
		self.basecentres = {}		# team id -> its base centre, or None (BaseCentre)
		self.buildcount = 0
		self.lastbuiltcheck = 0
		self.lastbotbalance = 0
		self.shuttlegroups = {}		# team id -> shuttle pilot's group, or None
		self.teamareas = {}			# team id -> the area its squads are on, or None
		self.padblocked = {}		# team id -> since when a vehicle has kept its shuttle off its pad
		self.padwait = {}			# team id -> (x, z) middle of the area its bots wait in beside its shuttle's pad
		self.shuttlepads = {}		# team id -> shuttle pad (x, z, heading), or None
		self.lastbotreturn = 0
		self.squadserial = 0		# squads made this round
		self.zonescan = None		# (game time, in Zone by team, in Hot Zone, soldiers on foot in Zone), see ZoneScan
		self.leader = None			# team holding the Zone alone, or None
		self.holdtime = 0			# ms since the last Zone tick
		self.lastticktime = 0
		self.sentzonestate = {}		# team pid -> Zone count last sent to the HUD
		self.sentleaderstate = 0	# leader state last sent to the HUD
		self.roundstarttime = None	# seeds the Hot Zone's path
		self.lastmarkermove = 0
		self.builtitems = []
		self.builtintact = []		# pieces seen with health left
		self.builtdestroyed = {}	# piece -> when its health ran out
		self.builtvehicles = []
		self.builtowner = {}		# built thing -> who built it
		self.builtpiece = {}		# built thing -> its BUILDABLE name
		self.ladders = {}			# structure -> its ladder
		self.builtorder = []		# oldest first, for undo
		self.destroyedvehicles = []	# emplacements reported destroyed
		self.risingitems = {}		# piece -> its rise (start, x, y, z, rotation, depth, heading)
		self.pendingvehicles = {}	# placeholder -> emplacement waiting to appear
		self.lastbuild = {}			# game main -> time of last build
		self.bots = {}				# bot game main -> (group, x, y, z, rotation) of its spawn slot
		self.squads = {}			# (team id, "pad" or "walk") -> the squad new bots join: id, group, count, closed
		self.botsquad = {}			# waiting bot game main -> its squad id
		self.flownsquads = {}		# squad id -> True once a shuttle took off with it
		self.botscreated = False	# made once a human has spawned
		self.botteam = {}			# bot game main -> team id
		self.botslot = {}			# bot game main -> spawn slot
		self.botnames = {}			# (team id, bot slot, "shuttle", "gunship" or "car") -> its name for the whole round
		self.basewait = {}			# bot game main -> when it started waiting at its base
		self.boarding = {}			# waiting bot game main -> its walk to a helicopter: vehicle, order record, pilot, since
		self.waitspots = {}			# waiting bot game main -> (spot x, z, when it was sent there, sent by a route)
		self.calledoff = {}			# helicopter -> when a bot on its way into it was last called off
		self.shuttles = {}			# team id -> its shuttle's state
		self.gunship = None			# the bot attack helicopter: vehicle, team, crew, stage ...
		self.nextgunship = 0		# when the next one may come, 0 until the bots are made
		self.cars = {}				# team id -> its bot armoured car: vehicle, team, driver, stage ... (CarTick)
		self.nextcar = 0			# when the next one may come, 0 until the bots are made
		self.carturn = 0			# team id that sends the next one, 0 before the first
		self.carrest = {}			# team id -> when it may answer a player's armour again
		self.armour = {}			# armoured vehicle a player drives -> (since, team pid)
		self.gunners = {}			# bot game main at a gun of BOT_GUNNER_GUNS -> its vehicle, gun, target ... (GunnerTick)
		self.boats = {}				# team id -> its bots' boat: vehicle, team, driver, stage ... (BoatTick)
		self.boatgroups = {}		# team id -> its driver's group, or None
		self.boatshort = {}			# team id -> since when it has been short of bots
		self.boatrest = {}			# team id -> when its next boat may come
		self.oldboats = {}			# landed boat a player was in -> when it was last seen with one
		self.cargroups = {}			# team id -> its driver's group, or None
		self.riders = {}			# bot game main -> the human's helicopter it's riding in
		self.dropping = {}			# bot game main -> its jump from a helicopter
		self.unlocking = {}			# helicopter bots were let out of -> True, until UnlockTick has seen it empty
		self.passengers = {}		# game main riding with a human transport pilot -> vehicle, soldier, pilot, got in outside the Zone
		self.stingerbots = {}		# bot game main carrying a Stinger -> [the Stinger once found, the aircraft it is locked on, its spare missiles held back, when it gets one of them, its last missile]
		self.seatasked = {}		# human game main -> the count of its item requests when last looked at (SeatTick)
		self.flares = {}		# flare in the air near a player's aircraft -> when it was first seen (StingerTick)
		self.drops = []				# loads dropped in the Zone, until they are paid (PilotPayTick)
		self.mobilespawned = {}		# mobile spawn vehicle -> bots spawned there
		self.leaving = {}			# bot game main -> when it left for good
		self.slotstats = {}			# (team id, bot slot) -> (score, kills, deaths) not yet given to a bot
		self.lastasleep = 0			# last time every bot was asleep
		self.fireteams = {}			# player's game main -> their squad: soldier, team, bots, holding fire
		self.waking = {}			# game main of a squad's bot told to open fire, or near a kill -> see Wake
		self.attackwait = {}		# bot that starts an attack -> since when it looks for its enemy
		self.followers = {}			# bot game main in a squad -> leader, soldier, state
		self.sentsquads = {}		# bot game main in a squad -> what its player's HUD was last sent (SendSquads)
		self.gestures = {}			# player's game main -> (soldier, its count of gestures)
		self.trucks = {}			# truck a player drives or bots are in -> [its position, when it last moved] (ParkedTick)
		self.patrol = {}			# Zone bot game main -> its patrol order (PatrolTick)
		self.ground = None			# the fences on this map (PatrolOrder)
		self.jobs = {}				# Zone bot game main -> "hold", "attack" or "contest" (PlanTeams)
		self.teamplans = {}			# team id -> (state, the leading team's pid if this team is behind, else None)
		self.lastplan = 0
		self.newstate = {}			# team id -> a state seen once, not yet taken (PlanTeams)
		self.drills = {}			# drill item -> { team id, tools (s), state idle/running/cooling, since }
		self.truckload = {}			# toolkit truck -> seconds of tools aboard; a truck not listed is full
		self.lastdrilltick = 0
		self.hotglide = None		# (from x, z, to x, z, end time) of the Hot Zone's current free glide
		self.lasthotmove = 0


	def ConfigureForMap(self, gamemap) :

		res = TeamGameMode.ConfigureForMap(self, gamemap)
		if res : return res

		self.mapname = gamemap.resourcename

		# spawn groups from the map XML's King Of The Hill block, or the map's own spawn points in MAPS
		for team in self.teams :
			spawngroups = gamemap.GetSpawnGroups(self.modename, team.tid)
			points = KingOfTheHillZone.TeamSpawnPoints(self.mapname, team.tid)
			if points :
				spawngroups = { "MAPS" : [ MapLoader.SpawnPoint(pos, heading) for pos, heading in points ] }
			if spawngroups :
				self.mapspawns[team.tid] = spawngroups
				LOG("KingOfTheHill: team %d spawns at the map's %s" % (team.tid, ", ".join([ "'%s' (%d points)" % (name, len(points)) for name, points in spawngroups.items() ])))
			else :
				LOG("KingOfTheHill: map '%s' has no King Of The Hill spawn group for team %d; it can't spawn here" % (self.mapname, team.tid))

		# no map editor vehicles: vehicles only come from terminals
		mapvehicles = [ thing for thing in self.items_vehicles if isinstance(thing, MapInfos.VehicleInfo) ]
		self.items_vehicles = [ thing for thing in self.items_vehicles if not isinstance(thing, MapInfos.VehicleInfo) ]
		LOG("KingOfTheHill: %d map vehicles left out, %d other map items kept" % (len(mapvehicles), len(self.items_vehicles)))

		return None


	def StartNextRound(self) :
		# the server owner's settings file (KingOfTheHillZone.SETTINGS_FILE)
		for line in KingOfTheHillZone.LoadSettings() :
			LOG("KingOfTheHill: " + line)

		TeamGameMode.StartNextRound(self)

		# the Zone centre for this map, or the middle of the game area
		self.zonecentre = KingOfTheHillZone.ZoneCentre(self.mapname)
		self.zoneradius = KingOfTheHillZone.ZoneRadius(self.mapname)
		LOG("KingOfTheHill: Zone at (%f,%f,%f), radius %f" % (self.zonecentre.x, self.zonecentre.y, self.zonecentre.z, self.zoneradius))

		for team in self.teams :
			team.spawngroups = { "_mobile" : list() }
			team.spawngroups.update(self.mapspawns.get(team.tid, {}))

			# reset the HUD's Zone counts
			tm = Property.CAccess(team.pid)
			tm.Lock()
			tm.caps = 0
			tm.winner_loser = 0
			tm.Unlock()

		# each team's base and shuttle pad
		self.basecentres = {}

		# each team's shuttle pad
		self.shuttlepads = {}
		for team in self.teams :
			self.shuttlepads[team.tid] = self.FindShuttlePad(team)

		# the Hot Zone's path is seeded on the first tick, once Server.py has set the round start time
		self.hotzonecentre = self.zonecentre

		# reset the HUD's leader state
		gs = Property.CAccess(Common.gamestatepid)
		gs.Lock()
		gs.winnerteam = 0
		gs.Unlock()

		self.CreateZoneMarker()


	#
	# The Zone: every tick works out who leads it; at each Zone tick the leader scores and everyone
	# in the Zone is paid.
	#

	def CheckTargets(self, gametime) :

		self.KeepCash(gametime)
		self.DrillTick(gametime)
		self.MoveHotZone(gametime)
		self.CheckBuiltItems(gametime)
		self.MoveRisingItems(gametime)
		self.SpawnPendingVehicles(gametime)
		if not self.botscreated and KingOfTheHillZone.BOT_TEAM_SIZE > 0 and self.HumanHasSpawned() :
			self.botscreated = True
			self.CreateBots()
		self.BalanceBots(gametime)
		self.LeavingTick(gametime)
		self.BotReturnTick(gametime)

		if not self.lastticktime :
			self.lastticktime = gametime
			return

		# the Zone is counted every ZONE_SCAN_TIME, not every tick; holdtime still adds the real time passed
		if 0 <= gametime - self.lastticktime < ZONE_SCAN_TIME :
			return

		elapsed = gametime - self.lastticktime
		self.lastticktime = gametime

		inzone, hot, counts, leader = self.ZoneCounts(gametime)

		if leader is not self.leader :
			self.leader = leader
			if leader :
				Common.SendGlobalMessage("%s holds the Zone" % Util.ColouredName(leader))
			elif max(counts.values()) > 0 :
				Common.SendGlobalMessage("The Zone is contested")
			else :
				Common.SendGlobalMessage("The Zone is empty")

		# the Zone tick: the leader scores, and everyone in the Zone is paid

		self.holdtime += elapsed
		if self.holdtime >= HOLD_TIME :
			self.holdtime -= HOLD_TIME
			if leader :
				self.CaptureScore(leader.pid, 1)
				LOG("KingOfTheHill: %s scores, now %d points" % (leader.name, Property.CAccess(leader.pid).caps))
			for players in inzone.values() :
				for gmpid in players :
					inhot = gmpid in hot
					cash = KingOfTheHillZone.ZONE_CASH
					if inhot :
						cash = KingOfTheHillZone.HOT_ZONE_CASH
					Common.AddCash(gmpid, cash)
					self.MoneyNotice(gmpid, cash, inhot and "for holding the Hot Zone" or "for holding the Zone", ZONE_MONEY_SOUND)

		self.SendZoneState(counts)


	def ZoneScan(self, gametime) :
		# One pass over every game main, kept for ZONE_SCAN_TIME: (game time, in Zone by team pid, in Hot Zone,
		# soldier -> (game main, team pid, position, human) for those on foot). It is the only check whose
		# cost grows with the bots, so it isn't done every tick.
		if self.zonescan and 0 <= gametime - self.zonescan[0] < ZONE_SCAN_TIME :
			return self.zonescan
		# every player and bot with a living soldier in the Zone, by team, and those of them in the Hot Zone

		inzone = {}
		for team in self.teams :
			inzone[team.pid] = []
		hot = []
		onfoot = {}
		humans = self.cid2gm.values()
		cardrivers = [ s["driver"] for s in self.cars.values() ]

		for gmpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
			if DI.getFCC(gmpid) != DI.T_GAMEMAIN : continue
			if gmpid in cardrivers : continue		# extra, so they don't count
			gm = Property.CAccess(gmpid)
			pos = KingOfTheHillZone.LivingSoldierPosition(gm)
			if pos is None or not KingOfTheHillZone.InZone(pos, self.zonecentre, self.zoneradius) : continue
			if inzone.has_key(gm.team) :
				inzone[gm.team].append(gmpid)
				if KingOfTheHillZone.InZone(pos, self.hotzonecentre, HOT_ZONE_RADIUS) :
					hot.append(gmpid)
			if not GameUnitSoldier.CurrentVehicle(gm.soldierunit) :
				onfoot[gm.soldierunit] = (gmpid, gm.team, pos, gmpid in humans)

		self.zonescan = (gametime, inzone, hot, onfoot)
		return self.zonescan


	def ZoneCounts(self, gametime) :
		# (in Zone by team pid, in Hot Zone, count by team pid, leading team or None): a player in the Hot Zone
		# counts 2, anyone else in the Zone 1; the leader has the highest count, with no tie
		inzone, hot = self.ZoneScan(gametime)[1:3]
		counts = {}
		for team in self.teams :
			counts[team.pid] = len(inzone[team.pid]) + len([ g for g in inzone[team.pid] if g in hot ])
		most = max(counts.values())
		leaders = [ team for team in self.teams if counts[team.pid] == most ]
		leader = None
		if most > 0 and len(leaders) == 1 :
			leader = leaders[0]
		return inzone, hot, counts, leader


	def SendZoneState(self, counts) :
		# the HUD reads the Zone counts and the leader from these; only sent on a change

		for team in self.teams :
			value = KingOfTheHillZone.ContributionToField(counts[team.pid])
			if self.sentzonestate.get(team.pid) != value :
				self.sentzonestate[team.pid] = value
				tm = Property.CAccess(team.pid)
				tm.Lock()
				tm.winner_loser = value
				tm.Unlock()

		leadertid = 0
		if self.leader :
			leadertid = self.leader.tid
		leaderstate = KingOfTheHillZone.PackLeaderState(leadertid, self.holdtime // 1000 + 1)
		if self.sentleaderstate != leaderstate :
			self.sentleaderstate = leaderstate
			gs = Property.CAccess(Common.gamestatepid)
			gs.Lock()
			gs.winnerteam = leaderstate
			gs.Unlock()


	def MapGoalsAchieved(self, gametime) :
		# Server.GameTick asks every tick; every GOAL_CHECK_TIME is enough
		if 0 <= gametime - self.lastgoalcheck < GOAL_CHECK_TIME :
			return 0
		self.lastgoalcheck = gametime

		res = TeamGameMode.MapGoalsAchieved(self, gametime)
		if res : return res

		# capturelimit is 0 (none) by default; the time limit ends the round
		serverconfig = Property.CAccess(self.serverconfigpid)

		res = self.CapturelimitReached(serverconfig)
		if res : return res

		res = self.TimelimitReached(serverconfig, gametime)
		if res : return res

		return 0


	def WinnerTeam(self, how) :

		winnerteam = None

		if how == 4 :
			# someone hit the capture limit: the team with the most points wins
			caps = [ Property.CAccess(team.pid).caps for team in self.teams ]
			winnerteam = self.teams[caps.index(max(caps))]

		elif how == 1 :
			# time's up: most points wins, a tie means no winner
			caps = [ Property.CAccess(team.pid).caps for team in self.teams ]
			most = max(caps)
			if caps.count(most) == 1 :
				winnerteam = self.teams[caps.index(most)]

		if winnerteam :
			return winnerteam.tid

		return 0


	#
	# Zone markers and the Hot Zone: a goal item in the middle carries the waypoint, rings of them draw
	# the Zone and the Hot Zone on the map, and commander markers show both. The Hot Zone wanders inside
	# the Zone; a running drill pulls it.
	#

	def CreateZoneMarker(self) :
		# the centre marker
		self.zonemarker = Util.CreateMarkerItem("KingOfTheHill Zone", ZONE_MARKER_ITEM, self.zonecentre)

		self.zoneringmarkers = Util.CreateRing("Zone", self.zonecentre, self.zoneradius, ZONE_RING_MARKERS)
		self.hotzonemarkers = Util.CreateRing("Hot Zone", self.hotzonecentre, HOT_ZONE_RADIUS, HOT_ZONE_RING_MARKERS)

		self.CreateCommanderMarkers()


	def CreateCommanderMarkers(self) :
		# markers on the Zone, the Hot Zone and each team's own base: a label on the screen of the team's players
		bases = 0
		# commander markers on the Zone and the Hot Zone, seen only by each team's commander
		for team in self.teams :
			base = self.BaseCentre(team)
			if base and Util.CreateCommanderMarker(team, "Base", BASE_MARKER_KIND, base) :
				bases += 1
			pid = Util.CreateCommanderMarker(team, "Zone", ZONE_MARKER_KIND, self.zonecentre)
			if pid :
				self.cmdmarkers[team.pid] = pid
			pid = Util.CreateCommanderMarker(team, "Hot Zone", HOT_ZONE_MARKER_KIND, self.hotzonecentre)
			if pid :
				self.cmdhotmarkers[team.pid] = pid
		LOG("KingOfTheHill: commander markers placed: Zone %d of %d, Hot Zone %d of %d, Base %d of %d" % (len(self.cmdmarkers), len(self.teams), len(self.cmdhotmarkers), len(self.teams), bases, len(self.teams)))


	def CreateWaypoints(self, gmpid) :
		TeamGameMode.CreateWaypoints(self, gmpid)

		# a Zone waypoint for everyone (the compass flag)
		target = self.zonecentre
		if self.zonemarker :
			target = self.zonemarker
		Common.AddWaypoint(gmpid, target, 0, "Zone", GamePlay.wptypeTarget)

		# and one on the player's own base
		gm = Property.CAccess(gmpid)
		for team in self.teams :
			base = gm.team == team.pid and self.BaseCentre(team)
			if base :
				Common.AddWaypoint(gmpid, base, team.pid, "Base", GamePlay.wptypeTeamBase)


	def MoveHotZone(self, gametime) :
		# until a drill runs the Hot Zone keeps to its seeded path; the markers follow every HOT_ZONE_MARKER_TIME
		if self.roundstarttime is None :
			gs = Property.CAccess(Common.gamestatepid)
			self.roundstarttime = gs.gamestarttime
			# the HUD finds the Zone by the map's display name, so for a map in MAPS these must match
			LOG("KingOfTheHill: map '%s', game state map '%s', the HUD finds '%s'" % (self.mapname, gs.gamemap_mapresource, KingOfTheHillZone.MapFromName(gs.gamemap_mapname)))

		self.MoveHotZoneFree(gametime)

		if gametime - self.lastmarkermove >= HOT_ZONE_MARKER_TIME :
			self.lastmarkermove = gametime
			for i, pid in enumerate(self.hotzonemarkers) :
				p = KingOfTheHillZone.RingPoint(self.hotzonecentre, HOT_ZONE_RADIUS, i, len(self.hotzonemarkers))
				Item.SetPosition(pid, p.x, p.y, p.z, 0.0, 0.0, 0.0, 1.0)
			# each team's commander Hot Zone marker follows too
			for pid in self.cmdhotmarkers.values() :
				if MsgSys.PropertyExists(pid) :
					tg = Property.CAccess(pid)
					tg.Lock()
					Util.SetMarkerPosition(tg, self.hotzonecentre)
					tg.Unlock()


	def MoveHotZoneFree(self, gametime) :
		# Once a drill has run, the server moves the Hot Zone itself: towards the running drills (the point
		# between them if there are several), or gliding to a random spot as before. The HUD then reads it
		# from its team's commander marker.
		elapsed = max(0, gametime - self.lasthotmove)
		self.lasthotmove = gametime
		h = self.hotzonecentre
		limit = self.zoneradius - HOT_ZONE_RADIUS		# the whole Hot Zone stays inside the Zone
		running = self.RunningDrills()
		if running :
			self.hotglide = None
			tx = sum([ r[1] for r in running ]) / len(running)
			tz = sum([ r[2] for r in running ]) / len(running)
			tx, tz = self.InsideZone(tx, tz, limit)
			d = math.hypot(tx - h.x, tz - h.z)
			step = DRILL_PULL_SPEED * elapsed / 1000.0
			if d > step :
				tx, tz = h.x + (tx - h.x) * step / d, h.z + (tz - h.z) * step / d
			self.hotzonecentre = KingOfTheHillZone.GroundPoint(tx, tz)
			return
		if not HOT_ZONE_MOVE_TIME :
			self.hotzonecentre = self.zonecentre
			return
		if not self.hotglide or gametime >= self.hotglide[4] :
			# the next glide starts where the Hot Zone is
			sea = KingOfTheHillZone.SeaLevel(self.mapname)
			a = self.LosingSide()
			for i in range(20) :
				r = limit * math.sqrt(random.random())
				x, z = self.zonecentre.x + r * math.sin(a), self.zonecentre.z + r * math.cos(a)
				if sea is None or sgp.HeightAt(x, z) >= sea :
					break
				a = a + random.uniform(-0.5, 0.5)
			self.hotglide = (h.x, h.z, x, z, gametime + HOT_ZONE_MOVE_TIME)
		x, z = self.HotGlideAt(gametime)
		self.hotzonecentre = KingOfTheHillZone.GroundPoint(x, z)


	def LosingSide(self) :
		# a random direction from the Zone's middle, in the half towards the base of the team with the fewest points; one
		# of them if two have the fewest, any direction while all have the same
		caps = [ (Property.CAccess(team.pid).caps, team) for team in self.teams ]
		fewest = min([ c for c, team in caps ])
		last = [ team for c, team in caps if c == fewest ]
		team = random.choice(last)
		base = len(last) < len(caps) and self.BaseCentre(team)
		if not base :
			return random.random() * 2 * math.pi
		LOG("KingOfTheHill: the Hot Zone goes to %s's side, %d points" % (team.name, fewest))
		return math.atan2(base.x - self.zonecentre.x, base.z - self.zonecentre.z) + random.uniform(-0.5, 0.5) * math.pi


	def HotGlideAt(self, t) :
		ax, az, bx, bz, end = self.hotglide
		f = 1.0 - min(1.0, max(0.0, float(end - t) / HOT_ZONE_MOVE_TIME))
		return ax + (bx - ax) * f, az + (bz - az) * f


	def HotZoneAt(self, t) :
		if self.hotglide and not self.RunningDrills() :
			x, z = self.HotGlideAt(t)
			return KingOfTheHillZone.GroundPoint(x, z)
		return self.hotzonecentre		# a drill is pulling it


	def InsideZone(self, x, z, limit) :
		# the spot, moved towards the Zone centre until it's within limit of it
		c = self.zonecentre
		d = math.hypot(x - c.x, z - c.z)
		if d > limit and d > 0 :
			x, z = c.x + (x - c.x) * limit / d, c.z + (z - c.z) * limit / d
		return x, z


	#
	# Players: their commands, cash, kill money and spawns.
	#

	def OnPlayerCommand(self, gmpid, args) :
		# handles a player's "!rcon" command; True if it was ours
		if args and args[0].lower() == "undo" :
			self.Undo(gmpid)
			return True
		if args and args[0].lower() == "drop" :
			self.PilotDrop(gmpid)
			return True
		if args and args[0].lower() == "drill" :
			self.StartDrill(gmpid)
			return True
		if not args or args[0].lower() != "build" :
			return False
		piece, turn = "", 0
		if len(args) > 1 :
			piece = args[1].lower()
		if len(args) > 2 and args[2].isdigit() :
			turn = int(args[2]) % 360
		square = None
		if len(args) > 4 and args[3].isdigit() and args[4].isdigit() :
			square = int(args[3]), int(args[4])
		self.Build(gmpid, piece, turn, square)
		return True


	def KeepCash(self, gametime) :
		# New players get their saved cash, and everyone's cash is saved every CASH_SAVE_INTERVAL.
		# After a map change, players keep what they had.
		global cashdirty, lastcashsave
		if 0 <= gametime - self.lastkeepcash < CASH_CHECK_TIME :
			return
		self.lastkeepcash = gametime
		store = CashStore()
		if self.cashapplied is None :
			self.cashapplied = []
			if self.cashkept :
				self.cashapplied = list(self.cid2gm.values())
		for gmpid in self.cid2gm.values() :
			gm = Property.CAccess(gmpid)
			name = GamePlay.GetPlayerName(gmpid)
			if not gm or not name or "\t" in name or "\n" in name :
				continue
			key = name.lower()
			if not gmpid in self.cashapplied :
				self.cashapplied.append(gmpid)
				if store.has_key(key) :
					gm.Lock()
					gm.cash = store[key][1]
					gm.Unlock()
					LOG("KingOfTheHill: cash: '%s' gets their saved $%d" % (name, store[key][1]))
				else :
					LOG("KingOfTheHill: cash: '%s' is new and starts with $%d" % (name, gm.cash))
			if store.get(key) != (name, gm.cash) :
				store[key] = (name, gm.cash)
				cashdirty = True
		if cashdirty and (gametime - lastcashsave >= CASH_SAVE_INTERVAL or gametime < lastcashsave) :
			if SaveCashStore() :
				cashdirty = False
			lastcashsave = gametime


	def HandleScore(self, fromplayer, toplayer, weaponname) :
		# a destroyed emplacement stops counting straight away
		if toplayer in self.builtvehicles and not toplayer in self.destroyedvehicles :
			self.destroyedvehicles.append(toplayer)
			LOG("KingOfTheHill: built emplacement %x destroyed" % toplayer)
		# tell the killer what the base game paid; CAccess is a snapshot, so re-read the kill count
		fromgm = fromplayer and Property.CAccess(fromplayer)
		kills = fromgm and fromgm.kills
		res = TeamGameMode.HandleScore(self, fromplayer, toplayer, weaponname)
		aftergm = fromgm and Property.CAccess(fromplayer)
		if aftergm and aftergm.kills > kills :
			acct = Property.CAccess(self.accountingpid)
			money = acct.kill
			if aftergm.kills % 3 == 0 :
				money += acct.three_kills
			# the kill money is paid twice when the killer or the victim is in the Hot Zone
			hot = self.InHotZone(fromplayer) or self.InHotZone(toplayer)
			if hot and acct.kill > 0 :
				Common.AddCash(fromplayer, acct.kill)
				money += acct.kill
			if money > 0 :
				self.MoneyNotice(fromplayer, money, "for killing %s%s" % (GamePlay.GetPlayerName(toplayer), hot and " in the Hot Zone" or ""))
			self.CrewNotice(fromplayer, toplayer, aftergm)
			self.WakeNear(toplayer, default.CurrentTime())
		return res


	def CrewNotice(self, fromplayer, toplayer, fromgm) :
		# tells the players in the killer's vehicle what the base game paid them for the kill
		vpid = GameUnitSoldier.CurrentVehicle(fromgm.soldierunit)
		if not vpid :
			return
		acct = Property.CAccess(self.accountingpid)
		money = acct.kill
		if fromgm.kills % 3 == 0 :
			money += acct.three_kills
		money = int(money * advanced_serverconfig["passengerdestruct_percentage"])
		if money <= 0 :
			return
		who = GameUnitVehicle.GetDriver(vpid) == fromplayer and "driver" or "gunner"
		for gmpid in self.cid2gm.values() :
			gm = Property.CAccess(gmpid)
			if gmpid != fromplayer and gm and GameUnitSoldier.CurrentVehicle(gm.soldierunit) == vpid :
				self.MoneyNotice(gmpid, money, "for your %s killing %s" % (who, GamePlay.GetPlayerName(toplayer)))


	def InHotZone(self, gmpid) :
		# the player's soldier (or its vehicle) is in the Hot Zone
		gm = gmpid and DI.getFCC(gmpid) == DI.T_GAMEMAIN and Property.CAccess(gmpid)
		sp = gm and gm.soldierunit
		pos = sp and MsgSys.PropertyExists(sp) and Util.UnitPosition(sp)
		return bool(pos) and KingOfTheHillZone.InZone(pos, self.hotzonecentre, HOT_ZONE_RADIUS)


	def MoneyNotice(self, gmpid, amount, why, sound = MONEY_SOUND) :
		# "+$" chat line and a coin for a human
		if gmpid in self.cid2gm.values() :
			Common.SendMessage(gmpid, "+$%d %s" % (amount, why), sound)


	def RespawnPlayer(self, gmpid, preferredgoal) :
		# a player who picked a mobile spawn point on the spawn map spawns there
		gm = Property.CAccess(gmpid)
		team = gm and self.tpid2team.get(gm.team)
		if not team :
			return False

		if preferredgoal :
			itemtype, itemsubtype = Item.GetType(preferredgoal)
			if itemtype == "simo" :
				vpid = Item.GetOwner(preferredgoal)
				splist = [ msp for msp in team.spawngroups.get("_mobile", []) if msp.vehiclepid == vpid ]
				if splist :
					spawngroups = { "_mobile" : splist }
					if GameUnitVehicle.IsMovingSpawn(vpid) :
						return self.RespawnAtMovingSpawn(gmpid, vpid, spawngroups)
					return self.RespawnFromSpawngroups(gmpid, spawngroups)
				LOG("KingOfTheHill: %s picked %x, not a mobile spawn point of their team; spawning at base" % (GamePlay.GetPlayerName(gmpid), vpid))

		base = {}
		for name, splist in team.spawngroups.items() :
			if name != "_mobile" and splist :
				base[name] = splist
		return self.RespawnFromSpawngroups(gmpid, base)


	#
	# Building: "!rcon build <name>" or the "]" menu, and "!rcon undo".
	# Pieces rise out of the ground over BUILD_TIME; emplacements appear after it.
	#

	def Build(self, gmpid, piece, turn = 0, square = None) :
		# turn: degrees clockwise from the way the player looks; with a grid square (BuildSquare), from the map's own direction
		if not BUILDABLE.has_key(piece) :
			Common.SendMessage(gmpid, "Build what? !rcon build %s" % "|".join(sorted(BUILDABLE.keys())))
			return
		if BUILDABLE[piece][0] == "drill" and not KingOfTheHillZone.DRILL_ENABLED :
			Common.SendMessage(gmpid, "Drills are off on this server.")
			return

		gm = Property.CAccess(gmpid)
		soldierpid = gm and gm.soldierunit
		if not soldierpid or GameUnitSoldier.IsDead(soldierpid) or GameUnitSoldier.CurrentVehicle(soldierpid) :
			Common.SendMessage(gmpid, "You can only build on foot")
			return

		now = default.CurrentTime()
		if self.lastbuild.has_key(gmpid) and now - self.lastbuild[gmpid] < BUILD_COOLDOWN :
			Common.SendMessage(gmpid, "Wait a moment before building again")
			return

		kind, definition, distance, depth = BUILDABLE[piece]
		cost = KingOfTheHillZone.BuildPrice(piece)
		limit = KingOfTheHillZone.BuildLimit(kind)
		if self.BuiltCount(gmpid, kind) >= limit :
			kinds = kind
			if limit != 1 :
				kinds += "s"
			Common.SendMessage(gmpid, "Build limit reached: you already have %d %s standing" % (limit, kinds))
			return
		if gm.cash < cost :
			Common.SendMessage(gmpid, "Not enough cash: a %s costs $%d" % (piece, cost))
			return

		spot = KingOfTheHillZone.BuildSpot(soldierpid, piece)
		if not spot :
			LOG("KingOfTheHill: build: no position found for soldier %x" % soldierpid)
			return
		x, z, fx, fz = spot
		if square :
			gx, gz = square[0] / float(KingOfTheHillZone.BUILD_GRID), square[1] / float(KingOfTheHillZone.BUILD_GRID)
			if math.hypot(gx - x, gz - z) > KingOfTheHillZone.BUILD_GRID_REACH :
				gx, gz = [ v / float(KingOfTheHillZone.BUILD_GRID) for v in KingOfTheHillZone.BuildSquare(x, z) ]
			x, z, fx, fz = gx, gz, 0.0, 1.0
		floor = KingOfTheHillZone.BuildFloor(soldierpid)
		y = KingOfTheHillZone.BuildHeight(x, z, floor)
		if kind == "emplacement" and floor and y - sgp.HeightAt(x, z) > KingOfTheHillZone.BUILD_STAND_FLOOR :
			Common.SendMessage(gmpid, "Stands can only be built on the ground")
			return
		team = self.tpid2team.get(gm.team)
		if kind == "drill" :
			if not team or self.StandingDrill(team) :
				Common.SendMessage(gmpid, "Your team already has a drill")
				return
			if math.hypot(x - self.zonecentre.x, z - self.zonecentre.z) > self.zoneradius :
				Common.SendMessage(gmpid, "A drill must stand inside the Zone")
				return
		heading, (qx, qy, qz, qw) = KingOfTheHillZone.BuildRotation(fx, fz, turn)

		self.buildcount += 1
		name = "KingOfTheHill Build %d" % self.buildcount
		if kind == "drill" :
			name = "KingOfTheHill Drill %d %d" % (team.tid, self.buildcount)		# the HUD finds its team's drill by this name
		if kind == "emplacement" :
			# emplacements are vehicles and can't rise, so a placeholder stands in until they appear
			pid = "pending %d" % self.buildcount
			self.pendingvehicles[pid] = (now + BUILD_TIME, piece, Vector3(x, y, z), (qx, qy, qz, qw), name)
		else :
			# starts underground and rises (MoveRisingItems)
			try :
				pid = Item.createItem(name, definition, x, y - depth, z, 0, 0, 1, qx, qy, qz, qw)
			except Exception, e :
				LOG("KingOfTheHill: build %s '%s' raised %s" % (piece, name, e))
				return
			if not pid :
				LOG("KingOfTheHill: build %s '%s' returned 0" % (piece, name))
				return
			self.builtitems.append(pid)
			self.risingitems[pid] = (now, x, y, z, (qx, qy, qz, qw), depth, heading)
			if kind == "drill" :
				# a "Drill" commander marker on it for its team
				marker = Util.CreateCommanderMarker(team, "Drill", DRILL_MARKER_KIND, Vector3(x, y, z))
				self.drills[pid] = { "team" : team.tid, "tools" : 0.0, "state" : "idle", "since" : now, "marker" : marker }
				self.TellTeam(team, "%s built a drill: fill it with tools from a toolkit truck, then start it from the ] menu" % GamePlay.GetPlayerName(gmpid))

		Util.ChangeCash(gmpid, -cost)
		self.lastbuild[gmpid] = now
		self.builtowner[pid] = gmpid
		self.builtpiece[pid] = piece
		self.builtorder.append(pid)
		LOG("KingOfTheHill: %s built %s %s for $%d at (%f,%f,%f), heading %f" %
			(GamePlay.GetPlayerName(gmpid), piece, Util.BuiltID(pid), cost, x, y, z, heading))


	def MoveRisingItems(self, gametime) :
		for pid, (start, x, y, z, rot, depth, heading) in list(self.risingitems.items()) :
			if not pid in self.builtitems or not MsgSys.PropertyExists(pid) or self.builtdestroyed.has_key(pid) :
				del self.risingitems[pid]
				continue
			risen = 1.0
			if BUILD_TIME > 0 :
				risen = min(1.0, max(0.0, float(gametime - start) / BUILD_TIME))
			Item.SetPosition(pid, x, y - depth * (1.0 - risen), z, rot[0], rot[1], rot[2], rot[3])
			if risen >= 1.0 :
				del self.risingitems[pid]
				self.PlaceLadder(pid, x, y, z, heading)


	def PlaceLadder(self, pid, x, y, z, heading) :
		# once a structure is up, add its ladder
		piece = self.builtpiece.get(pid)
		if not BUILD_LADDERS.has_key(piece) :
			return
		ladder, lx, lz, turn = BUILD_LADDERS[piece]
		a = math.radians(heading)
		ox, oz = lx * math.cos(a) + lz * math.sin(a), -lx * math.sin(a) + lz * math.cos(a)
		qx, qy, qz, qw = default.Euler2Quaternion(heading + turn, 0, 0)
		self.buildcount += 1
		try :
			lpid = Item.createItem("KingOfTheHill Ladder %d" % self.buildcount, ladder, x + ox, y, z + oz, 0, 0, 1, qx, qy, qz, qw)
		except Exception, e :
			LOG("KingOfTheHill: %s ladder '%s' raised %s" % (piece, ladder, e))
			return
		if lpid :
			self.ladders[pid] = lpid
		else :
			LOG("KingOfTheHill: %s ladder '%s' returned 0" % (piece, ladder))


	def RemoveLadder(self, pid) :
		# its ladder goes too
		lpid = self.ladders.pop(pid, 0)
		if lpid and MsgSys.PropertyExists(lpid) :
			Item.deleteItem(lpid)


	def SpawnPendingVehicles(self, gametime) :
		for token, (due, piece, pos, rot, name) in list(self.pendingvehicles.items()) :
			if gametime < due :
				continue
			del self.pendingvehicles[token]
			gmpid = self.builtowner.pop(token, 0)
			self.builtpiece.pop(token, None)
			index = self.builtorder.index(token)
			kind, definition, distance, depth = BUILDABLE[piece]
			cost = KingOfTheHillZone.BuildPrice(piece)
			try :
				# like the map's own vehicles: neutral, and cleared with the map
				vpid = Common.RespawnVehicle(DI.T_VEHICLE, definition, pos, rot, name)
			except Exception, e :
				LOG("KingOfTheHill: build %s '%s' raised %s" % (piece, name, e))
				vpid = 0
			if not vpid :
				self.builtorder.remove(token)
				Util.ChangeCash(gmpid, cost)
				LOG("KingOfTheHill: build %s '%s' failed, refunded $%d" % (piece, name, cost))
				continue
			self.builtorder[index] = vpid
			self.builtowner[vpid] = gmpid
			self.builtpiece[vpid] = piece
			self.builtvehicles.append(vpid)
			LOG("KingOfTheHill: %s %s is up as %x" % (piece, token, vpid))


	def CheckBuiltItems(self, gametime) :
		# removes destroyed pieces after BUILD_DESTROYED_TIME; items with no health read -1.
		# GetHealthFactor crashes on a missing item, so check PropertyExists first.
		if gametime - self.lastbuiltcheck < BUILD_CHECK_TIME :
			return
		self.lastbuiltcheck = gametime
		for pid in list(self.builtitems) :
			if not MsgSys.PropertyExists(pid) :
				self.builtitems.remove(pid)
				continue
			if self.builtdestroyed.has_key(pid) :
				if gametime - self.builtdestroyed[pid] >= BUILD_DESTROYED_TIME :
					Item.deleteItem(pid)
					self.builtitems.remove(pid)
					self.RemoveLadder(pid)
					LOG("KingOfTheHill: destroyed built item %x removed" % pid)
				continue
			health = ScenarioManager.GetHealthFactor(pid)
			if health > 0.0 :
				if not pid in self.builtintact :
					self.builtintact.append(pid)
			elif pid in self.builtintact :
				self.builtdestroyed[pid] = gametime
				LOG("KingOfTheHill: built item %x destroyed (health %f)" % (pid, health))


	def BuiltCount(self, gmpid, kind) :
		count = 0
		for pid in self.builtorder :
			piece = self.builtpiece.get(pid)
			if self.builtowner.get(pid) == gmpid and piece and BUILDABLE[piece][0] == kind and self.IsStanding(pid) :
				count += 1
		return count


	def IsStanding(self, pid) :
		# goal items' health is read live; emplacements count as destroyed once the engine says so
		if self.pendingvehicles.has_key(pid) :
			return True
		if not MsgSys.PropertyExists(pid) :
			return False
		if pid in self.builtvehicles :
			return not pid in self.destroyedvehicles
		if not pid in self.builtitems or self.builtdestroyed.has_key(pid) :
			return False
		health = ScenarioManager.GetHealthFactor(pid)
		# -1 means the item has no health
		return health > 0.0 or health == -1.0


	def Undo(self, gmpid) :
		# undoes the latest build still standing (destroyed ones aren't refunded)
		pid = 0
		for candidate in reversed(self.builtorder) :
			if self.builtowner.get(candidate) == gmpid and self.IsStanding(candidate) :
				pid = candidate
				break
		if not pid :
			Common.SendMessage(gmpid, "Nothing to undo")
			return

		piece = self.builtpiece[pid]
		cost = KingOfTheHillZone.BuildPrice(piece)
		if self.pendingvehicles.has_key(pid) :
			del self.pendingvehicles[pid]
		elif pid in self.builtvehicles :
			# anyone inside gets out first
			GameUnits.EjectUsers(pid)
			Property.Delete(pid)
			self.builtvehicles.remove(pid)
		else :
			Item.deleteItem(pid)
			self.builtitems.remove(pid)
			self.RemoveLadder(pid)
		self.builtorder.remove(pid)
		del self.builtowner[pid]
		del self.builtpiece[pid]

		refund = int(cost * BUILD_UNDO_REFUND)
		if refund :
			Util.ChangeCash(gmpid, refund)
		Common.SendMessage(gmpid, "Removed your last %s, $%d back" % (piece, refund))
		LOG("KingOfTheHill: %s undid %s %s, refunded $%d" % (GamePlay.GetPlayerName(gmpid), piece, Util.BuiltID(pid), refund))


	#
	# The drill: while it has tools it pulls the Hot Zone towards it. Toolkit trucks bring the tools.
	#

	def DrillTick(self, gametime) :
		if 0 <= gametime - self.lastdrilltick < DRILL_TICK_TIME :
			return
		elapsed = max(0, gametime - self.lastdrilltick)
		self.lastdrilltick = gametime
		self.TruckTick()
		for pid, d in list(self.drills.items()) :
			team = self.TeamByID(d["team"])
			if not self.IsStanding(pid) :
				del self.drills[pid]
				if MsgSys.PropertyExists(pid) :
					Item.SetUserValue(pid, 2, 3)		# destroyed ones stay a while: the HUD drops it now
				self.TellTeam(team, "Your drill is gone")
				if d.get("marker") and MsgSys.PropertyExists(d["marker"]) :
					Property.Delete(d["marker"])
				LOG("KingOfTheHill: drill: %s's drill %x is gone" % (team.name, pid))
				continue
			if d["state"] == "running" :
				d["tools"] = max(0.0, d["tools"] - elapsed / 1000.0)
				if d["tools"] <= 0.0 :
					d["state"], d["since"] = "cooling", gametime
					self.TellTeam(team, "Your drill has stopped: it can be started again in %s" % KingOfTheHillZone.Clock(DRILL_COOLDOWN // 1000))
					LOG("KingOfTheHill: drill: %s's drill %x stops" % (team.name, pid))
			elif d["state"] == "cooling" and gametime - d["since"] >= DRILL_COOLDOWN :
				d["state"] = "idle"
				self.TellTeam(team, "Your drill can be started again")
			self.SendDrillStatus(pid, d, gametime)


	def TruckTick(self) :
		# a toolkit truck with a player aboard: full again at its team's base, and unloads by its team's drill
		trucks = {}
		for gmpid, gm in self.Humans(None, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			team = self.tpid2team.get(gm.team)
			if vpid and team and Util.IsToolTruck(vpid) :
				if not trucks.has_key(vpid) :
					trucks[vpid] = (team, [])
				trucks[vpid][1].append(gmpid)
		for vpid, (team, aboard) in trucks.items() :
			try :
				pos = TupleToVector3(GameUnits.GetExitPosition(vpid))
			except Exception :
				continue
			load = self.truckload.get(vpid, DRILL_TRUCK_LOAD)
			base = self.BaseCentre(team)
			if load < DRILL_TRUCK_LOAD and base is not None and math.hypot(pos.x - base.x, pos.z - base.z) <= BOT_BASE_RADIUS :
				load = DRILL_TRUCK_LOAD
				for gmpid in aboard :
					Common.SendMessage(gmpid, "Your truck is loaded with tools: drive it to your team's drill")
			pid = self.StandingDrill(team)
			if pid and load >= 1 and self.drills[pid]["state"] != "running" :		# no top-up while it runs
				d = self.drills[pid]
				dx, dy, dz = Item.GetPosition(pid)
				give = min(load, DRILL_MAX_RUN - d["tools"])
				if math.hypot(pos.x - dx, pos.z - dz) <= DRILL_TOOL_RANGE and give >= 1 :
					d["tools"] += give
					load -= give
					if d["tools"] >= DRILL_MAX_RUN :
						msg = "Tools delivered: your drill is full (%s). Start it with Start drill in the ] menu, within %d m of it" % (KingOfTheHillZone.DrillLoads(d["tools"]), int(DRILL_TOOL_RANGE * 10))
					else :
						msg = "Tools delivered: your drill has %s. Head back to base to restock, or start it with Start drill in the ] menu" % KingOfTheHillZone.DrillLoads(d["tools"])
					for gmpid in aboard :
						Common.SendMessage(gmpid, msg)
					LOG("KingOfTheHill: drill: %s delivered %d s of tools to %s's drill %x (now %d s), %d s left in the truck" %
						(GamePlay.GetPlayerName(aboard[0]), give, team.name, pid, d["tools"], load))
			self.truckload[vpid] = load


	def SendDrillStatus(self, pid, d, gametime) :
		# The HUD shows its team's drill from the item's third user value (goal items don't use it):
		# state (0 idle, 1 running, 2 resting, 3 gone) + 4 * seconds of tools + 4096 * seconds until it's ready.
		# Sent only when it changes, so about once a second while it runs or rests.
		state = { "idle" : 0, "running" : 1, "cooling" : 2 }[d["state"]]
		ready = 0
		if state == 2 :
			ready = max(0, (DRILL_COOLDOWN - (gametime - d["since"]) + 999) // 1000)
		v = state + 4 * min(1023, int(d["tools"])) + 4096 * min(65535, ready)
		if d.get("sent") != v :
			d["sent"] = v
			Item.SetUserValue(pid, 2, v)


	def StartDrill(self, gmpid) :
		# "!rcon drill" (the build menu's Start drill): starts the team's drill, by a player within DRILL_TOOL_RANGE of it
		gm = Property.CAccess(gmpid)
		team = gm and self.tpid2team.get(gm.team)
		pid = team and self.StandingDrill(team)
		if not pid :
			Common.SendMessage(gmpid, "Your team has no drill")
			return
		pos = None
		if gm.soldierunit and MsgSys.PropertyExists(gm.soldierunit) and not GameUnitSoldier.IsDead(gm.soldierunit) :
			pos = Util.UnitPosition(gm.soldierunit)
		dx, dy, dz = Item.GetPosition(pid)
		if pos is None or math.hypot(pos.x - dx, pos.z - dz) > DRILL_TOOL_RANGE :
			Common.SendMessage(gmpid, "Get within %d m of your drill to start it" % int(DRILL_TOOL_RANGE * 10))
			return
		d = self.drills[pid]
		now = default.CurrentTime()
		if d["state"] == "running" :
			Common.SendMessage(gmpid, "Your drill is already running")
		elif d["state"] == "cooling" :
			Common.SendMessage(gmpid, "Your drill is resting: it can be started in %s" % KingOfTheHillZone.Clock(max(1, (DRILL_COOLDOWN - (now - d["since"])) // 1000)))
		elif d["tools"] < 1.0 :
			Common.SendMessage(gmpid, "Your drill has no tools: bring them with a toolkit truck")
		else :
			d["state"], d["since"] = "running", now
			self.TellTeam(team, "%s started the drill (%s)" % (GamePlay.GetPlayerName(gmpid), KingOfTheHillZone.DrillLoads(d["tools"])))
			LOG("KingOfTheHill: drill: %s started %s's drill %x with %d s of tools" % (GamePlay.GetPlayerName(gmpid), team.name, pid, d["tools"]))


	def StandingDrill(self, team) :
		# the team's drill, or 0
		for pid, d in self.drills.items() :
			if d["team"] == team.tid and self.IsStanding(pid) :
				return pid
		return 0


	def RunningDrills(self) :
		# (team id, x, z) of every running drill
		found = []
		for pid, d in self.drills.items() :
			if d["state"] == "running" and MsgSys.PropertyExists(pid) :
				x, y, z = Item.GetPosition(pid)
				found.append((d["team"], x, z))
		return found


	#
	# Bots top each team up to BOT_TEAM_SIZE players, once a human has spawned.
	#

	def TeamArea(self, team) :
		# the area of the team's squads: its order box is a square round the team's base, its shuttle's pad
		# and the whole Zone; None if it can't be made
		if self.teamareas.has_key(team.tid) :
			return self.teamareas[team.tid]
		c, r = self.zonecentre, self.zoneradius
		xs, zs = [ c.x - r, c.x + r ], [ c.z - r, c.z + r ]
		base, pad = self.BaseCentre(team), self.ShuttlePad(team)
		for p in (base and (base.x, base.z), pad and (pad[1], pad[2])) :
			if p :
				xs.append(p[0])
				zs.append(p[1])
		x0, x1 = min(xs) - BOT_SHUTTLE_BOX_MARGIN, max(xs) + BOT_SHUTTLE_BOX_MARGIN
		z0, z1 = min(zs) - BOT_SHUTTLE_BOX_MARGIN, max(zs) + BOT_SHUTTLE_BOX_MARGIN
		x, z = (x0 + x1) / 2.0, (z0 + z1) / 2.0
		size = max(x1 - x0, z1 - z0) / 2.0
		reach = Util.MapReach(Vector3(x, 0.0, z))
		name = "KingOfTheHill %s Squads" % team.name
		try :
			areaid = GameUnitBotAI.CreateArea(name, size + reach, size + reach, size, size, x, sgp.HeightAt(x, z), z)
			LOG("KingOfTheHill: %s's squad area %s: orders work %g units each way round (%f,%f)" % (team.name, areaid, size, x, z))
		except Exception, e :
			LOG("KingOfTheHill: squad area for %s raised %s" % (team.name, e))
			areaid = None
		self.teamareas[team.tid] = areaid
		return areaid


	def SquadGroup(self, team, kind) :
		# the squad a new bot of the team joins ("pad": waiting for its shuttle, "walk": walking in), a new AI
		# group on the team's area when the last is full or called; None if there's no area
		area = self.TeamArea(team)
		if area is None :
			return None
		key = (team.tid, kind)
		q = self.squads.get(key)
		if kind == "pad" :
			s = self.shuttles.get(team.tid)
			if s and not s.get("seats") and s.get("stage") == "pad" and s.get("vehicle") and not self.ShuttleAboard(s) :
				s["seats"] = self.FreeSeats(s["vehicle"])
			seats = s and s.get("seats") or KingOfTheHillZone.BOT_SQUAD_SEATS.get(BOT_SHUTTLES.get(team.tid), 11)
			size = max(1, seats - KingOfTheHillZone.BOT_SQUAD_SPARE)
		else :
			size = KingOfTheHillZone.BOT_WALK_SQUAD
		if not q or q["closed"] or q["count"] >= size :
			self.squadserial += 1
			name = "KingOfTheHill %s Squad %d" % (team.name, self.squadserial)
			try :
				GameUnitBotAI.CreateGroup(name, area)
			except Exception, e :
				LOG("KingOfTheHill: squad group '%s' raised %s" % (name, e))
				return None
			q = self.squads[key] = { "id" : self.squadserial, "group" : name, "count" : 0, "closed" : False }
			LOG("KingOfTheHill: %s's new %s squad %d, up to %d bots" % (team.name, kind, q["id"], size))
		q["count"] += 1
		return q


	def HumanHasSpawned(self) :
		return len([ gmpid for gmpid, gm in self.Humans() if gm.hasPlayed and gm.soldierunit ]) > 0


	def CreateBots(self) :
		for team in self.teams :
			if KingOfTheHillZone.BoatRoute(self.mapname, team.tid) :
				continue		# they come by boat (BoatTick)
			for i in range(self.BotsWanted(team)) :
				self.AddTeamBot(team, i)


	def BotName(self, team, slot) :
		# the name of the bot in that slot
		key = (team.tid, slot)
		if not self.botnames.has_key(key) :
			self.botnames[key] = Util.BotName(team.tid, self.botnames.values())
		return self.botnames[key]


	def AddTeamBot(self, team, i, place = None) :
		# adds a bot in spawn slot i at place (x, y, z, heading, waits at the base), or where StartPlace puts it; 0 if it can't be made
		name = self.BotName(team, i)
		sx, sy, sz, sheading, atbase = place or self.StartPlace(team)
		squad = self.SquadGroup(team, atbase and "pad" or "walk")
		if not squad :
			return 0
		group = squad["group"]
		equipment, gear = BOT_EQUIPMENT, Util.BotGear()
		try :
			gmpid = Common.AddBot("Soldier", name, sx, sy, sz, group, team.tid, sheading, "", "bloss-nich-nackich", equipment, Util.BotType(gear), gear)
		except Exception, e :
			LOG("KingOfTheHill: bot '%s' raised %s" % (name, e))
			return 0
		if not gmpid :
			LOG("KingOfTheHill: bot '%s' returned 0" % name)
			return 0
		self.bots[gmpid] = group
		self.botteam[gmpid] = team.tid
		self.botslot[gmpid] = i
		if BOT_STINGER in gear :
			self.stingerbots[gmpid] = [0, 0, 0, 0, 0, 0, 0]
		self.TakeSlotStats(gmpid)
		LOG("KingOfTheHill: bot '%s' %x for team %d at (%f,%f,%f) in group '%s', carrying %s" % (name, gmpid, team.tid, sx, sy, sz, group, ", ".join(gear)))
		if atbase :
			self.basewait[gmpid] = default.CurrentTime()
			self.botsquad[gmpid] = squad["id"]
		return gmpid


	def SlotStats(self, gmpid, zero = False) :
		# the bot's (score, kills, deaths); zero = True also clears them
		gm = Property.CAccess(gmpid)
		if not gm :
			return (0, 0, 0)
		stats = (gm.score, gm.kills, gm.deaths)
		if zero and stats != (0, 0, 0) :
			gm.Lock()
			gm.score, gm.kills, gm.deaths = 0, 0, 0
			gm.Unlock()
		return stats


	def AddSlotStats(self, gmpid, stats) :
		if stats == (0, 0, 0) :
			return
		gm = Property.CAccess(gmpid)
		if gm :
			gm.Lock()
			gm.score += stats[0]
			gm.kills += stats[1]
			gm.deaths += stats[2]
			gm.Unlock()


	def TakeSlotStats(self, gmpid) :
		# a new bot takes over the score, kills and deaths of its slot's leaving bot, or those kept for the slot
		key = (self.botteam.get(gmpid), self.botslot.get(gmpid))
		stats = self.slotstats.pop(key, (0, 0, 0))
		for g in self.leaving.keys() :
			if g != gmpid and (self.botteam.get(g), self.botslot.get(g)) == key :
				stats = [ a + b for a, b in zip(stats, self.SlotStats(g, True)) ]
		stats = tuple(stats)
		if stats != (0, 0, 0) :
			self.AddSlotStats(gmpid, stats)
			LOG("KingOfTheHill: bot %x takes over slot %d's score %d, kills %d, deaths %d" % ((gmpid, key[1]) + stats))


	def StartPlace(self, team) :
		# with a shuttle: waits for a ride, made at a random spot in the area beside the pad where waiting bots
		# stroll; otherwise one of the team's spawn points
		base = self.BaseCentre(team)
		if base and self.ShuttlePad(team) :
			centre, size = self.WaitArea(team, base)
			x, z = centre.x + random.uniform(-size, size), centre.z + random.uniform(-size, size)
			dx, dz = Util.Direction(self.zonecentre, Vector3(x, 0.0, z))
			return (x, sgp.HeightAt(x, z), z, math.atan2(-dx, dz), True)		# radians
		return self.BaseSpawnSpot(team) + (False,)


	def ReturnPlace(self, team) :
		# the team's mobile spawn point (with a shuttle, BOT_MOBILE_SPAWN_CHANCE), or StartPlace
		shuttle = self.BaseCentre(team) and self.ShuttlePad(team)
		msp = self.MobileSpawnFor(team)
		if msp and (not shuttle or random.random() < BOT_MOBILE_SPAWN_CHANCE) :
			vpid, pos, d = msp
			return self.MobileSpawnSpot(vpid, pos) + (False,)
		return self.StartPlace(team)


	def BalanceBots(self, gametime) :
		# tops up short teams; a team with too many loses bots waiting at its base
		if not self.botscreated or gametime - self.lastbotbalance < BOT_BALANCE_TIME :
			return
		self.lastbotbalance = gametime
		for team in self.teams :
			bots = self.TeamBots(team)
			missing = self.BotsWanted(team) - len(bots)
			if missing < 0 :
				waiting = [ (since, gmpid) for gmpid, since in self.basewait.items() if self.botteam.get(gmpid) == team.tid ]
				waiting.sort()
				for since, gmpid in waiting[:-missing] :
					del self.basewait[gmpid]
					LOG("KingOfTheHill: bot '%s' %x leaves %s, which has %d humans, from its base" % (GamePlay.GetPlayerName(gmpid), gmpid, team.name, len(self.Humans(team))))
					self.BotLeaves(gmpid, gametime)
			if missing <= 0 or KingOfTheHillZone.BoatRoute(self.mapname, team.tid) and not self.MobileSpawnFor(team) :
				continue		# a boat team's come by boat (BoatTick), or at its mobile spawn point
			# a dead bot's slot gets a fresh bot here, as a returning bot
			for i in self.FreeSlots(team)[:min(missing, 5)] :
				self.AddTeamBot(team, i, self.ReturnPlace(team))


	def FreeSlots(self, team) :
		used = [ self.botslot.get(gmpid) for gmpid in self.TeamBots(team) ]
		return [ i for i in range(KingOfTheHillZone.BOT_TEAM_SIZE) if i not in used ]


	def BotsWanted(self, team) :
		return max(0, KingOfTheHillZone.BOT_TEAM_SIZE - len(self.Humans(team)))


	def TeamBots(self, team) :
		# the team's fighters, not counting those leaving (BotLeaves)
		return [ gmpid for gmpid in self.bots.keys() if self.botteam.get(gmpid) == team.tid and not self.leaving.has_key(gmpid) ]


	def RemoveBot(self, gmpid) :
		# removes a bot for good; what it scored since its slot got a new bot goes to that bot, or is kept for the slot
		key = (self.botteam.get(gmpid), self.botslot.get(gmpid))
		if key[0] is not None and key[1] is not None :
			stats = self.SlotStats(gmpid)
			now = [ g for g in self.bots.keys() if g != gmpid and not self.leaving.has_key(g) and (self.botteam.get(g), self.botslot.get(g)) == key ]
			if now :
				self.AddSlotStats(now[0], stats)
			elif stats != (0, 0, 0) :
				self.slotstats[key] = tuple([ a + b for a, b in zip(self.slotstats.get(key, (0, 0, 0)), stats) ])
		try :
			Common.DeleteGameMain(gmpid)
		except Exception, e :
			LOG("KingOfTheHill: removing bot %x raised %s" % (gmpid, e))
		self.CancelBoarding(gmpid)
		self.LeaveFireteam(gmpid)
		for d in (self.bots, self.botteam, self.botslot, self.basewait, self.waitspots, self.riders, self.dropping, self.leaving, self.patrol, self.jobs, self.botsquad, self.stingerbots, self.gunners) :
			d.pop(gmpid, None)


	def BotLeaves(self, gmpid, gametime) :
		# a living bot is killed; LeavingTick removes it after BOT_LEAVE_DELAY
		self.leaving[gmpid] = gametime
		self.CancelBoarding(gmpid)
		self.LeaveFireteam(gmpid)
		for d in (self.basewait, self.waitspots, self.riders, self.dropping) :
			d.pop(gmpid, None)
		gm = Property.CAccess(gmpid)
		sp = gm and gm.soldierunit
		if sp and MsgSys.PropertyExists(sp) and not GameUnitSoldier.IsDead(sp) :
			GameUnitSoldier.Kill(sp)


	def LeavingTick(self, gametime) :
		for gmpid, since in list(self.leaving.items()) :
			if gametime - since >= BOT_LEAVE_DELAY :
				self.RemoveBot(gmpid)


	def OnPlayerDeath(self, gmpid) :
		# a dead bot leaves; BalanceBots gives its slot a fresh bot
		TeamGameMode.OnPlayerDeath(self, gmpid)
		if self.leaving.has_key(gmpid) :
			return
		if self.bots.has_key(gmpid) :
			leader = self.LeaveFireteam(gmpid)
			if leader :
				Common.SendMessage(leader, "%s is dead (%d in your squad)" % (GamePlay.GetPlayerName(gmpid), len(self.fireteams[leader]["bots"])))
				LOG("KingOfTheHill: bot '%s' %x of %s's squad is dead" % (GamePlay.GetPlayerName(gmpid), gmpid, GamePlay.GetPlayerName(leader)))
			self.CancelBoarding(gmpid)
			for d in (self.basewait, self.waitspots, self.riders, self.dropping) :
				d.pop(gmpid, None)
			self.leaving[gmpid] = default.CurrentTime()


	def BotReturnTick(self, gametime) :
		self.DropTick(gametime)
		self.GunshipFire(gametime)
		self.CarFire(gametime)
		self.GunnerFire(gametime)
		self.FlareTick(gametime)
		self.SeatTick()
		if gametime - self.lastbotreturn < BOT_TICK_TIME :
			return
		self.lastbotreturn = gametime
		if not self.HumanAlive() :
			self.lastasleep = gametime		# bots sleep while no human has a soldier; shuttles and patrols re-order after it
		self.ParkedTick(gametime)
		self.BaseWaitTick(gametime)
		self.RiderTick(gametime)
		self.UnlockTick()
		self.PilotPayTick(gametime)
		self.StingerTick(gametime)
		self.ShuttleTick(gametime)
		self.GunshipTick(gametime)
		self.CarTick(gametime)
		self.GunnerTick(gametime)
		self.BoatTick(gametime)
		self.PatrolTick(gametime)
		self.FireteamTick(gametime)
		self.WalkOnTick(gametime)


	def WalkOnTick(self, gametime) :
		# a bot whose attack waits for its enemy to come in view walks closer after BOT_LOOK_TIME
		last, self.attackwait = self.attackwait, {}
		players = self.cid2gm.values()
		for gmpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
			if DI.getFCC(gmpid) == DI.T_GAMEMAIN and gmpid not in players :
				gm = Property.CAccess(gmpid)
				bot = KingOfTheHillZone.LivingSoldierPosition(gm) is not None and Property.CAccess(gm.soldierunit).BotID
				if bot and Util.AttackState(bot) == "initattack" :
					since = self.attackwait[bot] = last.get(bot, gametime)
					if gametime - since >= BOT_LOOK_TIME and gametime - Util.LastShot(gmpid) >= BOT_RELOAD_TIME :
						Util.TellWalkOn(bot)


	def BotsAwake(self, gametime) :
		# orders given while bots sleep, or just after, get lost
		return gametime - self.lastasleep >= BOT_WAKE_TIME


	def BaseSpawnSpot(self, team) :
		# one of the map's bot spawn spots, moved up to 5 m, facing the Zone; otherwise one of the team's own
		# spawn points, picked the way a player's is
		spots = KingOfTheHillZone.BotSpawnSpots(self.mapname, team.tid)
		if spots :
			x, z = random.choice(spots)
			x, z = x + random.uniform(-0.5, 0.5), z + random.uniform(-0.5, 0.5)
			dx, dz = Util.Direction(self.zonecentre, Vector3(x, 0.0, z))
			return x, sgp.HeightAt(x, z), z, math.atan2(-dx, dz)		# radians
		pos, roty = self.PickSpawnpoint({ "base" : self.SpawnPoints(team) })
		return pos.x, pos.y, pos.z, math.radians(roty)


	def MobileSpawnFor(self, team) :
		# the team's parked M978 nearest the Zone, if it's close enough
		c = self.zonecentre
		best = None
		for msp in team.spawngroups.get("_mobile", []) :
			vpid = msp.vehiclepid
			try :
				if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
					continue
				pos = msp.GetPosition()
			except Exception, e :
				LOG("KingOfTheHill: mobile spawn point %x raised %s" % (vpid, e))
				continue
			d = math.hypot(pos.x - c.x, pos.z - c.z)
			if not best or d < best[2] :
				best = (vpid, pos, d)
		return best


	def MobileSpawnSpot(self, vpid, pos) :
		# up to 5 side by side by the vehicle's exit, facing the Zone
		dx, dz = Util.Direction(pos, self.zonecentre)
		n = self.mobilespawned.get(vpid, 0)
		self.mobilespawned[vpid] = n + 1
		return Util.SideBySide(pos, dx, dz, 0.0, (n % 5 - 2) * 0.2, math.atan2(dx, -dz))		# radians


	def BaseWaitTick(self, gametime) :
		self.BoardingTick(gametime)
		for team in self.teams :
			waiting = [ gmpid for gmpid in sorted(self.basewait.keys()) if self.botteam.get(gmpid) == team.tid ]
			base = self.BaseCentre(team)
			if not base or not waiting and self.ShuttlePad(team) :
				continue
			if waiting :
				self.WaitTick(team, base, waiting, gametime)
			# a team human landed at the base in a transport takes waiting bots, one Enter order per check
			for hgm, hsp in self.HumansNear(team, base, BOT_BASE_RADIUS) :
				vpid = GameUnitSoldier.CurrentVehicle(hsp)
				if not vpid or GameUnitVehicle.GetDriver(vpid) != hgm :
					continue
				bots = None
				if self.trucks.has_key(vpid) :
					if gametime - self.trucks[vpid][1] < BOT_TRUCK_STAND :
						continue
					if not self.ShuttlePad(team) :
						bots = self.BotsAtBase(team, base)
				elif not waiting or not Util.IsTransport(vpid) or not Util.OnGround(vpid) :
					continue
				if self.SendBoarder(team, vpid, hgm, gametime, bots = bots) :
					break


	def BotsAtBase(self, team, base) :
		# the team's Zone bots on foot at its base
		bots = []
		for gmpid in self.TeamBots(team) :
			sp = self.PatrolSoldier(gmpid)
			pos = sp and Util.SoldierPosition(sp)
			if pos and math.hypot(pos.x - base.x, pos.z - base.z) <= BOT_BASE_RADIUS :
				bots.append(gmpid)
		return bots


	def ParkedTick(self, gametime) :
		# when each truck that players drive, or bots are in or on their way to, last moved; bots getting out of
		# one wait until it stands
		seen = {}
		for gmpid, gm in self.Humans(None, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if vpid and GameUnitVehicle.GetDriver(vpid) == gmpid :
				seen[vpid] = True
		for d in (self.boarding, self.riders, self.dropping) :
			for b in d.values() :
				seen[b["vehicle"]] = True
		for vpid in self.trucks.keys() :
			if not seen.has_key(vpid) or not MsgSys.PropertyExists(vpid) :
				del self.trucks[vpid]
		for vpid in seen.keys() :
			if not MsgSys.PropertyExists(vpid) or not self.trucks.has_key(vpid) and not Util.IsTruck(vpid) :
				continue
			pos = Property.CAccess(vpid).Position
			t = self.trucks.get(vpid)
			if t and math.hypot(pos.x - t[0][0], pos.z - t[0][1]) <= BOT_TRUCK_MOVED :
				t[0] = (pos.x, pos.z)
				continue
			self.trucks[vpid] = [ (pos.x, pos.z), gametime ]
			due = [ (d["at"], g) for g, d in self.dropping.items() if d["vehicle"] == vpid and d["stage"] == "due" ]
			due.sort()
			for i, (at, g) in enumerate(due) :
				self.dropping[g]["at"] = gametime + BOT_TRUCK_STOPPED + i * 1000


	def Boardable(self, vpid, gametime) :
		# a truck that stands, or a helicopter on the ground
		if self.trucks.has_key(vpid) :
			return gametime - self.trucks[vpid][1] >= BOT_TRUCK_STOPPED
		return Util.OnGround(vpid)


	def WaitTick(self, team, base, waiting, gametime) :
		# waiting bots not walking to a helicopter stroll round the base in short hops, a shuttle team's
		# in a small area beside its pad; the next hop goes out before the bot reaches its spot. A bot far
		# from its area gets a normal MoveTo to its middle instead.
		if not self.BotsAwake(gametime) :
			return
		centre, size = self.WaitArea(team, base)
		for gmpid in waiting :
			if self.boarding.has_key(gmpid) :
				continue
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			pos = sp and MsgSys.PropertyExists(sp) and Util.SoldierPosition(sp)
			inarea = pos and abs(pos.x - centre.x) <= size and abs(pos.z - centre.z) <= size
			far = pos and math.hypot(pos.x - centre.x, pos.z - centre.z) >= BOT_WAIT_ROUTE
			w = self.waitspots.get(gmpid)
			if w and w[2] > self.lastasleep :
				if w[3] :
					if not inarea and gametime - w[2] < BOT_WAIT_ROUTE_TIMEOUT :
						continue
				elif gametime - w[2] < BOT_WAIT_REORDER :
					if not pos or math.hypot(pos.x - w[0], pos.z - w[1]) > BOT_WAIT_REHOP :
						continue
			route = bool(far and not inarea)
			if route :
				x, z = centre.x, centre.z
			else :
				x, z = self.WaitHop(centre, pos, size)
			try :
				Util.MakeMoveOrder(gmpid, x, z, gmpid)
			except Exception, e :
				LOG("KingOfTheHill: waiting bot %x order raised %s" % (gmpid, e))
				continue
			self.waitspots[gmpid] = (x, z, gametime, route)


	def WaitArea(self, team, base) :
		# (middle, size): where the team's waiting bots stroll, the area beside its shuttle's pad, worked out
		# from the pad's spot and heading until its first shuttle stood there; only for a team with a pad
		padwait = self.PadWaitCentre(team, base)
		if not padwait :
			heli, px, pz, heading = self.ShuttlePad(team)
			sx, sz = self.PadWaitSide(team, base, px, pz, math.sin(math.radians(heading)), math.cos(math.radians(heading)))
			padwait = (px + KingOfTheHillZone.BOT_PAD_WAIT_SIDE * sx, pz + KingOfTheHillZone.BOT_PAD_WAIT_SIDE * sz)
		return Vector3(padwait[0], base.y, padwait[1]), KingOfTheHillZone.BOT_PAD_WAIT_SIZE


	def WaitHop(self, base, pos, size) :
		# a spot BOT_WAIT_HOP_MIN to BOT_WAIT_HOP_MAX from pos, inside the area size each way round base,
		# turned towards the middle when outside it and kept inside, or as near as a hop goes; with no
		# position, anywhere in it
		if not pos :
			return (base.x + random.uniform(-size, size), base.z + random.uniform(-size, size))
		d = random.uniform(BOT_WAIT_HOP_MIN, BOT_WAIT_HOP_MAX)
		a = random.uniform(0.0, 2.0 * math.pi)
		x, z = pos.x + d * math.sin(a), pos.z + d * math.cos(a)
		if abs(x - base.x) > size or abs(z - base.z) > size :
			a = math.atan2(base.x - pos.x, base.z - pos.z) + random.uniform(-0.8, 0.8)
			x, z = pos.x + d * math.sin(a), pos.z + d * math.cos(a)
		x, z = min(max(x, base.x - size), base.x + size), min(max(z, base.z - size), base.z + size)
		h = math.hypot(x - pos.x, z - pos.z)
		if h > BOT_WAIT_HOP_MAX :
			x, z = pos.x + (x - pos.x) * BOT_WAIT_HOP_MAX / h, pos.z + (z - pos.z) * BOT_WAIT_HOP_MAX / h
		return x, z


	def PadWaitSide(self, team, base, x, z, fx, fz) :
		# (sx, sz): the side of its shuttle, at (x, z) and facing (fx, fz), the team's bots wait on: nearer the
		# base, or nearer the map's bearing for the team (MAPS "padside")
		tx, tz = base.x - x, base.z - z
		side = KingOfTheHillZone.PadSide(self.mapname, team.tid)
		pad = self.shuttlepads.get(team.tid)
		if side and pad :
			later = math.hypot(x - pad[0], z - pad[1]) > KingOfTheHillZone.BOT_PAD_POINT
			b = math.radians(side[later and 1 or 0])
			tx, tz = math.sin(b), -math.cos(b)
		sx, sz = -fz, fx
		if tx * sx + tz * sz < 0 :
			sx, sz = -sx, -sz
		return sx, sz


	def PadWaitCentre(self, team, base) :
		# (x, z): the middle of the area the team's waiting bots stroll in: the map's (MAPS "padwait"), or BOT_PAD_WAIT_SIDE beside its
		# shuttle on the side PadWaitSide picks, worked out each time the shuttle lands on its pad and for each
		# new shuttle; None for a team without a shuttle, or before its first shuttle stood on its pad
		spot = KingOfTheHillZone.PadWaitSpot(self.mapname, team.tid)
		if spot :
			return spot
		s = self.shuttles.get(team.tid)
		if s and s["stage"] == "pad" and s.get("padwait") != s["trips"] and s["vehicle"] and MsgSys.PropertyExists(s["vehicle"]) :
			axes = self.HelicopterAxes(s["vehicle"])
			if axes :
				c, fx, fz = axes
				sx, sz = self.PadWaitSide(team, base, c.x, c.z, fx, fz)
				self.padwait[team.tid] = (c.x + KingOfTheHillZone.BOT_PAD_WAIT_SIDE * sx, c.z + KingOfTheHillZone.BOT_PAD_WAIT_SIDE * sz)
				s["padwait"] = s["trips"]
				LOG("KingOfTheHill: %s's bots wait beside its shuttle's pad, round (%f,%f)" % (team.name, self.padwait[team.tid][0], self.padwait[team.tid][1]))
		return self.padwait.get(team.tid)


	def FreeSeats(self, vpid) :
		# the helicopter's free passenger seats
		n = 0
		try :
			r = Property.CAccess(vpid)
			for it in Item.GetItemsInSphere(r.Position.x, r.Position.y, r.Position.z, 2.0, "seat") :
				if Item.GetOwner(it) == vpid and not Item.GetUserValue(it, 0) & 4 and not Property.CAccess(it).UserID :
					n += 1
		except Exception, e :
			LOG("KingOfTheHill: helicopter %x seats raised %s" % (vpid, e))
		return n


	def SendBoarder(self, team, vpid, pilot, gametime, near = False, squad = None, bots = None) :
		# the nearest waiting bot not yet walking walks to vpid, while it has more free seats than bots
		# walking to it: a MoveTo to a spot beside it, then its Enter order in BoardingTick; near: only a
		# bot within BOT_BOARD_CALL_RANGE of that spot; squad: only bots of that squad or an older one
		walking = len([ b for b in self.boarding.values() if b["vehicle"] == vpid ])
		if self.FreeSeats(vpid) <= walking or not self.BotsAwake(gametime) :
			return False
		try :
			hx, hy, hz = GameUnits.GetExitPosition(vpid)
		except Exception :
			return False
		best = None
		if bots is None :
			bots = self.basewait.keys()
		for gmpid in bots :
			if self.botteam.get(gmpid) != team.tid or self.boarding.has_key(gmpid) :
				continue
			if squad is not None and self.botsquad.get(gmpid, 0) > squad :
				continue
			w = self.waitspots.get(gmpid)
			if w and w[2] == gametime :
				continue		# a stroll hop in this tick would stand over the call
			gm = Property.CAccess(gmpid)
			pos = gm and gm.soldierunit and Util.SoldierPosition(gm.soldierunit)
			if pos :
				d = math.hypot(pos.x - hx, pos.z - hz)
				if not best or d < best[0] :
					best = (d, gmpid)
		if not best :
			return False
		gmpid = best[1]
		pos = Util.SoldierPosition(Property.CAccess(gmpid).soldierunit)
		spot = self.BoardingSpot(vpid, pos)
		if near and spot and math.hypot(pos.x - spot[0], pos.z - spot[1]) > KingOfTheHillZone.BOT_BOARD_CALL_RANGE :
			return False
		if spot :
			try :
				Util.MakeMoveOrder(gmpid, spot[0], spot[1], gmpid)
			except Exception, e :
				LOG("KingOfTheHill: bot %x order to helicopter %x raised %s" % (gmpid, vpid, e))
				return False
		self.boarding[gmpid] = { "vehicle" : vpid, "order" : 0, "pilot" : pilot, "since" : gametime, "walk" : gametime, "from" : best[0],
			"limit" : best[0] >= BOT_BOARD_FAR and BOT_BOARD_FAR_TIMEOUT or BOT_BOARD_TIMEOUT }
		q = self.squads.get((team.tid, "pad"))
		if q and q["id"] == self.botsquad.get(gmpid) and not q["closed"] :
			q["closed"] = True
			LOG("KingOfTheHill: %s's squad %d is called (%d bots joined it)" % (team.name, q["id"], q["count"]))
		if not spot :
			self.SendEnterOrder(gmpid, self.boarding[gmpid])
		self.waitspots.pop(gmpid, None)
		return True


	def BoardingSpot(self, vpid, pos) :
		# a spot BOT_BOARD_SIDE beside the helicopter's centre, on the side of pos; None if the driver's
		# seat can't be found
		axes = self.HelicopterAxes(vpid)
		if not axes :
			return None
		c, fx, fz = axes
		sx, sz = -fz, fx
		if pos and (pos.x - c.x) * sx + (pos.z - c.z) * sz < 0 :
			sx, sz = -sx, -sz
		along = random.uniform(-0.3, 0.3)
		return c.x + BOT_BOARD_SIDE * sx + along * fx, c.z + BOT_BOARD_SIDE * sz + along * fz


	def HelicopterAxes(self, vpid) :
		# (centre, fx, fz): the helicopter's centre and the direction from it to its driver's seat on the
		# ground, or None if the seat can't be found
		seat = self.ShuttleDriverSeat(vpid)
		if not seat :
			return None
		c = Property.CAccess(vpid).Position
		p = TupleToVector3(Item.GetPosition(seat))
		fx, fz = p.x - c.x, p.z - c.z
		d = math.hypot(fx, fz)
		if d < 0.1 :
			return None
		return c, fx / d, fz / d


	def SendEnterOrder(self, gmpid, b) :
		# the walking bot b gets its Enter order
		try :
			b["order"] = Util.MakeEnterOrder(gmpid, b["vehicle"])
		except Exception, e :
			LOG("KingOfTheHill: bot %x Enter order raised %s" % (gmpid, e))


	def BoardingTick(self, gametime) :
		# a walking bot that got in rides; one beside its helicopter gets its Enter order; one still short of
		# it BOT_BOARD_REWALK after its walk order gets that order again (from BOT_BOARD_FAR off, after
		# BOT_BOARD_FAR_REWALK without getting nearer); one that takes too long, or whose helicopter took off
		# or went, waits on
		for gmpid, b in list(self.boarding.items()) :
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			vpid = b["vehicle"]
			if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
				self.CancelBoarding(gmpid)
				continue
			if GameUnitSoldier.CurrentVehicle(sp) == vpid :
				self.CancelBoarding(gmpid)
				self.basewait.pop(gmpid, None)
				LOG("KingOfTheHill: bot '%s' %x walked into helicopter %x (%.1f s after it was called)" % (GamePlay.GetPlayerName(gmpid), gmpid, vpid, (gametime - b["since"]) / 1000.0))
				# first bot of a human's load: tell the pilot how to drop them
				if b["pilot"] in self.cid2gm.values() and not [ g for g, r in self.riders.items() if r["vehicle"] == vpid ] :
					Common.SendMessage(b["pilot"], "%s is aboard: press ] to drop the bots" % GamePlay.GetPlayerName(gmpid))
				self.riders[gmpid] = { "vehicle" : vpid, "pilot" : b["pilot"], "since" : gametime, "seated" : True }
				for s in self.shuttles.values() :
					if s["vehicle"] == vpid :
						s["passengers"].append(gmpid)
						if not s["first"] :
							s["first"] = gametime
							self.TellBase(self.TeamByID(self.botteam.get(gmpid)), "Your shuttle takes off in %d s" % (BOT_SHUTTLE_FILL_TIME // 1000))
				continue
			# within BOT_BOARD_ENTER_RANGE, and fewer than BOT_BOARD_ENTERING bots getting in: its Enter order
			short = 0.0
			piloted = MsgSys.PropertyExists(vpid) and GameUnitVehicle.GetDriver(vpid) == b["pilot"]
			if not b["order"] and piloted :
				c = Property.CAccess(vpid).Position
				p = Util.SoldierPosition(sp)
				entering = len([ o for o in self.boarding.values() if o["vehicle"] == vpid and o["order"] ])
				short = math.hypot(p.x - c.x, p.z - c.z)
				if short <= BOT_BOARD_ENTER_RANGE :
					short = 0.0
					if entering < BOT_BOARD_ENTERING :
						self.SendEnterOrder(gmpid, b)
			if not piloted or not self.Boardable(vpid, gametime) or gametime - b["since"] >= b["limit"] :
				LOG("KingOfTheHill: bot '%s' %x stops walking to helicopter %x (%s); it waits on" % (GamePlay.GetPlayerName(gmpid), gmpid, vpid,
					not MsgSys.PropertyExists(vpid) and "it's gone" or not piloted and "its pilot got out" or not self.Boardable(vpid, gametime) and "it took off" or "too long"))
				self.CancelBoarding(gmpid)
			elif short >= BOT_BOARD_FAR and (gametime - b["walk"] < BOT_BOARD_FAR_REWALK or b["from"] - short >= BOT_BOARD_FAR_STEP) :
				if b["from"] - short >= BOT_BOARD_FAR_STEP :
					b["walk"], b["from"] = gametime, short		# on its way
			elif short and gametime - b["walk"] >= BOT_BOARD_REWALK :
				# still outside BOT_BOARD_ENTER_RANGE: its walk order again, to a new spot beside the helicopter
				b["walk"], b["from"] = gametime, short
				spot = self.BoardingSpot(vpid, p)
				if spot :
					try :
						Util.MakeMoveOrder(gmpid, spot[0], spot[1], gmpid)
						LOG("KingOfTheHill: bot '%s' %x is still %d m from helicopter %x %.1f s after it was called: its walk order again" % (GamePlay.GetPlayerName(gmpid), gmpid, short * 10, vpid, (gametime - b["since"]) / 1000.0))
					except Exception, e :
						LOG("KingOfTheHill: bot %x order to helicopter %x raised %s" % (gmpid, vpid, e))


	def CancelBoarding(self, gmpid) :
		# ends a bot's walk to a helicopter: its Enter order goes, and it gets a new spot at the next WaitTick
		b = self.boarding.pop(gmpid, None)
		if b and b["order"] :
			if MsgSys.PropertyExists(b["order"]) :
				Property.Delete(b["order"])
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			if sp and MsgSys.PropertyExists(sp) and MsgSys.PropertyExists(b["vehicle"]) and not GameUnitSoldier.IsDead(sp) and not GameUnitSoldier.CurrentVehicle(sp) :
				try :
					Util.MakeLeaveOrder(gmpid, b["vehicle"])
				except Exception, e :
					LOG("KingOfTheHill: bot %x Leave order raised %s" % (gmpid, e))
				self.calledoff[b["vehicle"]] = default.CurrentTime()
		self.waitspots.pop(gmpid, None)


	def ClearBoarders(self, vpid, gametime) :
		# calls off the bots on their way to vpid; True once it can be deleted, BOT_BOARD_CLEAR after the last
		called = [ g for g, b in self.boarding.items() if b["vehicle"] == vpid ]
		if called :
			if self.BotsAwake(gametime) :
				LOG("KingOfTheHill: %d bots on their way to helicopter %x are called off" % (len(called), vpid))
				for gmpid in called :
					self.CancelBoarding(gmpid)
			return False
		if self.ClearFollowers(vpid) :
			return False
		if self.calledoff.has_key(vpid) :
			if default.CurrentTime() - self.calledoff[vpid] < BOT_BOARD_CLEAR :
				return False
			del self.calledoff[vpid]
		return True


	def TellBase(self, team, msg) :
		base = self.BaseCentre(team)
		for gmpid, soldier in base and self.HumansNear(team, base, BOT_BASE_RADIUS) or [] :
			Common.SendMessage(gmpid, msg)


	#
	# Zone bots: the bot director splits each team's bots between jobs, and each bot gets MoveTo orders
	# to the spot its job gives.
	#

	def PatrolTick(self, gametime) :
		# Each Zone bot gets a MoveTo to the spot its job gives (the bot director),
		# and a new one when it gets there, changes job, loses its target or takes too long
		if not self.BotsAwake(gametime) :
			return		# orders given while bots sleep, or just after, get lost
		if not 0 <= gametime - self.lastplan < DIRECTOR_PLAN_TIME :
			self.lastplan = gametime
			self.PlanTeams(gametime)
		soldiers = self.ZoneScan(gametime)[3]		# soldier -> (game main, team pid, position, human), on foot in the Zone
		drills = self.RunningDrills()
		for gmpid in self.bots.keys() :
			sp = self.PatrolSoldier(gmpid)
			if not sp :
				self.patrol.pop(gmpid, None)
				continue
			p = self.patrol.get(gmpid)
			if not p or p["soldier"] != sp :
				# a new soldier: its first order waits a check, so its AI is awake for it
				self.patrol[gmpid] = { "soldier" : sp, "spot" : None, "goal" : None, "ordered" : 0, "job" : None, "target" : 0, "stay" : 0 }
				team, pos = self.TeamByID(self.botteam.get(gmpid)), Util.SoldierPosition(sp)
				base = team and self.BaseCentre(team)
				route = team and KingOfTheHillZone.BoatRoute(self.mapname, team.tid)
				if route :
					base = Vector3(route[-1][0], 0.0, route[-1][1])		# its beach
				if base and pos is not None and math.hypot(pos.x - base.x, pos.z - base.z) <= BOT_BASE_RADIUS :	# a bot made at its base, or landed by boat, first goes by its team's walk-in points
					self.patrol[gmpid]["walkin"] = list(KingOfTheHillZone.WalkInPoints(self.mapname, team.tid))
				continue
			pos = Util.SoldierPosition(sp)
			if pos is None :
				continue
			if not self.jobs.has_key(gmpid) :
				self.jobs[gmpid] = self.FirstJob(gmpid)		# a new bot starts on the job its team is shortest of
			job = self.jobs[gmpid]
			own = [ r for r in drills if r[0] == self.botteam.get(gmpid) ]
			enemy = [ r for r in drills if r[0] != self.botteam.get(gmpid) ]
			if own and job == "hold" :
				job = "defend"		# holders defend their own running drill
			elif enemy :
				job = "drill"		# everyone else goes for an enemy's
			elif job != "hold" and self.NearHotZone(pos) :
				job = self.jobs[gmpid] = "hold"
			elif job == "attack" and math.hypot(pos.x - self.zonecentre.x, pos.z - self.zonecentre.z) > self.zoneradius :
				job = "hold"		# an attacker outside the Zone holds a spot in it until it gets there
			still = p.get("still")
			if not still or math.hypot(pos.x - still[0], pos.z - still[1]) > 1.0 :
				still = p["still"] = (pos.x, pos.z, gametime)
			aside = p.get("aside")
			if aside :
				# on its way off steep ground: a new spot once there, or out of time
				if gametime < aside[2] and math.hypot(pos.x - aside[0], pos.z - aside[1]) > 1.5 :
					continue
				p["aside"] = p["spot"] = None
			elif p["spot"] and not p["stay"] and gametime - still[2] >= DIRECTOR_STEEP_WAIT :
				p["still"] = (pos.x, pos.z, gametime)
				way = Util.WayOffSlope(pos)
				if way and self.StepAside(gmpid, p, pos, way, gametime) :
					continue
			why = None
			if not p["spot"] :
				why = "first order"
			elif p["job"] != job and (job in ("defend", "drill") or p["job"] in ("defend", "drill")) :
				why = "new job"	# drill jobs at once, other new jobs at the next leg
			elif p["goal"] and (p["goal"] != p["spot"] or p["job"] != job) and math.hypot(pos.x - p["spot"][0], pos.z - p["spot"][1]) <= BOT_ORDER_ARRIVED :
				why = "next leg"
			elif p["stay"] :
				# a holder staying in the Hot Zone: its next spot when its time is up or it is out of the Hot Zone
				if gametime >= p["stay"] or math.hypot(pos.x - self.hotzonecentre.x, pos.z - self.hotzonecentre.z) > HOT_ZONE_RADIUS :
					why = "arrived"
			elif not p["target"] and not job in ("defend", "drill") and math.hypot(pos.x - p["spot"][0], pos.z - p["spot"][1]) <= BOT_ORDER_ARRIVED :
				# an attacker stays on its target, and a bot at a drill by the drill; a holder that has arrived in the
				# Hot Zone stays DIRECTOR_HOLD_STAY
				if job == "hold" and p["job"] == "hold" and math.hypot(pos.x - self.hotzonecentre.x, pos.z - self.hotzonecentre.z) <= HOT_ZONE_RADIUS :
					p["stay"] = gametime + random.randint(DIRECTOR_HOLD_STAY[0], DIRECTOR_HOLD_STAY[1])
				else :
					why = "arrived"
			elif gametime - p["ordered"] >= DIRECTOR_ORDER_TIMEOUT :
				why = "took too long"
			elif job == "attack" and p["target"] :
				t = soldiers.get(p["target"])
				if not t :
					why = "target gone"
				elif math.hypot(t[2].x - p["goal"][0], t[2].z - p["goal"][1]) > DIRECTOR_RETARGET :
					why = "target moved"
			if why :
				self.PatrolOrder(gmpid, p, pos, job, why, soldiers, drills, gametime)


	def StepAside(self, gmpid, p, pos, way, gametime) :
		if way == (pos.x, pos.z) :
			LOG("KingOfTheHill: bot %x stands on steep ground at (%.1f, %.1f) with no way off it" % (gmpid, pos.x, pos.z))
			return False
		try :
			Util.MakeMoveOrder(gmpid, way[0], way[1], gmpid)
		except Exception, e :
			LOG("KingOfTheHill: patrol: order for bot %x off a slope raised %s" % (gmpid, e))
			return False
		p["aside"] = (way[0], way[1], gametime + DIRECTOR_STEEP_WALK)
		p["slope"] = True
		LOG("KingOfTheHill: bot %x stands on steep ground at (%.1f, %.1f): off it to (%.1f, %.1f)" % (gmpid, pos.x, pos.z, way[0], way[1]))
		return True


	def PatrolSoldier(self, gmpid) :
		# a Zone bot's soldier if it's alive, on foot and not waiting, boarding, riding, dropping or in a player's squad; else 0
		if self.followers.has_key(gmpid) or self.basewait.has_key(gmpid) or self.boarding.has_key(gmpid) or self.riders.has_key(gmpid) or self.dropping.has_key(gmpid) or self.leaving.has_key(gmpid) :
			return 0
		gm = Property.CAccess(gmpid)
		sp = gm and gm.soldierunit
		if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) or GameUnitSoldier.CurrentVehicle(sp) :
			return 0
		return sp


	def PatrolOrder(self, gmpid, p, pos, job, why, soldiers, drills, gametime) :
		# the spot for the bot's job; an attacker with no target within reach holds
		c = self.zonecentre
		x = z = None
		target = 0
		asked = job
		keep = why == "next leg" and p["job"] == job and (job != "attack" or p["target"])
		if keep and job == "hold" :
			# a holder keeps its goal only while the Hot Zone will still be over it
			h = self.HotZoneAt(gametime + DIRECTOR_HOT_LEAD)
			keep = math.hypot(p["goal"][0] - h.x, p["goal"][1] - h.z) <= HOT_ZONE_RADIUS
		if keep :
			(x, z), target = p["goal"], p["target"]
			job = None
		if job in ("defend", "drill") :
			# near its own drill, or the nearest enemy drill
			tid = self.botteam.get(gmpid)
			mine = [ r for r in drills if (r[0] == tid) == (job == "defend") ]
			mine.sort(key = lambda r : math.hypot(r[1] - pos.x, r[2] - pos.z))
			if mine :
				r, a = DRILL_BOT_SPREAD * math.sqrt(random.random()), random.random() * 2 * math.pi
				x, z = mine[0][1] + r * math.sin(a), mine[0][2] + r * math.cos(a)
			else :
				job = "contest"
		if job == "attack" :
			target = self.AttackTarget(gmpid, pos, soldiers)
			if target :
				x, z = soldiers[target][2].x, soldiers[target][2].z
			else :
				job = "hold"
		if job == "hold" :
			# where the Hot Zone will be, so the bot doesn't trail behind it
			x, z = Util.SpotAwayFrom(pos, self.HotZoneAt(gametime + DIRECTOR_HOT_LEAD), HOT_ZONE_RADIUS)
		elif job == "contest" :
			x, z = Util.SpotAwayFrom(pos, c, self.zoneradius)
		if not self.ground :
			self.ground = Ground(self.mapname)
		here = (pos.x, pos.z)
		walkin = p.get("walkin")
		while walkin and math.hypot(pos.x - walkin[0][0], pos.z - walkin[0][1]) <= BOT_ORDER_ARRIVED :
			del walkin[0]
		sea = self.ground.sea is not None
		free = not walkin and (sea or not asked in ("defend", "drill"))		# it may be given another spot
		if free and not target and self.ground.Fence(here, (x, z), DIRECTOR_MAX_LEG) :
			# another spot of the same kind with no fence in between, if there is one
			for i in range(DIRECTOR_SPOT_TRIES) :
				if asked == "contest" :
					spot = Util.SpotAwayFrom(pos, c, self.zoneradius)
				else :
					spot = Util.SpotAwayFrom(pos, self.HotZoneAt(gametime + DIRECTOR_HOT_LEAD), HOT_ZONE_RADIUS)
				if not self.ground.Fence(here, spot, DIRECTOR_MAX_LEG) :
					x, z = spot
					break
			else :
				if sea :
					# rather anywhere in the Zone than through deep water; with nothing there it stays, and tries again
					for i in range(20) :
						x, z = Util.SpotAwayFrom(pos, c, self.zoneradius)
						if not self.ground.Fence(here, (x, z), DIRECTOR_MAX_LEG) :
							break
					else :
						return
		if p.get("slope") and free and not Util.CanWalkStraight(pos, x, z) :
			# a spot in the Zone it can walk straight to
			for i in range(20) :
				spot = Util.SpotAwayFrom(pos, c, self.zoneradius)
				if Util.CanWalkStraight(pos, spot[0], spot[1]) :
					(x, z), target = spot, 0
					break
		goal = (x, z)
		if walkin :
			# by the walk-in points not yet passed
			x, z = walkin[0][0] + random.uniform(-1.0, 1.0), walkin[0][1] + random.uniform(-1.0, 1.0)
		# a leg of DIRECTOR_MAX_LEG at most along the line to the goal
		x, z = self.ground.Along(here, (x, z), DIRECTOR_MAX_LEG)
		try :
			Util.MakeMoveOrder(gmpid, x, z, gmpid)
		except Exception, e :
			LOG("KingOfTheHill: patrol: order for bot '%s' %x raised %s" % (GamePlay.GetPlayerName(gmpid), gmpid, e))
			return
		p["spot"], p["goal"], p["ordered"], p["job"], p["target"] = (x, z), goal, gametime, asked, target
		p["stay"] = 0


	def FirstJob(self, gmpid) :
		# the job its team is most short of by its state's shares, this bot counted in
		tid = self.botteam.get(gmpid)
		plan = self.teamplans.get(tid)
		if not plan :
			return "hold"
		have = { "hold" : 0, "attack" : 0, "contest" : 0 }
		for g in self.patrol.keys() :
			if g != gmpid and self.botteam.get(g) == tid and have.has_key(self.jobs.get(g)) :
				have[self.jobs[g]] += 1
		n = sum(have.values()) + 1
		short = [ (have[job] - n * share, i, job) for i, (job, share) in enumerate(zip(("hold", "attack", "contest"), DIRECTOR_SHARES[plan[0]])) ]
		short.sort()
		return short[0][2]


	def PlanTeams(self, gametime) :
		# each team's state and the split of its Zone bots between jobs; bots keep their job where they can
		inzone, hot, counts, leader = self.ZoneCounts(gametime)
		leader = leader and leader.pid
		h = self.hotzonecentre
		for team in self.teams :
			bots = []
			for gmpid in self.bots.keys() :
				if self.botteam.get(gmpid) != team.tid :
					continue
				sp = self.PatrolSoldier(gmpid)
				pos = None
				if sp :
					pos = Util.SoldierPosition(sp)		# test with "is None": a position has no truth value
				if pos is not None :
					bots.append((math.hypot(pos.x - h.x, pos.z - h.z), gmpid, pos))
			bots.sort()		# nearest the Hot Zone first
			possible = counts[team.pid] + len([ g for d, g, pos in bots if g in inzone[team.pid] and not g in hot ])
			if leader == team.pid :
				state = "ahead"
			elif leader and possible <= counts[leader] :
				state = "behind"
			else :
				state = "push"
			# a new state is taken only when it shows at two plans in a row, so one quick swing is ignored
			current = self.teamplans.get(team.tid)
			if current and state != current[0] :
				if self.newstate.get(team.tid) != state :
					self.newstate[team.tid] = state
					state = current[0]
				else :
					del self.newstate[team.tid]
			else :
				self.newstate.pop(team.tid, None)
			n = len(bots)
			sh, sa, sc = DIRECTOR_SHARES[state]
			nhold = min(n, int(math.ceil(n * sh)))
			nattack = min(n - nhold, int(round(n * sa)))
			# hold: bots next to the Hot Zone, then current holders nearest it, then the nearest others
			near = [ g for d, g, pos in bots if self.NearHotZone(pos) ]
			holders = near + [ g for d, g, pos in bots if self.jobs.get(g) == "hold" and not g in near ]
			holders += [ g for d, g, pos in bots if not g in holders ]
			holders = holders[:max(nhold, len(near))]
			rest = [ g for d, g, pos in bots if not g in holders ]
			attackers = [ g for g in rest if self.jobs.get(g) == "attack" ][:nattack]
			attackers += [ g for g in rest if not g in attackers ][:nattack - len(attackers)]
			for d, g, pos in bots :
				job = "contest"
				if g in holders :
					job = "hold"
				elif g in attackers :
					job = "attack"
				self.jobs[g] = job
			self.teamplans[team.tid] = (state, state == "behind" and leader or None)


	def NearHotZone(self, pos) :
		h = self.hotzonecentre
		return math.hypot(pos.x - h.x, pos.z - h.z) <= HOT_ZONE_RADIUS + DIRECTOR_HOT_NEAR


	def AttackTarget(self, gmpid, pos, soldiers) :
		# the nearest enemy human on foot in the Zone within DIRECTOR_ATTACK_REACH with room for another attacker,
		# else the nearest such bot; a team that's behind only goes for the leader's soldiers
		team = self.TeamByID(self.botteam.get(gmpid))
		if not team :
			return 0
		plan = self.teamplans.get(team.tid)
		only = plan and plan[1]
		taken = {}
		for g, q in self.patrol.items() :
			if g != gmpid and q.get("target") and self.botteam.get(g) == team.tid and self.jobs.get(g) == "attack" :
				taken[q["target"]] = taken.get(q["target"], 0) + 1
		found = []
		for sp, (gm, tpid, tpos, human) in soldiers.items() :
			d = math.hypot(tpos.x - pos.x, tpos.z - pos.z)
			if tpid == team.pid or (only and tpid != only) or d > DIRECTOR_ATTACK_REACH or taken.get(sp, 0) >= DIRECTOR_ATTACK_PER_TARGET :
				continue
			found.append((not human, d, sp, (tpos.x, tpos.z)))
		found.sort()
		# one with no fence in between first
		if self.ground :
			for bot, d, sp, spot in found :
				if not self.ground.Fence((pos.x, pos.z), spot, DIRECTOR_MAX_LEG) :
					return sp
			if self.ground.sea is not None :
				return 0		# not through deep water
		return found and found[0][2] or 0


	#
	# Helicopter shuttles: Blue and Red each get an AI helicopter at their base that flies
	# waiting bots to the Zone, drops them by parachute and comes back. Its pilot is an extra bot.
	#

	def ShuttlePad(self, team) :
		# (helicopter, x, z, heading) of the team's shuttle on this map, or None
		pad = self.shuttlepads.get(team.tid)
		return pad and (BOT_SHUTTLES[team.tid],) + pad or None


	def FindShuttlePad(self, team) :
		# the pad of the base terminal that sells helicopters, as (x, z, heading), or None
		base = self.BaseCentre(team)
		if not BOT_SHUTTLES.has_key(team.tid) or not base or KingOfTheHillZone.BoatRoute(self.mapname, team.tid) :
			return None
		best = None
		for pid in MsgSys.GetPropertyList(Common.folders.Items) :
			if Item.GetType(pid)[0] != "terminal" :
				continue
			values = Item.GetPropertyValues(pid)
			if "Helicopter" not in [ values.get("Tab%d" % i) for i in range(5) ] :
				continue
			pos = TupleToVector3(Item.GetPosition(pid))
			d = math.hypot(pos.x - base.x, pos.z - base.z)
			if d <= BOT_BASE_RADIUS and (not best or d < best[0]) :
				best = (d, pid, pos, values)
		if not best :
			LOG("KingOfTheHill: %s has no helicopter terminal within %d m of its base: no shuttle" % (team.name, BOT_BASE_RADIUS * 10))
			return None
		d, pid, pos, values = best
		h, dist = math.radians(values["SpawnHeading"]), values["SpawnDistance"] / 10.0
		x, z = pos.x + dist * math.sin(h), pos.z + dist * math.cos(h)
		heading = (BOT_SHUTTLE_HEADING + values["SpawnOrientation"]) % 360.0
		LOG("KingOfTheHill: %s's shuttle pad from '%s' (%d m from its base): (%f,%f), facing %g" % (team.name, MsgSys.GetPropertyName(pid), d * 10, x, z, heading))
		return x, z, heading


	def PilotWanted(self, team) :
		# the pilot is an extra player, so he goes once the team is full of humans
		return len(self.Humans(team)) < KingOfTheHillZone.BOT_TEAM_SIZE + 1


	def ShuttleWanted(self, team) :
		# no shuttle while a team human flies their own transport
		return self.PilotWanted(team) and not self.HumanTransportPilot(team)


	def HumanTransportPilot(self, team) :
		# a team human flying a transport, as (game main, vehicle), or None
		for gmpid, gm in self.Humans(team, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if vpid and GameUnitVehicle.GetDriver(vpid) == gmpid and Util.IsTransport(vpid) :
				return gmpid, vpid
		return None


	def ShuttleDropSpots(self, team, start, gametime) :
		# the drop spots to try, best first: in its usual part of the Zone or further round on the same side, by how many
		# BOT_SHUTTLE_LANDINGS have a fence before the goal; then anywhere in the Zone. start: where the shuttle flies in from
		if not self.ground :
			self.ground = Ground(self.mapname)
		spots = []
		for i in range(3 * BOT_SHUTTLE_ROUTE_TRIES) :
			kind = i / BOT_SHUTTLE_ROUTE_TRIES		# 0 usual, 1 further round, 2 anywhere
			x, z, goal = self.ShuttleDropSpot(team, gametime, kind == 1 and random.uniform(-90, 90) or 0)
			if kind == 2 :
				x, z = self.AnyDropSpot()
			dx, dz = Util.Direction(Vector3(start[0], 0.0, start[1]), Vector3(x, 0.0, z))
			fenced = 0
			for on, side in BOT_SHUTTLE_LANDINGS :
				fenced += self.ground.Fence((x + dx * on + dz * side, z + dz * on - dx * side), goal, DIRECTOR_MAX_LEG)
			spots.append((kind == 2, fenced, i, (x, z)))
		spots.sort()
		return [ s[3] for s in spots ]


	def ShuttleDropSpot(self, team, gametime, turn = 0) :
		# (x, z, (goal x, goal z)); turn: degrees further round the Hot Zone
		# by a running drill (the team's own first, else the one nearest the pad); otherwise on the team's own
		# side of the Hot Zone (towards its pad, or the map's drop side for the team), BOT_SHUTTLE_DROP_HOT from
		# where its middle will be when the shuttle gets there
		heli, px, pz, heading = self.ShuttlePad(team)
		drills = self.RunningDrills()
		if drills :
			mine = [ r for r in drills if r[0] == team.tid ]
			drills = mine or drills
			drills.sort(key = lambda r : math.hypot(r[1] - px, r[2] - pz))
			tid, x, z = drills[0]
			r, a = DRILL_BOT_SPREAD * math.sqrt(random.random()), random.random() * 2 * math.pi
			return self.InsideZone(x + r * math.sin(a), z + r * math.cos(a), self.zoneradius) + ((x, z),)
		c = self.zonecentre
		h = self.HotZoneAt(gametime + int(1000 * math.hypot(px - c.x, pz - c.z) / BOT_SHUTTLE_SPEED))
		bearing = KingOfTheHillZone.ShuttleDropBearing(self.mapname, team.tid)
		if bearing is not None :
			b = math.radians(bearing)
			px, pz = c.x + 2 * self.zoneradius * math.sin(b), c.z - 2 * self.zoneradius * math.cos(b)
		dx, dz = Util.Direction(h, Vector3(px, 0.0, pz))
		t = math.radians(turn)
		dx, dz = dx * math.cos(t) - dz * math.sin(t), dx * math.sin(t) + dz * math.cos(t)
		r, a = BOT_SHUTTLE_DROP_SPREAD * math.sqrt(random.random()), random.random() * 2 * math.pi
		return self.InsideZone(h.x + dx * BOT_SHUTTLE_DROP_HOT + r * math.sin(a), h.z + dz * BOT_SHUTTLE_DROP_HOT + r * math.cos(a), max(0.0, self.zoneradius - BOT_SHUTTLE_DROP_NEAR)) + ((h.x, h.z),)


	def AnyDropSpot(self) :
		# a random drop spot anywhere in the Zone, BOT_SHUTTLE_DROP_NEAR inside its edge
		c = self.zonecentre
		r, a = max(0.0, self.zoneradius - BOT_SHUTTLE_DROP_NEAR) * math.sqrt(random.random()), random.random() * 2 * math.pi
		return c.x + r * math.cos(a), c.z + r * math.sin(a)


	def ShuttleGroup(self, team) :
		# the pilot's AI group: its order box covers the pad and the whole Zone
		if self.shuttlegroups.has_key(team.tid) :
			return self.shuttlegroups[team.tid]
		heli, px, pz, heading = self.ShuttlePad(team)
		c = self.zonecentre
		r = self.zoneradius
		wx, wz = KingOfTheHillZone.HomeWaypoint(self.mapname, team.tid) or (px, pz)
		x0, x1 = min(px, wx, c.x - r) - BOT_SHUTTLE_BOX_MARGIN, max(px, wx, c.x + r) + BOT_SHUTTLE_BOX_MARGIN
		z0, z1 = min(pz, wz, c.z - r) - BOT_SHUTTLE_BOX_MARGIN, max(pz, wz, c.z + r) + BOT_SHUTTLE_BOX_MARGIN
		x, z = (x0 + x1) / 2.0, (z0 + z1) / 2.0
		sx, sz = (x1 - x0) / 2.0, (z1 - z0) / 2.0
		reach = Util.MapReach(Vector3(x, 0.0, z))
		group = "KingOfTheHill %s Shuttle" % team.name
		try :
			areaid = GameUnitBotAI.CreateArea(group, sx + reach, sz + reach, sx, sz, x, sgp.HeightAt(x, z), z)
			GameUnitBotAI.CreateGroup(group, areaid)
			LOG("KingOfTheHill: shuttle pilot area and group '%s' (%s): orders work from (%f,%f) to (%f,%f), awake anywhere" % (group, areaid, x0, z0, x1, z1))
		except Exception, e :
			LOG("KingOfTheHill: shuttle pilot area for %s raised %s" % (team.name, e))
			group = None
		self.shuttlegroups[team.tid] = group
		return group


	def ShuttleTick(self, gametime) :
		if not self.botscreated :
			return
		for team in self.teams :
			if not self.ShuttlePad(team) :
				continue
			s = self.shuttles.get(team.tid)
			if not self.ShuttleWanted(team) :
				if s and s["stage"] == "ended" :
					s["since"] = gametime		# its wait counts from here
					s["wait"] = self.HumanTransportPilot(team) and BOT_SHUTTLE_PLAYER_RESPAWN or BOT_SHUTTLE_RESPAWN
				elif s :
					self.EndingShuttleStep(team, s, gametime)
				continue
			if s and s.get("ending") :
				# wanted again before it had gone: carry on
				s["ending"] = False
				if s["stage"] == "pad" :
					s["full"] = False
				LOG("KingOfTheHill: %s wants its shuttle again: its shuttle %x carries on" % (team.name, s["vehicle"]))
			if s is None or (s["stage"] in ("lost", "ended") and gametime - s["since"] >= s.get("wait", BOT_SHUTTLE_RESPAWN)) :
				self.NewShuttle(team, s, gametime)
			elif s["stage"] not in ("lost", "ended") :
				self.ShuttleStep(team, s, gametime)


	def NewShuttle(self, team, old, gametime) :
		# a new shuttle on its pad, with its pilot beside it
		if old and old["vehicle"] and MsgSys.PropertyExists(old["vehicle"]) and not self.ClearBoarders(old["vehicle"], gametime) :
			return
		if not self.PadFree(team, old and old["vehicle"], gametime) :
			return
		heli, x, z, heading = self.ShuttlePad(team)
		if old and old["vehicle"] and MsgSys.PropertyExists(old["vehicle"]) :
			GameUnits.EjectUsers(old["vehicle"])
			Property.Delete(old["vehicle"])
		pilot = old and old["pilot"] or 0
		s = { "vehicle" : 0, "pilot" : pilot, "stage" : "lost", "since" : gametime, "first" : 0, "full" : False, "passengers" : [],"trips" : old and old["trips"] or 0 }
		self.shuttles[team.tid] = s
		group = self.ShuttleGroup(team)
		if not group :
			return
		qx, qy, qz, qw = default.Euler2Quaternion(heading, 0, 0)
		try :
			vpid = Common.RespawnVehicle(DI.T_FLYER, heli, Vector3(x, sgp.HeightAt(x, z), z), (qx, qy, qz, qw), "KingOfTheHill %s Shuttle" % team.name)
		except Exception, e :
			LOG("KingOfTheHill: %s's shuttle (%s) raised %s" % (team.name, heli, e))
			return
		if not vpid :
			LOG("KingOfTheHill: %s's shuttle (%s) returned 0" % (team.name, heli))
			return
		s["vehicle"] = vpid
		c = self.zonecentre
		d = math.hypot(x - c.x, z - c.z) or 1.0
		dx, dz = (x - c.x) / d, (z - c.z) / d
		bx, bz = x - dz * 1.5, z + dx * 1.5		# 15 m beside the pad until it's put in
		# a fresh pilot for each shuttle; the old one leaves. The pilot's AI doesn't attack from a vehicle.
		if pilot and Property.CAccess(pilot) :
			self.BotLeaves(pilot, gametime)
		try :
			pilot = Common.AddBot("Soldier", self.BotName(team, "shuttle"), bx, sgp.HeightAt(bx, bz), bz, group, team.tid, heading, "", "bloss-nich-nackich", BOT_EQUIPMENT, BOT_PILOT_TYPE, Util.BotGear(BOT_PILOT_ARMOUR))
		except Exception, e :
			LOG("KingOfTheHill: %s's shuttle pilot raised %s" % (team.name, e))
			pilot = 0
		s["pilot"] = pilot
		if not pilot :
			LOG("KingOfTheHill: %s's shuttle %x: its pilot couldn't be made; trying again in %d s" % (team.name, vpid, BOT_SHUTTLE_RESPAWN // 1000))
			return
		# seated in the step it's made
		GameUnits.EnterUser(vpid, pilot)
		psp = Property.CAccess(pilot).soldierunit
		if psp and GameUnitSoldier.CurrentVehicle(psp) == vpid :
			s["stage"], s["since"] = "pad", gametime
		else :
			s["stage"], s["since"] = "boarding pilot", gametime
		LOG("KingOfTheHill: %s's shuttle %x (%s) on its pad at (%f,%f), %d m from the Zone centre, pilot '%s' %x" % (team.name, vpid, heli, x, z, int(d * 10), GamePlay.GetPlayerName(pilot), pilot))


	def ShuttleLost(self, team, s, gametime, why) :
		# a new one comes BOT_SHUTTLE_RESPAWN later
		s["stage"], s["since"] = "lost", gametime
		LOG("KingOfTheHill: %s's shuttle %x is lost (%s); a new one in %d s" % (team.name, s["vehicle"], why, BOT_SHUTTLE_RESPAWN // 1000))


	def EndingShuttleStep(self, team, s, gametime) :
		# no new passengers; it finishes its trip, then goes
		if not s.get("ending") :
			s["ending"] = True
			why = "has %d humans" % len(self.Humans(team))
			human = self.PilotWanted(team) and self.HumanTransportPilot(team)
			if human :
				why = "has '%s' flying transport %x" % (GamePlay.GetPlayerName(human[0]), human[1])
			LOG("KingOfTheHill: %s %s: its shuttle %x finishes its trip, then goes with its pilot" % (team.name, why, s["vehicle"]))
		if s["stage"] in ("lost", "boarding pilot") or (s["stage"] == "pad" and not self.ShuttleAboard(s)) :
			self.EndShuttle(team, s, gametime)
			return
		s["full"] = True		# on the pad: take off now with whoever's aboard
		self.ShuttleStep(team, s, gametime)


	def EndShuttle(self, team, s, gametime) :
		# removes the helicopter and its pilot together, as the game removes vehicles
		vpid, pilot = s["vehicle"], s["pilot"]
		if vpid and MsgSys.PropertyExists(vpid) and not self.ClearBoarders(vpid, gametime) :
			return
		name = pilot and GamePlay.GetPlayerName(pilot) or ""
		if vpid and MsgSys.PropertyExists(vpid) :
			GameUnits.EjectUsers(vpid)
			Property.Delete(vpid)
		if pilot and Property.CAccess(pilot) :
			self.BotLeaves(pilot, gametime)
		s["vehicle"], s["pilot"], s["stage"], s["since"], s["passengers"], s["ending"] = 0, 0, "ended", gametime, [], False
		LOG("KingOfTheHill: %s's shuttle %x has gone; its pilot '%s' %x leaves" % (team.name, vpid, name, pilot))


	def ShuttleAboard(self, s) :
		return [ g for g in s["passengers"] if self.riders.has_key(g) and self.riders[g]["vehicle"] == s["vehicle"] ]


	def ShuttleOrder(self, team, s, x, z, label, gametime) :
		# the pilot gives himself the order, so no human commander is needed
		try :
			Util.MakeMoveOrder(s["pilot"], x, z, s["pilot"])
		except Exception, e :
			LOG("KingOfTheHill: %s's shuttle %x: order to %s raised %s" % (team.name, s["vehicle"], label, e))
			self.ShuttleLost(team, s, gametime, "its order failed")
			return False
		s["ordered"] = gametime
		return True


	def OrderLostToSleep(self, s, gametime) :
		# the pilot slept since his last order, so give it again
		return s.get("ordered", 0) <= self.lastasleep and self.BotsAwake(gametime)


	def ShuttleStep(self, team, s, gametime) :
		vpid = s["vehicle"]
		pilot = Property.CAccess(s["pilot"])
		psp = pilot and pilot.soldierunit
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
			self.ShuttleLost(team, s, gametime, "destroyed")
			return
		if not psp or GameUnitSoldier.IsDead(psp) :
			self.ShuttleLost(team, s, gametime, "its pilot is dead")
			return
		if s["stage"] == "boarding pilot" :
			GameUnits.EnterUser(vpid, s["pilot"])
			s["stage"], s["since"] = "pad", gametime
			return
		if GameUnitSoldier.CurrentVehicle(psp) != vpid :
			self.ShuttleLost(team, s, gametime, "its pilot is out")
			return
		try :
			hx, hy, hz = GameUnits.GetExitPosition(vpid)
		except Exception :
			return
		height = hy - sgp.HeightAt(hx, hz)
		c = self.zonecentre
		dist = math.hypot(hx - c.x, hz - c.z)
		aboard = self.ShuttleAboard(s)
		# ground speed, units a second
		speed = 0.0
		if s.get("prev") and gametime > s["prev"][0] :
			speed = math.hypot(hx - s["prev"][1], hz - s["prev"][2]) * 1000.0 / (gametime - s["prev"][0])
		s["prev"] = (gametime, hx, hz)
		heli, px, pz, heading = self.ShuttlePad(team)

		if s["stage"] == "pad" :
			self.ShuttleHumanSeats(team, s)
			s["passengers"] = aboard
			if not s.get("seats") and not aboard and not [ b for b in self.boarding.values() if b["vehicle"] == vpid ] :
				s["seats"] = self.FreeSeats(vpid)
				LOG("KingOfTheHill: %s's shuttle %x has %d passenger seats" % (team.name, vpid, s["seats"]))
			if aboard and not self.FreeSeats(vpid) :
				s["full"] = True
			# after the fill time no more bots are called, and it waits up to BOT_SHUTTLE_WAIT_TIME for those
			# still walking to it; and until the bots are awake, or the pilot ignores the order
			late = aboard and gametime - s["first"] >= BOT_SHUTTLE_FILL_TIME
			walking = [ b for b in self.boarding.values() if b["vehicle"] == vpid ]
			waited = gametime - s["first"] >= BOT_SHUTTLE_FILL_TIME + BOT_SHUTTLE_WAIT_TIME
			if aboard and (s["full"] or (late and (not walking or waited))) and self.BotsAwake(gametime) :
				(dx, dz), via = self.ShuttleRoute(team, s, hx, hz, self.ShuttleDropSpots(team, KingOfTheHillZone.ShuttleWaypoint(self.mapname, team.tid) or (hx, hz), gametime))
				ox, oz = via or (dx, dz)
				if self.ShuttleOrder(team, s, ox, oz, via and "a waypoint on the way to its drop spot" or "its drop spot, %d m from the Zone centre" % int(math.hypot(dx - c.x, dz - c.z) * 10), gametime) :
					s["stage"], s["since"], s["airborne"], s["drop"], s["via"] = "outbound", gametime, False, (dx, dz), via
					if s.get("squad") :
						self.flownsquads[s["squad"]] = True
					left = [ g for g in self.basewait.keys() if self.botteam.get(g) == team.tid and not g in aboard and s.get("squad") and self.botsquad.get(g, 0) <= s["squad"] ]
					LOG("KingOfTheHill: %s's shuttle %x takes off with %d bots of squad %s; %d of it or older left waiting" % (team.name, vpid, len(aboard), s.get("squad"), len(left)))
				return
			if not s["full"] and not late :
				self.BoardShuttle(team, s, gametime)
			return

		if s["stage"] == "outbound" :
			if height >= BOT_SHUTTLE_DROP_HEIGHT :
				s["airborne"] = True
			if s.get("via") :
				if math.hypot(hx - s["via"][0], hz - s["via"][1]) <= BOT_SHUTTLE_VIA_NEAR :
					if self.ShuttleOrder(team, s, s["drop"][0], s["drop"][1], "its drop spot, from its waypoint", gametime) :
						s["via"] = None
				elif self.OrderLostToSleep(s, gametime) :
					self.ShuttleOrder(team, s, s["via"][0], s["via"][1], "its waypoint, again after the bots slept", gametime)
				return
			# drop in the slow final approach so jumpers aren't hit
			near = math.hypot(hx - s["drop"][0], hz - s["drop"][1])
			ready = near <= BOT_SHUTTLE_DROP_NEAR and speed <= BOT_SHUTTLE_DROP_SPEED and height >= BOT_SHUTTLE_DROP_HEIGHT
			landed = s["airborne"] and height < BOT_CHUTE_FALL		# came down before the drop
			if aboard and (ready or landed) :
				LOG("KingOfTheHill: %s's shuttle %x drops %d bots at %.2f above the ground, %.1f m/s, %d m from its drop spot, %d m from the Zone centre at bearing %d%s" % (team.name, vpid, len(aboard), height, speed * 10, int(near * 10), int(dist * 10),
					math.degrees(math.atan2(hx - c.x, c.z - hz)) % 360, landed and not ready and " (it had landed)" or ""))
				self.DropBots(aboard, gametime)
				s["stage"], s["since"], s["dropuntil"] = "dropping", gametime, gametime + len(aboard) * 1000 + 1000
			elif not aboard :
				s["stage"], s["since"], s["dropuntil"] = "dropping", gametime, gametime
			elif self.OrderLostToSleep(s, gametime) :
				self.ShuttleOrder(team, s, s["drop"][0], s["drop"][1], "its drop spot, again after the bots slept", gametime)
			return

		if s["stage"] == "dropping" :
			if gametime >= s["dropuntil"] :
				via = KingOfTheHillZone.HomeWaypoint(self.mapname, team.tid)		# home by the map's waypoint, if it has one for the team
				ox, oz = via or (px, pz)
				if self.ShuttleOrder(team, s, ox, oz, via and "a waypoint on the way to its pad" or "its pad", gametime) :
					s["stage"], s["since"], s["via"] = "homebound", gametime, via
			return

		if s["stage"] == "homebound" :
			# landed once it has come down at its pad and stands still
			if not s.get("via") and height < BOT_CHUTE_FALL and math.hypot(hx - px, hz - pz) <= 2.0 :
				s["down"] = True
			if not s.get("via") and not s.get("down") and self.HoldShuttle(team, s, hx, hz, px, pz, gametime) :
				return
			if s.get("via") :
				if math.hypot(hx - s["via"][0], hz - s["via"][1]) <= BOT_SHUTTLE_VIA_NEAR :
					if self.ShuttleOrder(team, s, px, pz, "its pad, from its waypoint", gametime) :
						s["via"] = None
				elif self.OrderLostToSleep(s, gametime) :
					self.ShuttleOrder(team, s, s["via"][0], s["via"][1], "its waypoint, again after the bots slept", gametime)
			elif speed < 0.01 and height < BOT_CHUTE_FALL and not self.HumanAlive() :
				self.ShuttleLost(team, s, gametime, "it came down while the bots slept")
			elif speed < 0.01 and s.get("down") :
				s["stage"], s["since"], s["passengers"], s["first"], s["full"], s["squad"], s["down"] = "pad", gametime, [], 0, False, None, False
				s["trips"] += 1
			elif self.OrderLostToSleep(s, gametime) :
				self.ShuttleOrder(team, s, px, pz, "its pad, again after the bots slept", gametime)


	def PadVehicles(self, team, but = 0) :
		# the vehicles on or beside the team's pad, except one
		heli, x, z, heading = self.ShuttlePad(team)
		owners = {}
		for it in Item.GetItemsInSphere(x, sgp.HeightAt(x, z), z, BOT_PAD_CLEAR, "seat") :
			vpid = Item.GetOwner(it)
			if vpid and vpid != but and MsgSys.PropertyExists(vpid) and DI.getFCC(vpid) in (DI.T_FLYER, DI.T_VEHICLE) :
				owners[vpid] = True
		return owners.keys()


	def PadFree(self, team, but, gametime) :
		# whether the team's shuttle can land or be made. A vehicle left on the pad is removed in the end (BOT_PAD_ABANDONED)
		there = self.PadVehicles(team, but)
		if not there :
			self.padblocked.pop(team.tid, None)
			return True
		if not self.padblocked.has_key(team.tid) :
			self.padblocked[team.tid] = gametime
			LOG("KingOfTheHill: %s's shuttle waits: %s on its pad" % (team.name, ", ".join([ "%s %x" % (GameUnitVehicle.GetGameName(v), v) for v in there ])))
		if gametime - self.padblocked[team.tid] >= BOT_PAD_ABANDONED :
			heli, x, z, heading = self.ShuttlePad(team)
			if not self.HumansNear(None, Vector3(x, 0.0, z), BOT_PAD_PLAYER) :
				for vpid in there :
					if not Util.Aboard(vpid) :
						LOG("KingOfTheHill: %s %x left on %s's shuttle pad is removed" % (GameUnitVehicle.GetGameName(vpid), vpid, team.name))
						Property.Delete(vpid)
		return False


	def HoldShuttle(self, team, s, hx, hz, px, pz, gametime) :
		# True while a shuttle coming home keeps off its pad because a vehicle is on it: it flies to and fro between
		# two spots BOT_PAD_HOLD from the pad, on the side it comes from, and turns before it slows down to land
		if math.hypot(hx - px, hz - pz) > BOT_PAD_HOLD and not s.get("hold") :
			return False
		if self.PadFree(team, s["vehicle"], gametime) :
			if s.get("hold") and self.ShuttleOrder(team, s, px, pz, "its pad, now free", gametime) :
				s["hold"] = None
				LOG("KingOfTheHill: %s's shuttle %x lands: its pad is free" % (team.name, s["vehicle"]))
			return False
		h = s.get("hold")
		if not h :
			x, z = KingOfTheHillZone.HomeWaypoint(self.mapname, team.tid) or s["drop"]
			a = math.atan2(x - px, z - pz)
			h = s["hold"] = [ (px + BOT_PAD_HOLD * math.sin(b), pz + BOT_PAD_HOLD * math.cos(b)) for b in (a - 0.7, a + 0.7) ]
		elif math.hypot(hx - h[0][0], hz - h[0][1]) <= BOT_SHUTTLE_VIA_NEAR :
			h.reverse()
		elif not self.OrderLostToSleep(s, gametime) :
			return True
		self.ShuttleOrder(team, s, h[0][0], h[0][1], "a spot to wait at", gametime)
		return True


	def RouteClear(self, points) :
		# whether a flight along points (x, z) never meets ground rising more than BOT_SHUTTLE_CLIMB_LIMIT within
		# BOT_SHUTTLE_CLIMB_DISTANCE ahead, over all its legs, on the centre line and BOT_SHUTTLE_CORRIDOR to each side
		ahead = max(1, int(BOT_SHUTTLE_CLIMB_DISTANCE / BOT_SHUTTLE_PATH_STEP))
		for off in (0.0, BOT_SHUTTLE_CORRIDOR, -BOT_SHUTTLE_CORRIDOR) :
			h = []
			for (x0, z0), (x1, z1) in zip(points, points[1:]) :
				d = math.hypot(x1 - x0, z1 - z0) or 1.0
				sx, sz = -(z1 - z0) / d, (x1 - x0) / d
				n = max(1, int(d / BOT_SHUTTLE_PATH_STEP))
				h.extend([ sgp.HeightAt(x0 + (x1 - x0) * i / n + sx * off, z0 + (z1 - z0) * i / n + sz * off) for i in range(n) ])
			h.append(sgp.HeightAt(points[-1][0], points[-1][1]))
			for i in range(len(h)) :
				if max(h[i:i + ahead + 1]) - h[i] > BOT_SHUTTLE_CLIMB_LIMIT :
					return False
		return True


	def ShuttleRoute(self, team, s, hx, hz, targets) :
		# the flight to the drop, (target, waypoint): on a map with a waypoint for the team (MAPS "flight") always by way of it, to the first
		# target that clears from there, or the first; otherwise the first target it can fly to straight from
		# (hx, hz), or straight to the first. Waypoint None for a straight flight.
		via = KingOfTheHillZone.ShuttleWaypoint(self.mapname, team.tid)
		for i in range(not via and len(targets) or 0) :
			x, z = targets[i]
			if self.RouteClear([ (hx, hz), (x, z) ]) :
				if i :
					LOG("KingOfTheHill: %s's shuttle %x: a straight flight to its drop spot clears the ground at try %d of %d" % (team.name, s["vehicle"], i + 1, len(targets)))
				return (x, z), None
		if via :
			for i in range(len(targets)) :
				x, z = targets[i]
				if self.RouteClear([ (hx, hz), via, (x, z) ]) :
					LOG("KingOfTheHill: %s's shuttle %x: flying to its drop spot by way of its map waypoint (%f,%f), try %d of %d" % (team.name, s["vehicle"], via[0], via[1], i + 1, len(targets)))
					return (x, z), via
			LOG("KingOfTheHill: %s's shuttle %x: no flight to its drop spot clears the ground; flying by way of its map waypoint anyway" % (team.name, s["vehicle"]))
			return targets[0], via
		LOG("KingOfTheHill: %s's shuttle %x: no straight flight to its drop spot clears the ground, and the map has no waypoint for it; flying straight" % (team.name, s["vehicle"]))
		return targets[0], None


	def ShuttleDriverSeat(self, vpid) :
		# the helicopter's driver seat item (UserValue 0 bit 4), or 0
		try :
			r = Property.CAccess(vpid)
			for it in Item.GetItemsInSphere(r.Position.x, r.Position.y, r.Position.z, 2.0, "seat") :
				if Item.GetOwner(it) == vpid and Item.GetUserValue(it, 0) & 4 :
					return it
		except Exception, e :
			LOG("KingOfTheHill: shuttle %x seats raised %s" % (vpid, e))
		return 0


	def ShuttleHumanSeats(self, team, s) :
		# keeps the driver seat unlocked on the pad; a team human whose request for it was refused
		# (the pilot sits there) is seated aboard
		vpid = s["vehicle"]
		seat = self.ShuttleDriverSeat(vpid)
		if not seat :
			return
		if Item.GetUserValue(seat, 1) :
			Item.SetUserValue(seat, 1, 0)
		seen = s.setdefault("asked", {})
		for gmpid in self.cid2gm.values() :
			gm = Property.CAccess(gmpid)
			pl = gm and gm.team == team.pid and gm.player and Property.CAccess(gm.player)
			ia = pl and pl.iteminteract and MsgSys.PropertyExists(pl.iteminteract) and Property.CAccess(pl.iteminteract)
			if not ia :
				continue
			last = seen.get(gmpid)
			seen[gmpid] = ia.event_trigger
			sp = gm.soldierunit
			if last is None or last == ia.event_trigger or ia.event != 4 or ia.item != seat or not sp or ia.UserID != sp :
				continue
			if GameUnitSoldier.IsDead(sp) or GameUnitSoldier.CurrentVehicle(sp) :
				continue
			GameUnits.EnterUser(vpid, gmpid)
			LOG("KingOfTheHill: %s asked for %s's shuttle %x's pilot seat; seated aboard: %s" % (GamePlay.GetPlayerName(gmpid), team.name, vpid, GameUnitSoldier.CurrentVehicle(sp) == vpid))


	def BoardShuttle(self, team, s, gametime) :
		# the next waiting bot walks to the shuttle; with its team waiting beside the pad, only one already there.
		# A trip takes the oldest squad that hasn't flown, chosen while nobody is aboard or walking to it, and
		# any bots left behind by older ones.
		vpid = s["vehicle"]
		if not self.ShuttleAboard(s) and not [ b for b in self.boarding.values() if b["vehicle"] == vpid ] :
			fresh = [ self.botsquad.get(g, 0) for g in self.basewait.keys() if self.botteam.get(g) == team.tid and not self.flownsquads.has_key(self.botsquad.get(g, 0)) ]
			s["squad"] = fresh and min(fresh) or None
		self.SendBoarder(team, vpid, s["pilot"], gametime, bool(self.padwait.has_key(team.tid) or KingOfTheHillZone.PadWaitSpot(self.mapname, team.tid)), s.get("squad"))


	#
	# The bot attack helicopter: stage "out" (to the Hot Zone), "passes", "home", then "gone".
	#

	def GunshipTick(self, gametime) :
		if not self.botscreated :
			return
		s = self.gunship
		if s and s["stage"] != "gone" :
			self.GunshipStep(s, gametime)
		elif not self.nextgunship :
			self.nextgunship = gametime + random.randint(BOT_GUNSHIP_FIRST[0], BOT_GUNSHIP_FIRST[1])
		elif gametime >= self.nextgunship and self.BotsAwake(gametime) :
			ready = [ team for team in self.teams if BOT_GUNSHIPS.has_key(team.tid) and self.GunshipPadFree(team) ]
			if ready :
				self.NewGunship(random.choice(ready), gametime)


	def GunshipPadFree(self, team) :
		# the team's shuttle is on its trip, well away, and no vehicle stands on its pad
		s = self.shuttles.get(team.tid)
		if not self.ShuttlePad(team) or not s or s["stage"] not in ("outbound", "dropping") or not s.get("prev") :
			return False
		heli, x, z, heading = self.ShuttlePad(team)
		if math.hypot(s["prev"][1] - x, s["prev"][2] - z) < BOT_GUNSHIP_AWAY :
			return False
		return not self.PadVehicles(team)


	def NewGunship(self, team, gametime) :
		old = self.gunship
		if old and MsgSys.PropertyExists(old["vehicle"]) :		# the last one's wreck
			GameUnits.EjectUsers(old["vehicle"])
			Property.Delete(old["vehicle"])
		self.gunship = None
		self.nextgunship = gametime + BOT_GUNSHIP_AGAIN[0]		# unless it takes off
		group = self.ShuttleGroup(team)
		if not group :
			return
		x, z, heading = self.ShuttlePad(team)[1:]
		y = sgp.HeightAt(x, z)
		heli = BOT_GUNSHIPS[team.tid]
		s = { "vehicle" : 0, "team" : team, "crew" : [], "stage" : "out", "since" : gametime, "airborne" : False, "ordered" : 0, "goal" : None, "target" : None, "until" : 0, "seen" : {}, "gun" : 0, "looked" : 0, "enemy" : 0, "last" : None, "fired" : 0, "shots" : 0, "moved" : None, "tried" : {}, "enemy since" : 0 }
		try :
			qx, qy, qz, qw = default.Euler2Quaternion(heading, 0, 0)
			vpid = s["vehicle"] = Common.RespawnVehicle(DI.T_FLYER, heli, Vector3(x, y, z), (qx, qy, qz, qw), "KingOfTheHill %s Gunship" % team.name)
			if not vpid :
				LOG("KingOfTheHill: %s's attack helicopter (%s) returned 0" % (team.name, heli))
				return
			self.gunship = s
			bx, bz = x - math.cos(math.radians(heading)) * 1.5, z + math.sin(math.radians(heading)) * 1.5
			gmpid = Common.AddBot("Soldier", self.BotName(team, "gunship"), bx, sgp.HeightAt(bx, bz), bz, group, team.tid, 0.0, "", "bloss-nich-nackich", BOT_EQUIPMENT, BOT_PILOT_TYPE, [ BOT_PILOT_ARMOUR ])
			if gmpid :
				s["crew"].append(gmpid)
				GameUnits.EnterUser(vpid, gmpid)
				seat = self.ShuttleDriverSeat(vpid)
				if seat :
					Item.SetUserValue(seat, 1, 1)
				s["gun"] = Util.VehicleItem(vpid, BOT_GUNSHIP_GUNS[heli][0])
		except Exception, e :
			LOG("KingOfTheHill: %s's attack helicopter raised %s" % (team.name, e))
		seated = [ g for g in s["crew"] if GameUnitSoldier.CurrentVehicle(Property.CAccess(g).soldierunit) == s["vehicle"] ]
		if not seated or not s["gun"] :
			self.EndGunship(s, gametime, seated and "no gun" or "no pilot")
			return
		via = KingOfTheHillZone.ShuttleWaypoint(self.mapname, team.tid)
		s["via"] = via
		LOG("KingOfTheHill: %s's attack helicopter %x (%s) takes off, pilot %x" % (team.name, s["vehicle"], heli, s["crew"][0]))
		self.GunshipGoal(s, via or self.GunshipPass(x, z), gametime)


	def GunshipPass(self, hx, hz) :
		# the end of a pass from (hx, hz) over the Hot Zone, a little to one side; the first of some that clears the ground
		h = self.hotzonecentre
		a = math.atan2(h.x - hx, h.z - hz)
		spots = []
		for i in range(BOT_SHUTTLE_ROUTE_TRIES) :
			b = a + random.uniform(-0.5, 0.5) * (1 + i * 0.25)
			spot = (h.x + BOT_GUNSHIP_PASS * math.sin(b), h.z + BOT_GUNSHIP_PASS * math.cos(b))
			if self.RouteClear([ (hx, hz), spot ]) :
				return spot
			spots.append(spot)
		return spots[0]


	def GunshipTraffic(self, s, gametime) :
		# the other helicopters in the air: (x, z, speed east, speed south), units and units a second
		vehicles = [ o["vehicle"] for o in self.shuttles.values() if o["vehicle"] ]
		vehicles.extend([ GameUnitSoldier.CurrentVehicle(gm.soldierunit) for gmpid, gm in self.Humans(None, True) ])
		traffic, seen = [], {}
		for vpid in vehicles :
			if not vpid or vpid == s["vehicle"] or seen.has_key(vpid) or not MsgSys.PropertyExists(vpid) or DI.getFCC(vpid) != DI.T_FLYER :
				continue
			try :
				x, y, z = GameUnits.GetExitPosition(vpid)
			except Exception :
				continue
			seen[vpid] = (gametime, x, z)
			last = s["seen"].get(vpid)
			if y - sgp.HeightAt(x, z) >= BOT_CHUTE_FALL :
				t = last and (gametime - last[0]) / 1000.0
				traffic.append((x, z, t and (x - last[1]) / t or 0.0, t and (z - last[2]) / t or 0.0))
		s["seen"] = seen
		return traffic


	def GunshipClearance(self, hx, hz, target, traffic) :
		# how near it would come to another helicopter on its way to target, in units
		d = math.hypot(target[0] - hx, target[1] - hz)
		dx, dz = d and (target[0] - hx) / d or 0.0, d and (target[1] - hz) / d or 0.0
		nearest = 1000.0
		for x, z, vx, vz in traffic :
			for t in range(BOT_GUNSHIP_AHEAD + 1) :
				m = min(d, t * BOT_GUNSHIP_SPEED)
				nearest = min(nearest, math.hypot(hx + dx * m - x - vx * t, hz + dz * m - z - vz * t))
		return nearest


	def GunshipGoal(self, s, goal, gametime) :
		s["goal"], s["since goal"] = goal, gametime
		self.GunshipOrder(s, goal, gametime)


	def GunshipGiveWay(self, s, hx, hz, gametime) :
		# True while it steers clear of other helicopters: it flies to whichever of 12 spots round it leaves the most room
		traffic = self.GunshipTraffic(s, gametime)
		room = self.GunshipClearance(hx, hz, s["goal"], traffic)
		if room >= BOT_GUNSHIP_CLEAR :
			if s["target"] != s["goal"] :
				self.GunshipOrder(s, s["goal"], gametime)
			return False
		if s["target"] == s["goal"] or self.GunshipClearance(hx, hz, s["target"], traffic) < BOT_GUNSHIP_CLEAR or math.hypot(hx - s["target"][0], hz - s["target"][1]) <= BOT_GUNSHIP_NEAR :
			spots = []
			for i in range(12) :
				a = i * math.pi / 6
				spot = (hx + 25.0 * math.sin(a), hz + 25.0 * math.cos(a))
				if self.RouteClear([ (hx, hz), spot ]) :
					spots.append((self.GunshipClearance(hx, hz, spot, traffic), spot))
			if spots and max(spots)[0] > room :
				if s["target"] == s["goal"] :
					LOG("KingOfTheHill: attack helicopter %x gives way: %d m from another helicopter on its course, %d m on the new one" % (s["vehicle"], room * 10, max(spots)[0] * 10))
				self.GunshipOrder(s, max(spots)[1], gametime)
		return True


	def GunshipOrder(self, s, target, gametime) :
		try :
			Util.MakeMoveOrder(s["crew"][0], target[0], target[1], s["crew"][0])
		except Exception, e :
			LOG("KingOfTheHill: attack helicopter %x order raised %s" % (s["vehicle"], e))
		s["target"], s["ordered"] = target, gametime


	def GunshipStep(self, s, gametime) :
		vpid = s["vehicle"]
		pilot = Property.CAccess(s["crew"][0])
		psp = pilot and pilot.soldierunit
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
			self.EndGunship(s, gametime, "destroyed", True)
			return
		if not psp or GameUnitSoldier.IsDead(psp) or GameUnitSoldier.CurrentVehicle(psp) != vpid :
			self.EndGunship(s, gametime, "its pilot is dead or out", True)
			return
		try :
			hx, hy, hz = GameUnits.GetExitPosition(vpid)
		except Exception :
			return
		if hy - sgp.HeightAt(hx, hz) >= BOT_SHUTTLE_DROP_HEIGHT :
			s["airborne"] = True
		if gametime - s["since"] >= BOT_GUNSHIP_LIFE or (not s["airborne"] and gametime - s["since"] >= BOT_GUNSHIP_TAKEOFF) :
			self.EndGunship(s, gametime, s["airborne"] and "out too long" or "it didn't take off")
			return
		if not s["moved"] or math.hypot(hx - s["moved"][0], hz - s["moved"][1]) >= 1.0 or not s["airborne"] or not self.BotsAwake(gametime) :
			s["moved"] = (hx, hz, gametime)
		elif gametime - s["moved"][2] >= BOT_GUNSHIP_STUCK :
			self.EndGunship(s, gametime, "it came down")
			return
		if s["ordered"] <= self.lastasleep :
			if self.BotsAwake(gametime) :
				self.GunshipOrder(s, s["target"], gametime)		# the pilot slept since his last order
			return
		if s["stage"] == "home" and s["goal"] != s["via"] and math.hypot(hx - s["goal"][0], hz - s["goal"][1]) <= BOT_GUNSHIP_AWAY :
			self.EndGunship(s, gametime, "home again")
			return
		if s["airborne"] and self.GunshipGiveWay(s, hx, hz, gametime) :
			return
		h = self.hotzonecentre
		near = math.hypot(hx - s["goal"][0], hz - s["goal"][1]) <= BOT_GUNSHIP_NEAR
		if s["stage"] == "home" :
			if near :
				self.GunshipGoal(s, self.ShuttlePad(s["team"])[1:3], gametime)		# it is at its waypoint
			return
		if s["stage"] == "out" and math.hypot(hx - h.x, hz - h.z) <= BOT_GUNSHIP_PASS :
			s["stage"], s["until"] = "passes", gametime + BOT_GUNSHIP_STAY
			LOG("KingOfTheHill: attack helicopter %x is at the Hot Zone" % vpid)
		if s["stage"] == "passes" and gametime >= s["until"] :
			s["stage"] = "home"
			LOG("KingOfTheHill: attack helicopter %x flies home" % vpid)
			self.GunshipGoal(s, s["via"] or self.ShuttlePad(s["team"])[1:3], gametime)
		elif near or (s["stage"] == "passes" and gametime - s["since goal"] >= BOT_GUNSHIP_ORDER_TIME) :
			self.GunshipGoal(s, self.GunshipPass(hx, hz), gametime)


	def GunshipAim(self, s, pos) :
		# (up, left) in radians for its gun at a soldier at pos; None if they are out of its reach or behind a hill
		name, gun, tilt, side, highest, lowest, power = BOT_GUNSHIP_GUNS[BOT_GUNSHIPS[s["team"].tid]]
		r = Property.CAccess(s["vehicle"])
		o = Property.CAccess(r.SGPObjectPropertyID)
		p, q, v = o.Position, o.Rotation, r.Velocity
		if math.hypot(pos.x - p.x, pos.z - p.z) > BOT_GUNSHIP_RANGE :
			return None
		gx, gy, gz = Util.Turned(q, gun)
		x, y, z = Util.Turned(q, (pos.x - p.x - gx - v.x * BOT_GUNSHIP_LEAD, pos.y + 0.1 - p.y - gy - v.y * BOT_GUNSHIP_LEAD, pos.z - p.z - gz - v.z * BOT_GUNSHIP_LEAD), True)
		t = math.radians(tilt)
		y, z = y * math.cos(t) + z * math.sin(t), z * math.cos(t) - y * math.sin(t)
		up, left = math.atan2(y, math.hypot(x, z)) + t, math.atan2(-x, -z)
		if not -math.radians(lowest) < up < math.radians(highest) or abs(left) > math.radians(side) :
			return None
		if Util.GroundBetween((p.x, p.y, p.z), (pos.x, pos.y + 0.15, pos.z)) :
			return None
		return up, left


	def GunTargetPosition(self, tp) :
		# where a target of the script's guns is: a soldier on foot or a vehicle a player drives, else None
		if not tp or not MsgSys.PropertyExists(tp) :
			return None
		if DI.getFCC(tp) == DI.T_SOLDIER :
			if GameUnitSoldier.IsDead(tp) or GameUnitSoldier.CurrentVehicle(tp) :
				return None
			return Util.SoldierPosition(tp)
		if GameUnitVehicle.IsDestroyed(tp) or GameUnitVehicle.GetDriver(tp) not in self.cid2gm.values() :
			return None
		return Util.VehiclePosition(tp)


	def GunTarget(self, s, gametime, aim, reach, power, skip = {}) :
		# what the script's gun on s (the helicopter or the car) shoots at: the target it has while aim(s, position)
		# allows, for s["hold"] ms, else the nearest within reach it hasn't tried, else the one it tried longest ago.
		# Targets are enemies on foot, and vehicles enemy players drive that a gun of that power hurts.
		# skip: targets it leaves alone until a time
		tp = s["enemy"]
		pos = self.GunTargetPosition(tp)
		if pos is not None and aim(s, pos) :
			if gametime - s["enemy since"] < s.get("hold", BOT_GUNSHIP_TARGET_TIME) :
				return tp
			s["tried"][tp] = gametime
		near, r = [], Property.CAccess(s["vehicle"])
		for gmpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
			if DI.getFCC(gmpid) != DI.T_GAMEMAIN : continue
			gm = Property.CAccess(gmpid)
			if not gm or not gm.team or gm.team == s["team"].pid : continue
			pos = KingOfTheHillZone.LivingSoldierPosition(gm)
			if pos is None or GameUnitSoldier.CurrentVehicle(gm.soldierunit) : continue
			d = math.hypot(pos.x - r.Position.x, pos.z - r.Position.z)
			if d <= reach and skip.get(gm.soldierunit, 0) <= gametime :
				near.append((s["tried"].get(gm.soldierunit, 0), d, gm.soldierunit, Vector3(pos.x, pos.y, pos.z)))
		for gmpid, gm in self.Humans(None, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if not vpid or gm.team == s["team"].pid or GameUnitVehicle.GetDriver(vpid) != gmpid or skip.get(vpid, 0) > gametime : continue
			pos = self.GunTargetPosition(vpid)
			d = pos is not None and math.hypot(pos.x - r.Position.x, pos.z - r.Position.z)
			if pos is not None and d <= reach and power - Util.Armour(vpid) >= BOT_GUN_HURTS :
				near.append((s["tried"].get(vpid, 0), d, vpid, pos))
		near.sort()
		for tried, d, tp, pos in near :
			if aim(s, pos) :
				return tp
		return 0


	def GunshipFire(self, gametime) :
		# every step: the script is its gunner, and the rounds are its pilot's
		s = self.gunship
		if not s or s["stage"] == "gone" or not s["airborne"] :
			return
		vpid, gun = s["vehicle"], s["gun"]
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) or not MsgSys.PropertyExists(gun) or Property.CAccess(gun).UserID :
			return
		pilot = Property.CAccess(s["crew"][0])
		user = pilot and pilot.soldierunit
		if not user or GameUnitSoldier.IsDead(user) or GameUnitSoldier.CurrentVehicle(user) != vpid :
			return
		if gametime - s["looked"] >= BOT_GUNSHIP_LOOK_TIME :
			s["looked"] = gametime
			enemy = self.GunTarget(s, gametime, self.GunshipAim, BOT_GUNSHIP_RANGE, BOT_GUNSHIP_GUNS[BOT_GUNSHIPS[s["team"].tid]][6])
			if enemy != s["enemy"] or gametime - s["enemy since"] >= BOT_GUNSHIP_TARGET_TIME :
				s["enemy"], s["enemy since"], s["last"] = enemy, gametime, None
		pos = self.GunTargetPosition(s["enemy"])
		if pos is None :
			return
		aim, last = self.GunshipAim(s, pos), s["last"]
		s["last"] = aim
		if not aim :
			return
		if last :		# where the target will be in a step
			aim = (2 * aim[0] - last[0], 2 * aim[1] - last[1])
		off = math.radians(BOT_GUNSHIP_SCATTER)
		Util.GunEvent(gun, user, 13, (aim[0] + random.uniform(-off, off), aim[1] + random.uniform(-off, off)))
		if gametime - s["fired"] >= BOT_GUNSHIP_FIRE_TIME :
			s["fired"] = gametime
			s["shots"] += 1
			Util.GunEvent(gun, user, 7)
			Util.GunEvent(gun, user, 9)


	def EndGunship(self, s, gametime, why, wreck = False) :
		# the helicopter goes with its crew; a wreck stays until the next one comes
		vpid = s["vehicle"]
		if vpid and not wreck and MsgSys.PropertyExists(vpid) :
			GameUnits.EjectUsers(vpid)
			Property.Delete(vpid)
		for gmpid in s["crew"] :
			if Property.CAccess(gmpid) and not self.leaving.has_key(gmpid) :
				self.BotLeaves(gmpid, gametime)
		s["stage"] = "gone"
		self.nextgunship = gametime + random.randint(BOT_GUNSHIP_AGAIN[0], BOT_GUNSHIP_AGAIN[1])
		LOG("KingOfTheHill: %s's attack helicopter %x has gone (%s) after %d s and %d rounds; the next in %d s at the earliest" % (s["team"].name, vpid, why, (gametime - s["since"]) // 1000, s["shots"], (self.nextgunship - gametime) // 1000))


	#
	# The bot armoured car: stage "drive" (along its route), "there" (in the Zone, for good), "stuck", then "gone".
	#

	def CarTick(self, gametime) :
		if not self.botscreated or not CAR_ROUTES.has_key(self.mapname) :
			return
		for s in self.cars.values() :
			if s["stage"] != "gone" :
				self.CarStep(s, gametime)
		self.ArmourWatch(gametime)
		if not self.nextcar :
			self.nextcar = gametime + random.randint(BOT_CAR_FIRST[0], BOT_CAR_FIRST[1])
		if not self.BotsAwake(gametime) :
			return
		for team in self.teams :
			if self.carrest.get(team.tid, 0) <= gametime and self.CarDue(team) :
				car = self.CarAnswer(team, gametime)
				if car :
					self.NewCar(team, car, gametime)
		if gametime >= self.nextcar :
			turns = CAR_ROUTES[self.mapname].keys()
			turns.sort()
			i = turns.index(self.carturn or random.choice(turns))
			for tid in turns[i:] + turns[:i] :		# the next team in turn without a car
				team = self.TeamByID(tid)
				if team and self.CarDue(team) :
					self.nextcar = gametime + random.randint(BOT_CAR_AGAIN[0], BOT_CAR_AGAIN[1])
					self.carturn = turns[(turns.index(tid) + 1) % len(turns)]
					self.NewCar(team, random.choice(self.CarChoice(team)), gametime)
					break


	def CarDue(self, team) :
		# the team has a route here, no car, and nothing stands where it is made
		points = CAR_ROUTES[self.mapname].get(team.tid)
		s = self.cars.get(team.tid)
		if not points or s and s["stage"] != "gone" :
			return False
		x, z = points[0]
		return not Item.GetItemsInSphere(x, sgp.HeightAt(x, z), z, 1.5, "seat")


	def CarChoice(self, team) :
		return BOT_CAR_MAPS.get((self.mapname, team.tid), BOT_CARS[team.tid])


	def ArmourWatch(self, gametime) :
		# since when each armoured vehicle has had a player at the controls
		seen = {}
		for gmpid, gm in self.Humans(None, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if not vpid or DI.getFCC(vpid) != DI.T_VEHICLE or GameUnitVehicle.GetDriver(vpid) != gmpid or Util.IsTruck(vpid) or Util.Armour(vpid) < BOT_CAR_ARMOUR : continue
			seen[vpid] = self.armour.get(vpid)
			if not seen[vpid] or seen[vpid][1] != gm.team :
				seen[vpid] = (gametime, gm.team)
		self.armour = seen


	def CarAnswer(self, team, gametime) :
		# the car the team sends against an enemy player's armoured vehicle: one whose main gun hurts it; None if there is
		# no such vehicle, or no such car here
		for vpid, (since, tpid) in self.armour.items() :
			if tpid == team.pid or gametime - since < BOT_CAR_ANSWER : continue
			armour = Util.Armour(vpid)
			cars = [ c for c in self.CarChoice(team) if BOT_CAR_GUNS[c][3][1] - armour >= BOT_GUN_HURTS ]
			if not cars and not (self.mapname, team.tid) in BOT_CAR_NO_HEAVY :
				cars = [ BOT_CAR_HEAVY ]
			if cars :
				LOG("KingOfTheHill: %s answers an enemy player's %s" % (team.name, GameUnitVehicle.GetGameName(vpid)))
				return random.choice(cars)
		return None


	def CarGroup(self, team, points) :
		# the driver's AI group, or None
		if not self.cargroups.has_key(team.tid) :
			xs, zs = [ p[0] for p in points ], [ p[1] for p in points ]
			x, z = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0
			sx, sz = (max(xs) - min(xs)) / 2.0 + BOT_SHUTTLE_BOX_MARGIN, (max(zs) - min(zs)) / 2.0 + BOT_SHUTTLE_BOX_MARGIN
			reach = Util.MapReach(Vector3(x, 0.0, z))
			group = "KingOfTheHill %s Car" % team.name
			try :
				GameUnitBotAI.CreateGroup(group, GameUnitBotAI.CreateArea(group, sx + reach, sz + reach, sx, sz, x, sgp.HeightAt(x, z), z))
			except Exception, e :
				LOG("KingOfTheHill: car driver area for %s raised %s" % (team.name, e))
				group = None
			self.cargroups[team.tid] = group
		return self.cargroups[team.tid]


	def NewCar(self, team, car, gametime) :
		points = CAR_ROUTES[self.mapname][team.tid]
		self.carrest[team.tid] = gametime + BOT_CAR_REST
		old = self.cars.pop(team.tid, None)
		if old and MsgSys.PropertyExists(old["vehicle"]) and not GameUnitVehicle.GetDriver(old["vehicle"]) :		# the last one's wreck
			GameUnits.EjectUsers(old["vehicle"])
			Property.Delete(old["vehicle"])
		group = self.CarGroup(team, points)
		if not group :
			return
		x, z = points[0]
		heading = math.degrees(math.atan2(x - points[1][0], z - points[1][1])) % 360.0
		s = { "vehicle" : 0, "team" : team, "driver" : 0, "stage" : "drive", "since" : gametime, "points" : points, "next" : 1, "ordered" : 0, "moved" : (x, z, gametime), "jammed" : 0, "checked" : gametime, "gun" : 0, "looked" : 0, "enemy" : 0, "enemy since" : 0, "tried" : {}, "health" : 0, "blind" : {}, "main" : False, "hold" : BOT_GUNSHIP_TARGET_TIME, "aimed" : 0, "fired" : 0, "shots" : 0 }
		s["car"] = car
		seated = False
		try :
			qx, qy, qz, qw = default.Euler2Quaternion(heading, 0, 0)
			vpid = s["vehicle"] = Common.RespawnVehicle(DI.T_VEHICLE, car, Vector3(x, sgp.HeightAt(x, z), z), (qx, qy, qz, qw), "KingOfTheHill %s Car" % team.name)
			if not vpid :
				LOG("KingOfTheHill: %s's armoured car (%s) returned 0" % (team.name, car))
				return
			self.cars[team.tid] = s
			bx, bz = x - math.cos(math.radians(heading)) * 0.6, z + math.sin(math.radians(heading)) * 0.6
			gmpid = s["driver"] = Common.AddBot("Soldier", self.BotName(team, "car"), bx, sgp.HeightAt(bx, bz), bz, group, team.tid, 0.0, "", "bloss-nich-nackich", BOT_EQUIPMENT, BOT_PILOT_TYPE, [ BOT_PILOT_ARMOUR ])
			if gmpid :
				GameUnits.EnterUser(vpid, gmpid)
				seated = GameUnitSoldier.CurrentVehicle(Property.CAccess(gmpid).soldierunit) == vpid
				s["gun"] = Util.VehicleItem(vpid, "CANNON_0")
		except Exception, e :
			LOG("KingOfTheHill: %s's armoured car raised %s" % (team.name, e))
		if not seated :
			self.EndCar(s, gametime, "no driver")
			return
		LOG("KingOfTheHill: %s's armoured car %x (%s) sets off, driver %x, %d points" % (team.name, s["vehicle"], car, s["driver"], len(points)))
		self.CarOrder(s, gametime)


	def CarOrder(self, s, gametime) :
		x, z = s["points"][s["next"]]
		try :
			Util.MakeMoveOrder(s["driver"], x, z, s["driver"])
		except Exception, e :
			LOG("KingOfTheHill: armoured car %x order raised %s" % (s["vehicle"], e))
		s["ordered"] = gametime


	def CarStep(self, s, gametime) :
		vpid = s["vehicle"]
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
			self.EndCar(s, gametime, "destroyed", True)
			return
		r = Property.CAccess(vpid)
		x, z = r.Position.x, r.Position.z
		driver = Property.CAccess(s["driver"])
		sp = driver and driver.soldierunit
		if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
			self.EndCar(s, gametime, "destroyed", True)
			return
		if GameUnitSoldier.CurrentVehicle(sp) == vpid :
			Util.SetSoldierHealth(sp, BOT_CAR_DRIVER)
		if GameUnitSoldier.CurrentVehicle(sp) != vpid and s["stage"] != "stuck" :
			LOG("KingOfTheHill: armoured car %x's driver has got out at (%.1f, %.1f)" % (vpid, x, z))
			s["stage"] = "stuck"
		for gmpid, gm in self.Humans(None, True) :
			if GameUnitSoldier.CurrentVehicle(gm.soldierunit) == vpid :
				GameUnitSoldier.Eject(gm.soldierunit)
				LOG("KingOfTheHill: %s put out of armoured car %x" % (GamePlay.GetPlayerName(gmpid), vpid))
		if s["stage"] == "stuck" :
			if not self.HumansNear(None, r.Position, BOT_CAR_UNSEEN) :
				self.EndCar(s, gametime, "stuck")
			return
		if s["stage"] == "there" :
			px, pz = s["points"][s["next"]]
			if math.hypot(x - px, z - pz) > BOT_CAR_AWAY and gametime - s["ordered"] >= BOT_CAR_ORDER_AGAIN :
				self.CarOrder(s, gametime)
			return
		if not self.BotsAwake(gametime) or s["ordered"] <= self.lastasleep :
			s["moved"], s["jammed"], s["checked"] = (x, z, gametime), 0, gametime
			if self.BotsAwake(gametime) :
				self.CarOrder(s, gametime)		# the driver slept since his last order
			return
		points, i = s["points"], s["next"]
		px, pz = points[i]
		left = math.hypot(x - px, z - pz)
		if i == len(points) - 1 :
			if left <= BOT_CAR_THERE :
				s["stage"] = "there"
				LOG("KingOfTheHill: %s's armoured car %x is in the Zone after %d s" % (s["team"].name, vpid, (gametime - s["since"]) // 1000))
				return
		elif left <= BOT_CAR_NEXT or (left <= BOT_CAR_PAST and (x - px) * (px - points[i - 1][0]) + (z - pz) * (pz - points[i - 1][1]) > 0) :
			s["next"] = i + 1
			self.CarOrder(s, gametime)
		if math.hypot(x - s["moved"][0], z - s["moved"][1]) >= 1.0 :
			s["moved"], s["jammed"] = (x, z, gametime), 0
		elif r.Accelerate :
			s["jammed"] += gametime - s["checked"]
		s["checked"] = gametime
		if s["jammed"] >= BOT_CAR_STUCK or gametime - s["moved"][2] >= BOT_CAR_WAIT :
			s["stage"] = "stuck"
			LOG("KingOfTheHill: %s's armoured car %x is stuck at (%.1f, %.1f), %d of %d points on" % (s["team"].name, vpid, x, z, s["next"], len(points) - 1))
		elif s["jammed"] >= BOT_CAR_ORDER_AGAIN and gametime - s["ordered"] >= BOT_CAR_ORDER_AGAIN :
			LOG("KingOfTheHill: armoured car %x stands at (%.1f, %.1f): its order again" % (vpid, x, z))
			self.CarOrder(s, gametime)


	def CarAim(self, s, pos) :
		# (up, turn) in radians for its guns at a target at pos, as a compass bearing; None if out of reach or behind a hill
		r = Property.CAccess(s["vehicle"])
		x, y, z = r.Position.x, r.Position.y + BOT_CAR_GUNS[s["car"]][0], r.Position.z
		dx, dy, dz = pos.x - x, pos.y + 0.1 - y, pos.z - z
		d = math.hypot(dx, dz)
		if d > BOT_CAR_RANGE or Util.GroundBetween((x, y, z), (pos.x, pos.y + 0.15, pos.z)) :
			return None
		if math.atan2(dy, d) > math.radians(BOT_CAR_GUNS[s["car"]][1]) :
			return None
		return -math.atan2(dy, d), math.pi + math.atan2(dx, -dz)


	def CarFire(self, gametime) :
		# every step: the script aims and fires the driver's machine gun, or the main gun at a vehicle the machine gun
		# doesn't hurt
		for s in self.cars.values() :
			if s["stage"] != "gone" :
				self.CarShoot(s, gametime)


	def CarShoot(self, s, gametime) :
		vpid, gun = s["vehicle"], s["gun"]
		if not gun or not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) or not MsgSys.PropertyExists(gun) :
			return
		driver = Property.CAccess(s["driver"])
		user = driver and driver.soldierunit
		if not user or not MsgSys.PropertyExists(user) or GameUnitSoldier.IsDead(user) or GameUnitSoldier.CurrentVehicle(user) != vpid :
			return
		if gametime - s["looked"] >= BOT_GUNSHIP_LOOK_TIME :
			s["looked"] = gametime
			tp = s["enemy"]
			if tp and gametime - s["enemy since"] >= s["hold"] and MsgSys.PropertyExists(tp) and Util.Health(tp) >= s["health"] :
				s["blind"][tp] = gametime + BOT_CAR_BLIND
			enemy = self.GunTarget(s, gametime, self.CarAim, BOT_CAR_RANGE, BOT_CAR_GUNS[s["car"]][3][1], s["blind"])
			if enemy != s["enemy"] or gametime - s["enemy since"] >= s["hold"] :
				s["enemy"], s["enemy since"], s["health"] = enemy, gametime, enemy and Util.Health(enemy)
				s["main"] = enemy and DI.getFCC(enemy) != DI.T_SOLDIER and BOT_CAR_GUNS[s["car"]][2][1] - Util.Armour(enemy) < BOT_GUN_HURTS
				s["hold"] = max(BOT_GUNSHIP_TARGET_TIME, s["main"] and 3 * BOT_CAR_GUNS[s["car"]][3][0] or 0)		# three shells of a slow gun
		tp = s["enemy"]
		pos = self.GunTargetPosition(tp)
		if pos is None :
			return
		wait, power, speed = BOT_CAR_GUNS[s["car"]][s["main"] and 3 or 2]
		if DI.getFCC(tp) != DI.T_SOLDIER :
			r, v = Property.CAccess(vpid), Property.CAccess(tp).Velocity
			ahead = BOT_CAR_LEAD + (speed and math.hypot(pos.x - r.Position.x, pos.z - r.Position.z) / speed or 0.0)
			pos = Vector3(pos.x + v.x * ahead, pos.y + v.y * ahead, pos.z + v.z * ahead)
		aim = self.CarAim(s, pos)
		if not aim :
			s["aimed"] = 0
			return
		Util.TurnGun(gun, aim)
		if s["aimed"] != tp :
			s["aimed"] = tp		# it fires from the next step
			return
		if gametime - s["fired"] >= wait and Property.CAccess(gun).UserID :
			s["fired"] = gametime
			s["shots"] += 1
			Util.HeldGunEvent(gun, s["main"] and 7 or 8)
			Util.HeldGunEvent(gun, s["main"] and 9 or 10)


	def GunnerTick(self, gametime) :
		# finds the bots that sit at a gun the script knows, whoever drives
		for gmpid in self.botteam.keys() :
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			vpid = sp and MsgSys.PropertyExists(sp) and not GameUnitSoldier.IsDead(sp) and GameUnitSoldier.CurrentVehicle(sp)
			gun, spec = 0, None
			for name, place in vpid and BOT_GUNNER_GUNS.get(GameUnitVehicle.GetGameName(vpid), {}).items() or [] :
				it = Util.VehicleItem(vpid, name)
				if it and Property.CAccess(it).UserID == sp :
					gun, spec = it, place
			s = self.gunners.get(gmpid)
			if s and (s["gun"], s["soldier"]) != (gun, sp) :
				LOG("KingOfTheHill: bot '%s' %x leaves its gun after %d rounds" % (GamePlay.GetPlayerName(gmpid), gmpid, s["shots"]))
				del self.gunners[gmpid]
			if gun and not self.gunners.has_key(gmpid) :
				self.gunners[gmpid] = { "vehicle" : vpid, "gun" : gun, "spec" : spec, "soldier" : sp, "team" : self.TeamByID(self.botteam[gmpid]), "looked" : 0, "enemy" : 0, "enemy since" : 0, "tried" : {}, "blind" : {}, "health" : 0, "burst" : 0, "aimed" : 0, "was" : None, "off" : (0.0, 0.0), "fired" : 0, "shots" : 0 }
				LOG("KingOfTheHill: bot '%s' %x is at a gun of %s %x" % (GamePlay.GetPlayerName(gmpid), gmpid, GameUnitVehicle.GetGameName(vpid), vpid))


	def GunnerAim(self, s, pos) :
		# (up, turn) in radians for its gun at a target at pos, the turn as a compass bearing; None if it can't
		# point there or a hill is in the way
		weapon, place, middle, side, highest, lowest = s["spec"]
		r = Property.CAccess(s["vehicle"])
		o = Property.CAccess(r.SGPObjectPropertyID)
		p, q, v = o.Position, o.Rotation, r.Velocity
		gx, gy, gz = Util.Turned(q, place)
		x, y, z = p.x + gx + v.x * BOT_GUNNER_LEAD, p.y + gy + v.y * BOT_GUNNER_LEAD, p.z + gz + v.z * BOT_GUNNER_LEAD
		dx, dy, dz = pos.x - x, pos.y + 0.1 - y, pos.z - z
		if math.hypot(dx, dz) > BOT_GUNNER_RANGE :
			return None
		hx, hy, hz = Util.Turned(q, (dx, dy, dz), True)
		turn, up = math.atan2(hx, -hz), math.atan2(hy, math.hypot(hx, hz))
		if not -lowest < math.degrees(up) < highest or abs((math.degrees(turn) - middle + 180.0) % 360.0 - 180.0) > side :
			return None
		if Util.GroundBetween((x, y, z), (pos.x, pos.y + 0.15, pos.z)) :
			return None
		m = math.radians(middle)
		ex, ey, ez = Util.Turned(q, (math.sin(turn - m) * math.cos(up), math.sin(up), -math.cos(turn - m) * math.cos(up)))
		return -math.atan2(ey, math.hypot(ex, ez)), math.pi + math.atan2(ex, -ez) + m


	def GunnerFire(self, gametime) :
		for gmpid, s in self.gunners.items() :
			self.GunnerShoot(gmpid, s, gametime)


	def GunnerShoot(self, gmpid, s, gametime) :
		# every step: the script aims and fires the gun this bot sits at, in bursts
		vpid, gun, sp = s["vehicle"], s["gun"], s["soldier"]
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) or not MsgSys.PropertyExists(gun) or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) or Property.CAccess(gun).UserID != sp :
			return
		m = self.followers.get(gmpid)
		if m and self.fireteams[m["leader"]]["holdfire"] :
			s["enemy"] = s["aimed"] = 0
			return
		power, wait = BOT_GUNNER_WEAPONS[s["spec"][0]]
		if gametime - s["looked"] >= BOT_GUNSHIP_LOOK_TIME :
			s["looked"] = gametime
			tp = s["enemy"]
			if tp and gametime - s["enemy since"] >= BOT_GUNSHIP_TARGET_TIME and MsgSys.PropertyExists(tp) :
				health = Util.Health(tp)
				if health < s["health"] :
					s["enemy since"], s["health"] = gametime, health
				else :
					s["blind"][tp] = gametime + BOT_CAR_BLIND
			enemy = self.GunTarget(s, gametime, self.GunnerAim, BOT_GUNNER_RANGE, power, s["blind"])
			if enemy != tp :
				s["burst"] = gametime + BOT_GUNNER_FIRST
				s["enemy"], s["enemy since"], s["health"] = enemy, gametime, enemy and Util.Health(enemy)
		tp = s["enemy"]
		pos = self.GunTargetPosition(tp)
		if pos is None :
			return
		x, y, z = pos.x, pos.y, pos.z		# where it will be when the gun has turned
		if DI.getFCC(tp) != DI.T_SOLDIER :
			v = Property.CAccess(tp).Velocity
			x, y, z = x + v.x * BOT_CAR_LEAD, y + v.y * BOT_CAR_LEAD, z + v.z * BOT_CAR_LEAD
		elif s["was"] and s["aimed"] == tp :
			x, y, z = 2 * x - s["was"].x, 2 * y - s["was"].y, 2 * z - s["was"].z
		s["was"] = pos
		aim = self.GunnerAim(s, Vector3(x, y, z))
		if not aim :
			s["aimed"] = 0
			return
		if gametime - s["burst"] >= BOT_GUNNER_BURST :
			s["burst"] = gametime + BOT_GUNNER_PAUSE
		if s["aimed"] == tp and gametime >= s["burst"] and gametime - s["fired"] >= wait :
			s["fired"] = gametime
			s["shots"] += 1
			Util.HeldGunEvent(gun, 7)
			Util.HeldGunEvent(gun, 9)
			off = math.radians(BOT_GUNNER_SCATTER)
			s["off"] = (random.uniform(-off, off), random.uniform(-off, off))
		s["aimed"] = tp
		Util.TurnGun(gun, (aim[0] + s["off"][0], aim[1] + s["off"][1]))


	def EndCar(self, s, gametime, why, wreck = False) :
		# the car goes with its driver; a wreck stays until the next one comes
		vpid = s["vehicle"]
		if vpid and not wreck and MsgSys.PropertyExists(vpid) :
			GameUnits.EjectUsers(vpid)
			Property.Delete(vpid)
		gmpid = s["driver"]
		if gmpid and Property.CAccess(gmpid) and not self.leaving.has_key(gmpid) :
			self.BotLeaves(gmpid, gametime)
		s["stage"] = "gone"
		self.carrest[s["team"].tid] = gametime + BOT_CAR_REST
		self.nextcar = max(self.nextcar, gametime + random.randint(BOT_CAR_AGAIN[0], BOT_CAR_AGAIN[1]))
		LOG("KingOfTheHill: %s's armoured car %x has gone (%s) after %d s and %d rounds, %d of %d points on; the next in %d s at the earliest" % (s["team"].name, vpid, why, (gametime - s["since"]) // 1000, s["shots"], s["next"], len(s["points"]) - 1, (self.nextcar - gametime) // 1000))


	#
	# Riding and jumping: bots in a human's helicopter or a shuttle, and their parachute drop.
	#

	#
	# The bots' boats, on maps with "boats" in MAPS: the boat is made with its driver and the team's missing
	# bots in it. Stage "drive" (along its route), "out" (on its beach, its bots get out), then "gone".
	#

	def BoatTick(self, gametime) :
		if not self.botscreated :
			return
		for vpid, seen in self.oldboats.items() :
			if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
				del self.oldboats[vpid]
			elif self.HumansAboard(vpid) :
				self.oldboats[vpid] = gametime
			elif gametime - seen >= BOT_BOAT_AGAIN :
				self.DeleteBoat(vpid)
				del self.oldboats[vpid]
		for team in self.teams :
			route = KingOfTheHillZone.BoatRoute(self.mapname, team.tid)
			if not route :
				continue
			s = self.boats.get(team.tid)
			if s and s["stage"] != "gone" :
				self.BoatStep(s, gametime)
				continue
			missing = min(self.BotsWanted(team) - len(self.TeamBots(team)), BOT_BOAT_SEATS)
			if missing <= 0 or not self.BotsAwake(gametime) :
				self.boatshort.pop(team.tid, None)
				continue
			since = self.boatshort.setdefault(team.tid, gametime)
			if missing < BOT_BOAT_SEATS and gametime - since < BOT_BOAT_FILL_TIME or gametime < self.boatrest.get(team.tid, 0) :
				continue
			x, z = route[0]
			if not Item.GetItemsInSphere(x, 40.0, z, 1.5, "seat") :
				self.NewBoat(team, route, missing, gametime)


	def HumansAboard(self, vpid) :
		return [ gmpid for gmpid, gm in self.Humans(None, True) if GameUnitSoldier.CurrentVehicle(gm.soldierunit) == vpid ]


	def DeleteBoat(self, vpid) :
		if vpid and MsgSys.PropertyExists(vpid) :
			GameUnits.EjectUsers(vpid)
			Property.Delete(vpid)


	def BoatGroup(self, team, route) :
		# the driver's AI group: its order box covers the route
		if not self.boatgroups.has_key(team.tid) :
			xs, zs = [ p[0] for p in route ], [ p[1] for p in route ]
			x, z = (min(xs) + max(xs)) / 2.0, (min(zs) + max(zs)) / 2.0
			size = max(max(xs) - min(xs), max(zs) - min(zs)) / 2.0 + BOT_SHUTTLE_BOX_MARGIN
			reach = Util.MapReach(Vector3(x, 0.0, z))
			group = "KingOfTheHill %s Boat" % team.name
			try :
				GameUnitBotAI.CreateGroup(group, GameUnitBotAI.CreateArea(group, size + reach, size + reach, size, size, x, sgp.HeightAt(x, z), z))
			except Exception, e :
				LOG("KingOfTheHill: boat driver area for %s raised %s" % (team.name, e))
				group = None
			self.boatgroups[team.tid] = group
		return self.boatgroups[team.tid]


	def NewBoat(self, team, route, count, gametime) :
		self.boatrest[team.tid] = gametime + BOT_BOAT_AGAIN		# in case it isn't made
		old = self.boats.pop(team.tid, None)
		if old and MsgSys.PropertyExists(old["vehicle"]) and not self.oldboats.has_key(old["vehicle"]) :		# the last one's wreck
			if self.HumansAboard(old["vehicle"]) :
				self.oldboats[old["vehicle"]] = gametime
			else :
				self.DeleteBoat(old["vehicle"])
		group = self.BoatGroup(team, route)
		if not group :
			return
		x, z = route[0]
		heading = math.degrees(math.atan2(x - route[1][0], z - route[1][1])) % 360.0
		s = { "vehicle" : 0, "team" : team, "driver" : 0, "stage" : "drive", "since" : gametime, "route" : route, "next" : 1, "ordered" : 0, "moved" : (x, z, gametime), "count" : 0 }
		seated = False
		try :
			vpid = s["vehicle"] = Common.RespawnVehicle(DI.T_VEHICLE, BOT_BOAT, Vector3(x, sgp.HeightAt(x, z), z), default.Euler2Quaternion(heading, 0, 0), "KingOfTheHill %s Boat" % team.name)
			if not vpid :
				LOG("KingOfTheHill: %s's boat returned 0" % team.name)
				return
			self.boats[team.tid] = s
			# the driver and the bots are seated in the same step they're made
			gmpid = s["driver"] = Common.AddBot("Soldier", self.BotName(team, "boat"), x, sgp.HeightAt(x, z), z, group, team.tid, 0.0, "", "bloss-nich-nackich", BOT_EQUIPMENT, BOT_PILOT_TYPE, [ BOT_PILOT_ARMOUR ])
			if gmpid :
				seated = self.SeatInBoat(vpid, gmpid)
		except Exception, e :
			LOG("KingOfTheHill: %s's boat raised %s" % (team.name, e))
		if not seated :
			self.EndBoat(s, gametime, "no driver")
			return
		for i in self.FreeSlots(team)[:count] :
			gmpid = self.AddTeamBot(team, i, (x, sgp.HeightAt(x, z), z, 0.0, False))
			if not gmpid :
				break
			if not self.SeatInBoat(vpid, gmpid) :
				LOG("KingOfTheHill: no seat for bot %x in %s's boat %x" % (gmpid, team.name, vpid))
				self.BotLeaves(gmpid, gametime)
				break
			self.riders[gmpid] = { "vehicle" : vpid, "pilot" : s["driver"], "since" : gametime, "seated" : True }
			s["count"] += 1
		self.boatshort.pop(team.tid, None)
		LOG("KingOfTheHill: %s's boat %x is made with %d bots, driver %x" % (team.name, vpid, s["count"], s["driver"]))


	def SeatInBoat(self, vpid, gmpid) :
		GameUnits.EnterUser(vpid, gmpid)
		sp = Property.CAccess(gmpid).soldierunit
		return bool(sp) and GameUnitSoldier.CurrentVehicle(sp) == vpid


	def BoatOrder(self, s, gametime) :
		x, z = s["route"][s["next"]]
		try :
			Util.MakeMoveOrder(s["driver"], x, z, s["driver"])
		except Exception, e :
			LOG("KingOfTheHill: boat %x order raised %s" % (s["vehicle"], e))
		s["ordered"] = gametime


	def BoatBots(self, s) :
		return [ g for d in (self.riders, self.dropping) for g, r in d.items() if r["vehicle"] == s["vehicle"] ]


	def BoatStep(self, s, gametime) :
		vpid, team = s["vehicle"], s["team"]
		if not MsgSys.PropertyExists(vpid) or GameUnitVehicle.IsDestroyed(vpid) :
			self.EndBoat(s, gametime, "destroyed", True)
			return
		r = Property.CAccess(vpid)
		x, z = r.Position.x, r.Position.z
		if s["stage"] == "out" :
			if self.BoatBots(s) :
				s["since out"] = gametime
			elif gametime - s["since out"] >= BOT_BOAT_EMPTY :
				self.EndBoat(s, gametime, "its bots are ashore")
			return
		driver = Property.CAccess(s["driver"])
		sp = driver and driver.soldierunit
		if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
			self.EndBoat(s, gametime, "destroyed", True)
			return
		if GameUnitSoldier.CurrentVehicle(sp) != vpid :
			self.EndBoat(s, gametime, "no driver")
			return
		route, i = s["route"], s["next"]
		if i == 1 and math.hypot(x - route[0][0], z - route[0][1]) < BOT_BOAT_NEXT :
			self.ShuttleHumanSeats(team, s)
		if not self.BotsAwake(gametime) or s["ordered"] and s["ordered"] <= self.lastasleep :
			s["since"], s["moved"] = gametime, (x, z, gametime)
			if self.BotsAwake(gametime) :
				self.BoatOrder(s, gametime)		# the driver slept since his last order
			return
		if not s["ordered"] :
			if gametime - s["since"] >= BOT_BOAT_FIRST_ORDER :
				self.BoatOrder(s, gametime)
			return
		left = math.hypot(x - route[i][0], z - route[i][1])
		if math.hypot(x - s["moved"][0], z - s["moved"][1]) >= BOT_BOAT_MOVED :
			s["moved"] = (x, z, gametime)
		if i < len(route) - 1 :
			if left <= BOT_BOAT_NEXT :
				s["next"] = i + 1
				self.BoatOrder(s, gametime)
		elif left <= BOT_BOAT_THERE and gametime - s["moved"][2] >= BOT_BOAT_STOPPED :
			bots = self.BoatBots(s)
			LOG("KingOfTheHill: %s's boat %x has landed at (%.1f, %.1f) after %d s with %d bots" % (team.name, vpid, x, z, (gametime - s["since"]) // 1000, len(bots)))
			s["stage"], s["since out"] = "out", gametime
			self.DropBots(bots, gametime)
			return
		if gametime - s["since"] >= BOT_BOAT_LATE :
			self.EndBoat(s, gametime, "stuck at (%.1f, %.1f), %d of %d points on" % (x, z, i, len(route) - 1))


	def EndBoat(self, s, gametime, why, wreck = False) :
		# the boat goes with its driver, and with the bots still in it; one with a player in it stays until it is
		# empty, a wreck until the next boat
		vpid, team = s["vehicle"], s["team"]
		bots = self.BoatBots(s)
		if not wreck :
			if self.HumansAboard(vpid) :
				self.oldboats[vpid] = gametime
			else :
				self.DeleteBoat(vpid)
		for gmpid in bots :
			self.BotLeaves(gmpid, gametime)
		if s["driver"] and Property.CAccess(s["driver"]) and not self.leaving.has_key(s["driver"]) :
			self.BotLeaves(s["driver"], gametime)
		if s["stage"] != "out" :
			self.boatrest[team.tid] = gametime + BOT_BOAT_AGAIN
		else :
			self.boatrest[team.tid] = gametime
		s["stage"] = "gone"
		LOG("KingOfTheHill: %s's boat %x has gone (%s) after %d s" % (team.name, vpid, why, (gametime - s["since"]) // 1000))


	def RiderTick(self, gametime) :
		# out of the helicopter -> no longer riding; pilot bailed out -> bail out too
		for gmpid, r in list(self.riders.items()) :
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			vpid = r["vehicle"]
			if not sp or GameUnitSoldier.IsDead(sp) :
				del self.riders[gmpid]
				continue
			if not MsgSys.PropertyExists(vpid) or GameUnitSoldier.CurrentVehicle(sp) != vpid :
				del self.riders[gmpid]
				self.WaitAgain(gmpid, sp, gametime)
				continue
			if GameUnitVehicle.GetDriver(vpid) != r["pilot"] :
				LOG("KingOfTheHill: the pilot left helicopter %x: its bots bail out" % vpid)
				self.DropBots([ g for g, rr in self.riders.items() if rr["vehicle"] == vpid and rr.get("seated") ], gametime)


	def UnlockTick(self) :
		# unlocks a helicopter once the bots let out of it have left it empty
		for vpid in self.unlocking.keys() :
			if MsgSys.PropertyExists(vpid) :
				if Util.Aboard(vpid) and GameUnitVehicle.GetDriver(vpid) not in self.cid2gm.values() :
					continue		# not all out yet
				seat = self.ShuttleDriverSeat(vpid)
				if seat and not Util.Aboard(vpid) and Item.GetUserValue(seat, 1) & 31 == 1 :
					Item.SetUserValue(seat, 1, 0)
					LOG("KingOfTheHill: helicopter %x was left locked by a bot; unlocked" % vpid)
			del self.unlocking[vpid]


	def SeatTick(self) :
		# a player who asks for a seat a bot has: their use of it is ended, and in their own team's vehicle they get a free seat
		asked = {}
		for gmpid, gm in self.Humans() :
			pl = gm.player and Property.CAccess(gm.player)
			ia = pl and pl.iteminteract and MsgSys.PropertyExists(pl.iteminteract) and Property.CAccess(pl.iteminteract)
			if not ia :
				continue
			asked[gmpid] = ia.event_trigger
			sp = gm.soldierunit
			if self.seatasked.get(gmpid, ia.event_trigger) == ia.event_trigger or ia.event != 4 or not sp or ia.UserID != sp :
				continue
			if not MsgSys.PropertyExists(ia.item) or DI.getFCC(ia.item) != DI.T_ITEM or GameUnitSoldier.IsDead(sp) or GameUnitSoldier.CurrentVehicle(sp) :
				continue
			user, vpid = Property.CAccess(ia.item).UserID, Item.GetOwner(ia.item)
			if not user or not vpid or GameUnitSoldier.CurrentVehicle(user) != vpid :
				continue
			for g in MsgSys.GetPropertyList(Common.folders.GameTickers) :
				if DI.getFCC(g) == DI.T_GAMEMAIN and g not in self.cid2gm.values() and Property.CAccess(g).soldierunit == user :
					Util.EndSeatUse(ia.item, sp)
					if Property.CAccess(g).team == gm.team :
						GameUnits.EnterUser(vpid, gmpid)
					LOG("KingOfTheHill: %s asked for a seat of %x a bot has; seated: %s" % (GamePlay.GetPlayerName(gmpid), vpid, GameUnitSoldier.CurrentVehicle(sp) == vpid))
					break
		self.seatasked = asked


	def FlareTick(self, gametime) :
		# a flare just let go by an aircraft breaks the locks on it
		for vpid in dict([ (s[1], 1) for s in self.stingerbots.values() if s[1] ]).keys() :
			if not MsgSys.PropertyExists(vpid) :
				continue
			new = [ it for it in Util.Flares(Util.VehiclePosition(vpid), BOT_STINGER_FLARE) if not self.flares.has_key(it) ]
			if not new :
				continue
			for it in new :
				self.flares[it] = gametime
			for gmpid, s in self.stingerbots.items() :
				if s[1] == vpid :
					if s[0] and MsgSys.PropertyExists(s[0]) :
						Util.LockStinger(s[0], 0)
					s[1] = 0
					LOG("KingOfTheHill: bot '%s' %x loses its Stinger's lock on aircraft %x (flare)" % (GamePlay.GetPlayerName(gmpid), gmpid, vpid))


	def StingerTick(self, gametime) :
		# locks each bot holding its Stinger on to the nearest aircraft an enemy player flies within BOT_STINGER_LOCK, once in
		# view for BOT_STINGER_LOCK_TIME; a flare breaks the lock
		aircraft = []
		flares = {}
		for gmpid, gm in self.Humans(None, True) :
			vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if vpid and DI.getFCC(vpid) == DI.T_FLYER and GameUnitVehicle.GetDriver(vpid) == gmpid :
				pos = Util.UnitPosition(gm.soldierunit)
				if pos is not None :
					flared = False
					for it in self.stingerbots and Util.Flares(pos, BOT_STINGER_FLARE) or [] :
						flares[it] = self.flares.get(it, gametime)
						flared = flared or gametime - flares[it] < BOT_STINGER_FLARE_TIME
					aircraft.append((vpid, gm.team, pos, flared))
		self.flares = flares
		fired = self.stingerbots and Util.GuidedMissiles() or {}
		for gmpid, s in self.stingerbots.items() :
			if s[0] and MsgSys.PropertyExists(s[0]) :
				# one missile at a time
				if fired.get(gmpid, s[4]) != s[4] :
					s[3], s[4] = gametime + BOT_STINGER_AGAIN, fired[gmpid]
				elif not s[3] :
					s[2] += Util.TakeSpares(s[0])
				elif gametime >= s[3] :
					s[3] = 0
					if s[2] :
						Util.GiveSpare(s[0])
						s[2] -= 1
			if not aircraft and not s[1] :
				s[5] = 0
				continue
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
				continue
			pos = Util.SoldierPosition(sp)
			near = pos is not None and [ (math.hypot(h[2].x - pos.x, h[2].z - pos.z), h[0], h[2]) for h in aircraft if h[1] != gm.team and not h[3] ] or []
			near = [ n[:2] for n in near if n[0] <= BOT_STINGER_LOCK and not Util.GroundBetween((pos.x, pos.y + 0.15, pos.z), (n[2].x, n[2].y, n[2].z)) ]
			seen = near and min(near)[1] or 0
			if seen != s[5] :
				s[5], s[6] = seen, gametime
			if not near and not s[1] :
				continue
			if not s[0] :
				s[0] = Util.StingerOf(sp)
			if not s[0] or not MsgSys.PropertyExists(s[0]) :
				s[:5] = [0, 0, 0, 0, 0]
				continue
			target = 0
			if seen and gametime - s[6] >= BOT_STINGER_LOCK_TIME and Property.CAccess(s[0]).UserID == sp :
				target = seen
			if target or s[1] :
				Util.LockStinger(s[0], target)
			if target and target != s[1] :
				LOG("KingOfTheHill: bot '%s' %x locks its Stinger on aircraft %x, %d m away" % (GamePlay.GetPlayerName(gmpid), gmpid, target, min(near)[0] * 10))
			elif s[1] and not target :
				LOG("KingOfTheHill: bot '%s' %x loses its Stinger's lock on aircraft %x" % (GamePlay.GetPlayerName(gmpid), gmpid, s[1]))
			s[1] = target


	def PilotPayTick(self, gametime) :
		# pays human transport pilots for the players and bots they drop in the Zone (DROP_CASH), and for those
		# still alive DROP_SURVIVE_TIME later (DROP_SURVIVE_CASH), DROP_HOT_TIMES as much in the Hot Zone
		flights = {}
		for team in self.teams :
			for gmpid, gm in self.Humans(team, True) :
				vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
				if vpid and GameUnitVehicle.GetDriver(vpid) == gmpid and (Util.IsTransport(vpid) or self.trucks.has_key(vpid)) :
					flights[vpid] = (gmpid, gm.team)
					self.passengers.pop(gmpid, None)
		if flights :
			for gmpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
				if DI.getFCC(gmpid) != DI.T_GAMEMAIN : continue
				gm = Property.CAccess(gmpid)
				pos = KingOfTheHillZone.LivingSoldierPosition(gm)
				if pos is None : continue
				vpid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
				if not flights.has_key(vpid) or flights[vpid][0] == gmpid or flights[vpid][1] != gm.team : continue
				p = self.passengers.get(gmpid)
				if p and p["vehicle"] == vpid and p["soldier"] == gm.soldierunit :
					p["pilot"] = flights[vpid][0]
				else :
					outside = not KingOfTheHillZone.InZone(pos, self.zonecentre, self.zoneradius)
					self.passengers[gmpid] = { "vehicle" : vpid, "soldier" : gm.soldierunit, "pilot" : flights[vpid][0], "outside" : outside }

		for gmpid, p in list(self.passengers.items()) :
			pos = self.SoldierAlive(gmpid, p["soldier"])
			if pos is not None and GameUnitSoldier.CurrentVehicle(p["soldier"]) == p["vehicle"] :
				continue
			del self.passengers[gmpid]
			if pos is None or not p["outside"] or not KingOfTheHillZone.InZone(pos, self.zonecentre, self.zoneradius) :
				continue
			loads = [ load for load in self.drops if load["pilot"] == p["pilot"] and not load["paid"] ]
			if not loads :
				loads = [ { "pilot" : p["pilot"], "paid" : False, "dropped" : 0, "hot" : 0, "cash" : 0, "alive" : 0, "bonus" : 0, "waiting" : [] } ]
				self.drops.extend(loads)
			loads[0]["last"] = gametime
			hot = KingOfTheHillZone.InZone(pos, self.hotzonecentre, HOT_ZONE_RADIUS)
			times = hot and DROP_HOT_TIMES or 1
			loads[0]["dropped"] += 1
			loads[0]["hot"] += hot and 1 or 0
			loads[0]["cash"] += DROP_CASH * times
			loads[0]["waiting"].append((gmpid, p["soldier"], gametime, DROP_SURVIVE_CASH * times))

		for load in list(self.drops) :
			if not load["paid"] and gametime - load["last"] >= DROP_LOAD_TIME :
				load["paid"] = True
				where = load["hot"] == load["dropped"] and "Hot Zone" or load["hot"] and "Zone (%d in the Hot Zone)" % load["hot"] or "Zone"
				self.PayPilot(load["pilot"], load["cash"], "for dropping %d in the %s" % (load["dropped"], where))
			for w in list(load["waiting"]) :
				if gametime - w[2] >= DROP_SURVIVE_TIME :
					load["waiting"].remove(w)
					if self.SoldierAlive(w[0], w[1]) is not None :
						load["alive"] += 1
						load["bonus"] += w[3]
			if load["paid"] and not load["waiting"] :
				self.drops.remove(load)
				self.PayPilot(load["pilot"], load["bonus"], "as %d of %d you dropped survived" % (load["alive"], load["dropped"]))


	def SoldierAlive(self, gmpid, soldierpid) :
		# the position of a game main's soldier if it is still that one and alive, else None
		gm = MsgSys.PropertyExists(gmpid) and Property.CAccess(gmpid)
		if not gm or gm.soldierunit != soldierpid or not MsgSys.PropertyExists(soldierpid) :
			return None
		return KingOfTheHillZone.LivingSoldierPosition(gm)


	def PayPilot(self, gmpid, amount, why) :
		# the pilot only, not the team account
		if amount > 0 and gmpid in self.cid2gm.values() :
			Util.ChangeCash(gmpid, amount)
			self.MoneyNotice(gmpid, amount, why)
			LOG("KingOfTheHill: pilot '%s' gets $%d %s" % (GamePlay.GetPlayerName(gmpid), amount, why))


	def PilotDrop(self, gmpid) :
		# "!rcon drop" ("]" in a vehicle): drop this pilot's bots
		gm = Property.CAccess(gmpid)
		vpid = gm and gm.soldierunit and GameUnitSoldier.CurrentVehicle(gm.soldierunit)
		bots = [ g for g, r in self.riders.items() if vpid and r["vehicle"] == vpid and r["pilot"] == gmpid and r.get("seated") ]
		if not bots :
			Common.SendMessage(gmpid, "No bots aboard to drop")
			return
		now = default.CurrentTime()
		self.DropBots(bots, now)
		moving = self.trucks.has_key(vpid) and now - self.trucks[vpid][1] < BOT_TRUCK_STOPPED
		Common.SendMessage(gmpid, (moving and "%d bots get out once you stop" or "Dropping %d bots") % len(bots))


	def DropBots(self, gmpids, gametime, halt = False) :
		# one a second; from high enough, they open their chutes after a short fall
		for i, gmpid in enumerate(gmpids) :
			self.riders.pop(gmpid, None)
			gm = Property.CAccess(gmpid)
			vpid = gm and gm.soldierunit and GameUnitSoldier.CurrentVehicle(gm.soldierunit)
			if vpid :
				start = gametime
				if self.trucks.has_key(vpid) :
					start = max(gametime, self.trucks[vpid][1] + BOT_TRUCK_STOPPED)
				self.dropping[gmpid] = { "vehicle" : vpid, "at" : start + i * 1000, "stage" : "due" }
				if halt and DI.getFCC(vpid) != DI.T_FLYER :
					self.dropping[gmpid]["halt"] = None


	def DropTick(self, gametime) :
		for gmpid, d in list(self.dropping.items()) :
			gm = Property.CAccess(gmpid)
			sp = gm and gm.soldierunit
			if not sp or GameUnitSoldier.IsDead(sp) :
				del self.dropping[gmpid]
				continue
			if d["stage"] == "due" :
				if gametime < d["at"] or d.has_key("halt") and self.Rolling(d, gametime) :
					continue
				try :
					hx, hy, hz = GameUnits.GetExitPosition(d["vehicle"])
				except Exception :
					hx, hy, hz = 0.0, 0.0, 0.0
				if hy - sgp.HeightAt(hx, hz) > BOT_CHUTE_FALL and not self.trucks.has_key(d["vehicle"]) :
					d["stage"], d["y"], d["at"] = "falling", hy, gametime
				else :
					del self.dropping[gmpid]
					self.WaitAgain(gmpid, sp, gametime)
				GameUnitSoldier.Eject(sp)
				self.unlocking[d["vehicle"]] = True
			elif d["stage"] == "falling" :
				pos = Util.SoldierPosition(sp)
				if pos and d["y"] - pos.y >= BOT_CHUTE_FALL :
					del self.dropping[gmpid]
					Util.RequestParachute(gmpid, sp)
					self.WaitAgain(gmpid, sp, gametime)
				elif gametime - d["at"] > BOT_CHUTE_TIMEOUT :
					del self.dropping[gmpid]
					self.WaitAgain(gmpid, sp, gametime)


	def Rolling(self, d, gametime) :
		# whether the car a bot is to get out of has covered FIRETEAM_HALT in the last second
		if not MsgSys.PropertyExists(d["vehicle"]) :
			return False
		pos, h = Property.CAccess(d["vehicle"]).Position, d["halt"]
		if h and math.hypot(pos.x - h[0], pos.z - h[1]) < FIRETEAM_HALT :
			return gametime - h[2] < 1000
		d["halt"] = (pos.x, pos.z, gametime)
		return True


	def WaitAgain(self, gmpid, sp, gametime) :
		# a bot out of its helicopter at its own base waits for the next one; anywhere else it is a Zone bot
		if self.followers.has_key(gmpid) :
			return
		team = self.TeamByID(self.botteam.get(gmpid))
		base = team and self.ShuttlePad(team) and self.BaseCentre(team)
		pos = Util.UnitPosition(sp)
		if base and pos and math.hypot(pos.x - base.x, pos.z - base.z) <= BOT_BASE_RADIUS :
			self.basewait[gmpid] = gametime
			LOG("KingOfTheHill: bot '%s' %x got out at its base; it waits for a helicopter again" % (GamePlay.GetPlayerName(gmpid), gmpid))


	#
	# Player squads ("fireteam" in the code): bots that follow a player
	#

	def FireteamTick(self, gametime) :
		players = dict(self.Humans(None, True))
		for gmpid, f in list(self.fireteams.items()) :
			gm = players.get(gmpid)
			if not gm or gm.soldierunit != f["soldier"] or gm.team != f["team"] :
				self.EndFireteam(gmpid, gametime, "its player died or left")
		for gmpid in self.gestures.keys() :
			if not players.has_key(gmpid) :
				del self.gestures[gmpid]
		for gmpid, gm in players.items() :
			so = Property.CAccess(gm.soldierunit)
			seen = (gm.soldierunit, so.GestureTrigger)
			last = self.gestures.get(gmpid)
			self.gestures[gmpid] = seen
			if last and last != seen and last[0] == seen[0] :
				self.Gesture(gmpid, gm, so.Gesture, gametime)
		soldiers = (self.followers or self.waking) and self.SoldiersByTeam() or {}
		self.WakeStep(soldiers, gametime)
		for gmpid in list(self.followers.keys()) :
			self.FollowerStep(gmpid, soldiers, gametime)
		self.SendSquads()


	def SendSquads(self) :
		# tells the HUD who is in which squad (KingOfTheHillZone.PackSquadState); only sent on a change
		now = {}
		for leader, f in self.fireteams.items() :
			for i, g in enumerate(f["bots"]) :
				sp = self.followers[g]["soldier"]
				if MsgSys.PropertyExists(sp) and not GameUnitSoldier.IsDead(sp) :
					now[g] = (leader, KingOfTheHillZone.PackSquadState(i + 1, f["holdfire"], f["hold"], GameUnitSoldier.GetHealth(sp)))
		for g in dict(self.sentsquads.items() + now.items()).keys() :
			state = now.get(g, (0, 0))
			if state != self.sentsquads.get(g, (0, 0)) and MsgSys.PropertyExists(g) and DI.getFCC(g) == DI.T_GAMEMAIN :
				gm = Property.CAccess(g)
				gm.Lock()
				gm.teamchange_time, gm.respawntimer_seconds = state
				gm.Unlock()
		self.sentsquads = now


	def SquadFire(self, gmpid, sp, fire, gametime) :
		# a squad's bot may shoot or not
		Util.TellFire(sp, fire)
		if fire :
			self.Wake(gmpid, sp, gametime)
		elif self.waking.has_key(gmpid) :
			del self.waking[gmpid]


	def Wake(self, gmpid, sp, gametime) :
		# "shot": its last shot, "fired": when that was seen, "told": since when it is told that it sees its target, "off": it was
		# just told to cease fire, to start over, "wait": not told before then
		if self.waking.has_key(gmpid) and self.waking[gmpid]["soldier"] == sp :
			self.waking[gmpid]["since"] = gametime
			return
		self.waking[gmpid] = { "soldier" : sp, "since" : gametime, "shot" : Util.LastShot(gmpid), "fired" : 0, "told" : 0, "off" : False, "wait" : 0 }


	def WakeNear(self, victim, gametime) :
		# wakes the squads' bots near someone killed
		gm = DI.getFCC(victim) == DI.T_GAMEMAIN and Property.CAccess(victim)
		sp = gm and gm.soldierunit
		pos = sp and MsgSys.PropertyExists(sp) and Util.UnitPosition(sp)
		for gmpid, m in pos and self.followers.items() or [] :
			if m["fire"] and MsgSys.PropertyExists(gmpid) and MsgSys.PropertyExists(m["soldier"]) and Property.CAccess(gmpid).team != gm.team :
				at = Util.UnitPosition(m["soldier"])
				if at and math.hypot(at.x - pos.x, at.z - pos.z) <= FIRETEAM_WAKE_RANGE :
					self.Wake(gmpid, m["soldier"], gametime)


	def WakeStep(self, soldiers, gametime) :
		# tells the bots in self.waking that don't shoot with an enemy in front of them that they see it
		for gmpid, w in self.waking.items() :
			sp = w["soldier"]
			if not MsgSys.PropertyExists(gmpid) or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
				del self.waking[gmpid]
				continue
			shot = Util.LastShot(gmpid)
			if shot != w["shot"] :
				w["shot"], w["fired"], w["told"] = shot, gametime, 0
			if w["off"] :
				Util.TellFire(sp, True)
				w["off"], w["wait"] = False, gametime + FIRETEAM_WAKE_AGAIN
			elif w["told"] and gametime - w["told"] >= FIRETEAM_WAKE_SHOT :
				Util.TellFire(sp, False)
				w["off"], w["told"] = True, 0
			elif not w["told"] and gametime - w["since"] > FIRETEAM_WAKE_TIME[1] :
				del self.waking[gmpid]
			elif w["told"] or gametime >= max(w["wait"], w["since"] + FIRETEAM_WAKE_TIME[0], w["fired"] + FIRETEAM_WAKE_SHOT) and self.EnemyAhead(sp, Property.CAccess(gmpid).team, soldiers) :
				Util.TellSeen(sp)
				w["told"] = w["told"] or gametime


	def EnemyAhead(self, sp, team, soldiers) :
		# whether an enemy on foot is near and within 45 degrees of where the soldier looks
		pos, look = Util.SoldierPosition(sp), Util.LookDirection(sp)
		for t, spots in pos is not None and look and soldiers.items() or [] :
			for x, z in t != team and spots or [] :
				d = math.hypot(x - pos.x, z - pos.z)
				if d <= FIRETEAM_WAKE_RANGE and (x - pos.x) * look[0] + (z - pos.z) * look[1] > 0.7 * d :
					return True
		return False


	def SoldiersByTeam(self) :
		# team pid -> where its living soldiers are, players and bots, also those in vehicles
		found = {}
		for gmpid in MsgSys.GetPropertyList(Common.folders.GameTickers) :
			gm = DI.getFCC(gmpid) == DI.T_GAMEMAIN and Property.CAccess(gmpid)
			pos = gm and KingOfTheHillZone.LivingSoldierPosition(gm)
			if gm and pos is not None :
				pos = Util.UnitPosition(gm.soldierunit)
			if gm and pos is not None :
				found.setdefault(gm.team, []).append((pos.x, pos.z))
		return found


	def Gesture(self, gmpid, gm, gesture, gametime) :
		f = self.fireteams.get(gmpid)
		if gesture in FIRETEAM_FOLLOW and f and f["hold"] and f["bots"] :
			self.HoldFireteam(gmpid, False, gametime)
		elif gesture in FIRETEAM_FOLLOW :
			self.JoinFireteam(gmpid, gm, gametime)
		elif f and f["bots"] and gesture in FIRETEAM_HOLD :
			self.HoldFireteam(gmpid, True, gametime)
		elif f and gesture == FIRETEAM_LET_GO :
			self.EndFireteam(gmpid, gametime, "its player let it go")
		elif f and gesture in FIRETEAM_CEASE_FIRE + FIRETEAM_OPEN_FIRE :
			f["holdfire"] = gesture in FIRETEAM_CEASE_FIRE
			LOG("KingOfTheHill: %s's squad %s" % (GamePlay.GetPlayerName(gmpid), f["holdfire"] and "ceases fire" or "opens fire"))


	def HoldFireteam(self, gmpid, hold, gametime) :
		# the squad stays where it is, or follows again
		f = self.fireteams[gmpid]
		f["hold"] = hold
		f["look"] = hold and Util.LookDirection(f["soldier"]) or None
		for g in f["bots"] :
			m = self.followers[g]
			m["spot"], m["sent"], m["back"], m["far"] = None, 0, False, 0
			m["told"], m["since"] = hold, gametime		# to follow, it is told a check later (FollowerStep)
			if hold and MsgSys.PropertyExists(m["soldier"]) and not GameUnitSoldier.IsDead(m["soldier"]) :
				Util.TellFollow(m["soldier"], 0)
		Common.SendMessage(gmpid, hold and "Your squad holds its position" or "Your squad follows you again")
		LOG("KingOfTheHill: %s's squad of %d %s" % (GamePlay.GetPlayerName(gmpid), len(f["bots"]), hold and "holds its position" or "follows again"))


	def HoldStep(self, gmpid, m, pos, gametime) :
		# a bot holding its position ignores noises and goes back if it strayed in a fight, without shooting. To face the way
		# its player looked, it steps back and comes forward again.
		if m["vehicle"] or pos is None or self.dropping.has_key(gmpid) :
			m["spot"], m["sent"], m["back"] = None, 0, False
			return
		if not m["spot"] :
			m["spot"], m["turn"] = (pos.x, pos.z), True
		Util.TellNoNoise(m["soldier"])
		look, (sx, sz) = self.fireteams[m["leader"]]["look"], m["spot"]
		at = look and Util.LookDirection(m["soldier"])
		ahead = at and at[0] * look[0] + at[1] * look[1] or 0		# 1: it faces that way, -1: the other way
		to, near = look and (sx - look[0] * FIRETEAM_LOOK_STEP, sz - look[1] * FIRETEAM_LOOK_STEP) or (sx, sz), look and FIRETEAM_LOOK_NEAR or FIRETEAM_HOLD_BACK
		off = math.hypot(pos.x - sx, pos.z - sz)
		strayed = off > FIRETEAM_HOLD_RANGE
		if m["sent"] :
			there = math.hypot(pos.x - to[0], pos.z - to[1]) <= near
			if there or gametime - m["sent"] >= FIRETEAM_LOOK_TIME and off <= (m["back"] and FIRETEAM_HOLD_BACK or FIRETEAM_HOLD_RANGE) :
				m["sent"], m["back"] = 0, False
				if look and (there or ahead < -0.5) :
					self.HoldOrder(gmpid, pos.x + look[0] * FIRETEAM_LOOK_STEP, pos.z + look[1] * FIRETEAM_LOOK_STEP)
			elif gametime - m["sent"] >= FIRETEAM_HOLD_TIME :
				m["sent"] = gametime
				self.HoldOrder(gmpid, to[0], to[1])
		elif strayed or m["turn"] and gametime > m["since"] :
			m["turn"], m["back"] = False, strayed
			if strayed or look and ahead < 0.7 :
				m["sent"] = gametime
				self.HoldOrder(gmpid, to[0], to[1])


	def HoldOrder(self, gmpid, x, z) :
		try :
			Util.MakeMoveOrder(gmpid, x, z, gmpid)
		except Exception, e :
			LOG("KingOfTheHill: bot %x hold order raised %s" % (gmpid, e))


	def JoinFireteam(self, gmpid, gm, gametime) :
		# the nearest free bot of the team: alive, on foot, not boarding, riding or dropping, in nobody's squad
		f = self.fireteams.get(gmpid)
		if f and len(f["bots"]) >= KingOfTheHillZone.FIRETEAM_SIZE :
			Common.SendMessage(gmpid, "Your squad is full (%d bots)" % len(f["bots"]))
			return
		here = Util.UnitPosition(gm.soldierunit)
		team = [ t for t in self.teams if t.pid == gm.team ]
		best = None
		for g in here is not None and team and self.TeamBots(team[0]) or [] :
			if self.followers.has_key(g) or self.boarding.has_key(g) or self.riders.has_key(g) or self.dropping.has_key(g) :
				continue
			bot = Property.CAccess(g)
			sp = bot and bot.soldierunit
			if not sp or not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) or GameUnitSoldier.CurrentVehicle(sp) :
				continue
			pos = Util.SoldierPosition(sp)
			d = pos is not None and math.hypot(pos.x - here.x, pos.z - here.z)
			if pos is not None and d <= FIRETEAM_CALL_RANGE and (not best or d < best[0]) :
				best = (d, g, sp)
		if not best :
			Common.SendMessage(gmpid, "No free bot within %d m" % (FIRETEAM_CALL_RANGE * 10))
			return
		d, g, sp = best
		if not f :
			f = self.fireteams[gmpid] = { "soldier" : gm.soldierunit, "team" : gm.team, "bots" : [], "holdfire" : False, "hold" : False, "look" : None }
		f["hold"] = False
		f["bots"].append(g)
		self.followers[g] = { "leader" : gmpid, "soldier" : sp, "since" : gametime, "told" : False, "fire" : True, "vehicle" : 0, "flyer" : False, "far" : 0, "spot" : None, "sent" : 0, "back" : False, "turn" : False }
		for q in (self.basewait, self.waitspots, self.patrol, self.jobs) :
			q.pop(g, None)
		Common.SendMessage(gmpid, "%s joins you (%d of %d)" % (GamePlay.GetPlayerName(g), len(f["bots"]), KingOfTheHillZone.FIRETEAM_SIZE))
		LOG("KingOfTheHill: bot '%s' %x joins %s's squad from %d m (%d of %d)" % (GamePlay.GetPlayerName(g), g, GamePlay.GetPlayerName(gmpid), d * 10, len(f["bots"]), KingOfTheHillZone.FIRETEAM_SIZE))


	def FollowerStep(self, gmpid, soldiers, gametime) :
		m = self.followers[gmpid]
		f = self.fireteams[m["leader"]]
		sp = m["soldier"]
		if not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
			return
		if not m["told"] and gametime > m["since"] and self.BotsAwake(gametime) :
			m["told"] = True
			Util.TellFollow(sp, f["soldier"])
		pos, lead = Util.UnitPosition(sp), Util.UnitPosition(f["soldier"])
		if m["told"] and pos is not None :
			fire = False
			for team, spots in not f["holdfire"] and not m["back"] and soldiers.items() or [] :
				if team != f["team"] and [ 1 for x, z in spots if math.hypot(x - pos.x, z - pos.z) <= FIRETEAM_FIGHT_RANGE ] :
					fire = True
			if fire != m["fire"] :
				m["fire"] = fire
				self.SquadFire(gmpid, sp, fire, gametime)
		vpid = GameUnitSoldier.CurrentVehicle(sp)
		if vpid != m["vehicle"] :
			LOG("KingOfTheHill: bot '%s' %x of %s's squad %s vehicle %x" % (GamePlay.GetPlayerName(gmpid), gmpid, GamePlay.GetPlayerName(m["leader"]), vpid and "is in" or "is out of", vpid or m["vehicle"]))
			if not vpid and not self.dropping.has_key(gmpid) :
				self.unlocking[m["vehicle"]] = True
				if m["flyer"] and pos is not None and pos.y - sgp.HeightAt(pos.x, pos.z) > BOT_CHUTE_FALL :
					self.dropping[gmpid] = { "vehicle" : m["vehicle"], "at" : gametime, "stage" : "falling", "y" : pos.y }
			m["vehicle"], m["flyer"] = vpid, bool(vpid) and DI.getFCC(vpid) == DI.T_FLYER
		if f["hold"] :
			self.HoldStep(gmpid, m, pos, gametime)
			return
		if pos is None or lead is None or math.hypot(pos.x - lead.x, pos.z - lead.z) <= FIRETEAM_LOST_RANGE :
			m["far"] = 0
		elif not m["far"] :
			m["far"] = gametime
		elif gametime - m["far"] >= FIRETEAM_LOST_TIME :
			leader = m["leader"]
			self.LetGo([gmpid], gametime)
			Common.SendMessage(leader, "%s is too far off and leaves your squad" % GamePlay.GetPlayerName(gmpid))


	def LetGo(self, gmpids, gametime) :
		# these bots go back to the team; those in a vehicle get out
		aboard = []
		for gmpid in gmpids :
			m = self.followers[gmpid]
			self.LeaveFireteam(gmpid)
			sp = m["soldier"]
			if not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) :
				continue
			if m["told"] :
				Util.TellFollow(sp, 0)
				if not m["fire"] :
					self.SquadFire(gmpid, sp, True, gametime)
			if GameUnitSoldier.CurrentVehicle(sp) :
				aboard.append(gmpid)
			elif not self.dropping.has_key(gmpid) :
				self.WaitAgain(gmpid, sp, gametime)
			LOG("KingOfTheHill: bot '%s' %x is let go" % (GamePlay.GetPlayerName(gmpid), gmpid))
		self.DropBots(aboard, gametime, True)


	def EndFireteam(self, gmpid, gametime, why) :
		f = self.fireteams[gmpid]
		if f["bots"] :
			LOG("KingOfTheHill: %x's squad of %d ends (%s)" % (gmpid, len(f["bots"]), why))
			self.LetGo(list(f["bots"]), gametime)
			if gmpid in self.cid2gm.values() :
				Common.SendMessage(gmpid, "Your squad fights for the team again")
		del self.fireteams[gmpid]


	def LeaveFireteam(self, gmpid) :
		# takes a bot out of its squad; returns its leader, or 0
		m = self.followers.pop(gmpid, None)
		if not m :
			return 0
		self.fireteams[m["leader"]]["bots"].remove(gmpid)
		return m["leader"]


	def ClearFollowers(self, vpid) :
		# puts out a player in vpid whose squad is still on foot near it, and stops those bots; True if there were any
		found = False
		for f in self.fireteams.values() :
			if GameUnitSoldier.CurrentVehicle(f["soldier"]) != vpid :
				continue
			c = Property.CAccess(vpid).Position
			for g in f["bots"] :
				sp = self.followers[g]["soldier"]
				if not MsgSys.PropertyExists(sp) or GameUnitSoldier.IsDead(sp) or GameUnitSoldier.CurrentVehicle(sp) :
					continue
				pos = Util.SoldierPosition(sp)
				if pos is not None and math.hypot(pos.x - c.x, pos.z - c.z) <= FIRETEAM_CLEAR_RANGE :
					found = True
					try :
						Util.MakeLeaveOrder(g, vpid)
					except Exception, e :
						LOG("KingOfTheHill: bot %x Leave order raised %s" % (g, e))
			if found :
				GameUnitSoldier.Eject(f["soldier"])
		if found :
			LOG("KingOfTheHill: a player's squad is kept from getting into helicopter %x" % vpid)
			self.calledoff[vpid] = default.CurrentTime()
		return found


	#
	# Lookups: the mode's teams, players and bases.
	#

	def TeamByID(self, tid) :
		for team in self.teams :
			if team.tid == tid :
				return team
		return None


	def Humans(self, team = None, alive = False) :
		# the human players (on team, if given) as (game main, its record); alive: only those with a living soldier
		found = []
		for gmpid in self.cid2gm.values() :
			gm = Property.CAccess(gmpid)
			if gm and (team is None or gm.team == team.pid) and (not alive or (gm.soldierunit and not GameUnitSoldier.IsDead(gm.soldierunit))) :
				found.append((gmpid, gm))
		return found


	def HumansNear(self, team, centre, radius) :
		# returns (game main, soldier) pairs
		near = []
		for gmpid, gm in self.Humans(team, True) :
			pos = Util.UnitPosition(gm.soldierunit)
			if pos and math.hypot(pos.x - centre.x, pos.z - centre.z) <= radius :
				near.append((gmpid, gm.soldierunit))
		return near


	def HumanAlive(self) :
		# bots sleep once no human has a soldier (a dead human's soldier counts until respawn)
		return len([ gmpid for gmpid, gm in self.Humans() if gm.soldierunit and MsgSys.PropertyExists(gm.soldierunit) ]) > 0


	def TellTeam(self, team, msg) :
		for gmpid, gm in self.Humans(team) :
			Common.SendMessage(gmpid, msg)


	def SpawnPoints(self, team) :
		# the team's own spawn points, not mobile ones
		points = []
		for name, splist in team.spawngroups.items() :
			if name != "_mobile" :
				points.extend(splist)
		return points


	def BaseCentre(self, team) :
		# the team's base: the middle of its spawn points, worked out once a round
		if not self.basecentres.has_key(team.tid) :
			points = self.SpawnPoints(team)
			centre = None
			if points :
				x = sum([ sp.GetPosition().x for sp in points ]) / len(points)
				z = sum([ sp.GetPosition().z for sp in points ]) / len(points)
				centre = Vector3(x, sgp.HeightAt(x, z), z)
			self.basecentres[team.tid] = centre
		return self.basecentres[team.tid]
