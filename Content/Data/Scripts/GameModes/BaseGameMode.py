import random
import gui
from default import LOG, LOG_WARN
import GamePlay, GameUnitSoldier, GameUnits, GameUnitVehicle, Terminal
import Net, MsgSys, Item, default, DI, Sound
import MapLoader, MapInfos, SpecLoader
import Property, Common
from Common import Vector3, Quaternion, TupleToVector3
from rsc import GetString as _


import AdvancedServerConfig
from AdvancedServerConfig import advanced_serverconfig
import RankedServerStats



dropgoal_flag = 0



class ScoringModel :

	def __init__(self) :
		self.enemy_player_killed = 0
		self.team_player_killed = 0
		self.enemy_vehicle_destroyed = 0
		self.team_vehicle_destroyed = 0
		self.flagreturn = 0
		self.capture_teamcaps = 0


class Team :

	def __init__(self, name, tid, ally, maxmembers = 0) :
		self.name = name
		self.spawngroups = { "_mobile" : list() }
		self.objectives = list()
		self.pid = 0
		self.tid = tid
		self.ally = ally
		self.maxmembers = maxmembers
		self.Reset()


	def Create(self) :
		self.pid = Common.NewTeam(self.name, self.tid, self.ally, self.maxmembers)
		self.Reset()
		return self.pid


	def Reset(self) :
		self.numtargetscompleted = 0
		self.numtargetsfinished = 0
		for obj in self.objectives :
			obj.Reset()



class Objective :

	def __init__(self, target, points = 1) :
		self.target = target
		self.points = points
		self.Reset()

	def Reset(self) :
		self.target.Reset()
		self.finished = 0
		self.lastdroptime = 0
		self.flagreturntimeout = 0
		self.lastcarrier = 0
		self.destroyedby = 0









class BaseGameMode :

	def __init__(self) :

		global advanced_serverconfig

		self.scoring = ScoringModel()
		
		#
		# common setup
		#
		configfid = MsgSys.GetFolderID("\\Config")
		self.serverconfigpid = MsgSys.GetPropertyID(configfid, "ServerConfig")
		self.accountingpid = MsgSys.GetPropertyID(configfid, "Accounting")
		self.scoringpid = MsgSys.GetPropertyID(configfid, "Scoring")

		self.teamswap = 0
		self.spawnonce = 0
		self.playingrounds = 0
		self.currentround = 0
		self.autospawning = 1

		serverconfig = Property.CAccess(self.serverconfigpid)
		if serverconfig and serverconfig.roundStartDelay > 0 :
			self.delayGameStart = default.CurrentTime() + serverconfig.roundStartDelay * 1000
		else :
			self.delayGameStart = 0

		self.modename = "Unknown Game Mode"
		self.localized_modename = ""
		self.localized_modedesc = ""
		self.scoretableflags = 0
		self.gamemodetype = GamePlay.gmtOther
		self.currentmapname = ""
		self.base_options = {}

		self.items_vehicles = []
		self.currentvehicles = {}
		self.teams = []
		self.tpid2team = {}
		self.spectator_spawnpoints = []

		self.cid2gm = None # this is updated from Server.py on initialization


		#
		# money spirits
		#
		self.supports_moneyspirit1 = True
		self.supports_moneyspirit2 = True
		self.supports_moneyspirit3 = True


		#
		# code for SPM smoothless gametime
		#
		self.spm_clock_active = 0
		self.spm_clock_multiplier = 0
		self.spm_clock_last_tick = 0
		self.spm_clock_real_time = 0
		self.spm_clock_game_time = 0
		self.InitGameTimeClock(advanced_serverconfig["smoothless_time"])		# init smoothless game time


		#
		# Remote-Console-Addon: Auto-Flag return in CTF mode
		#
		self.rca_ctf_autodrop_activ = 0
		self.rca_ctf_autodrop_time  = 0
		self.rca_ctf_autodrop_atteched = [False, False]
		self.rca_ctf_autodrop_touchtime = [0, 0]
		self.rca_ctf_autodrop_cntdownmsg = [0, 0]
		self.InitCTF_AutoDrop(advanced_serverconfig["autoflagreturn_enabled"])		# init flag auto return feature

		#
		# Advertising messages
		#
		self.rca_clanad_timer = 0
		self.rca_clanad_showtime = 0
		self.Init_ClanAdvertising(advanced_serverconfig["admsg_server_time"])		# init advertising feature

		#
		# Manage neutralisation timeout for vehicles
		#
		self.vehicle_neutral_timeout = {}





	#
	# code for auto-flag-return
	#
	def Init_ClanAdvertising(self, advertising_time = 0) :
		self.rca_clanad_timer = 0
		self.rca_clanad_showtime = advertising_time
		return


	#
	# code for auto-flag-return
	#
	def InitCTF_AutoDrop(self, autodrop_activ = 0) :
		self.rca_ctf_autodrop_activ = autodrop_activ
		return


	#
	# code for SPM smoothless gametime
	#
	def InitGameTimeClock(self, clock_multiplier = 0) :
		if self.spm_clock_multiplier == clock_multiplier :
			return
		self.spm_clock_multiplier = clock_multiplier
		self.spm_clock_active = 0
		if self.spm_clock_last_tick == 0 :
			self.spm_clock_last_tick = default.CurrentTime()
		self.spm_clock_real_time = 0
		self.spm_clock_game_time = 0
		if self.spm_clock_multiplier > 0 :
			while self.spm_clock_real_time < 20000 :
				self.spm_clock_game_time += 1
				self.spm_clock_real_time = int(60000 / self.spm_clock_multiplier * self.spm_clock_game_time)
			self.spm_clock_active = 1
		return


	#
	# code for SPM smoothless gametime
	#
	def GetGameTimeMultiplier(self) :
		if not self.spm_clock_active :
			return 0
		else :
			return self.spm_clock_multiplier




	def MapGoalsAchieved(self, gametime) :
		return 0


	def TimelimitReached(self, serverconfig, gametime) :
		if serverconfig.timelimit :
			gs = Property.CAccess(Common.gamestatepid)
			if gametime - gs.gamestarttime >= serverconfig.timelimit * 60000 :
				return 1
		return 0


	def FraglimitReached(self, serverconfig) :
		if len(self.teams) >= 2 :
			if serverconfig.fraglimit and self.highestteamscore >= serverconfig.fraglimit :
				return 3
		else :
			if serverconfig.fraglimit and self.highestfrags >= serverconfig.fraglimit :
				return 2
		return 0

	def FraglimitReachedDeathmatch(self, serverconfig) :
		if self.cid2gm:
			for gmpid in self.cid2gm.values() :
				gm = Property.CAccess(gmpid)
				if serverconfig.fraglimit and gm.kills >= serverconfig.fraglimit :
					return 3
		return 0

		#if len(self.teams) >= 2 :
		#	if serverconfig.fraglimit and self.highestteamscore >= serverconfig.fraglimit :
		#		return 3
		#else :
		#	if serverconfig.fraglimit and self.highestfrags >= serverconfig.fraglimit :
		#		return 2
		#return 0

	def CapturelimitReached(self, serverconfig) :
		if serverconfig.caplimit and self.highestcaps >= serverconfig.caplimit :
			return 4
		return 0


	def WinnerTeam(self, how) :
		return 0


	def RefreshGamemodeOptions(self, opts) :
		serverconfig = Property.CAccess(self.serverconfigpid)
		serverconfig.Lock()
		serverconfig.timelimit = opts.get("timelimit", serverconfig.timelimit)
		serverconfig.fraglimit = opts.get("fraglimit", serverconfig.fraglimit)
		serverconfig.caplimit = opts.get("capturelimit", serverconfig.caplimit)
		serverconfig.roundlimit = opts.get("roundlimit", serverconfig.roundlimit)
		serverconfig.Unlock()


	def ConfigureForMap(self, gamemap) :

		gamemap.Configure()


		# 05.10.2k4 Sven Schlosser
		# #3916  Server resets to defaults at the start of each round.
		
		# setup game mode settings only if the mode has changed!
		if self.modename != Common.lastGameMode or Common.firstRun == True:
			self.currentmapname = gamemap.resourcename
			self.base_options = MapLoader.GetOptionsForGamemodeAndMap(self.modename, gamemap)
			self.RefreshGamemodeOptions(self.base_options)
			Common.firstRun = False
			Common.lastGameMode = self.modename
		# ~3916
		
			# 26.11.2k4 Sven Schlosser
			# #4841  Weapons are not gone after Server restart.
			if self.cid2gm:
				for gmpid in self.cid2gm.values() :
					gm = Property.CAccess(gmpid)
					gm.Lock()
					#gm.hasPlayed = 0
					for weaponSlot in range(GameUnitSoldier.SPAWNWEAPONCOUNT) :	
						gm.spawning_weapons[weaponSlot] = GameUnitSoldier.GetWeaponKeyFromEquipment("Minimal", weaponSlot + 1)
					gm.Unlock()
			else:
				LOG("self.cid2gm = 0!")
			# ~4841

		#
		# load vehicle spawnpoints
		#

		self.items_vehicles = gamemap.Items_Vehicles(self.modename)

		#
		# load spectators spawnpoints
		#

		self.spectator_spawnpoints = gamemap.GetSpectatorSpawnpoints()

		return None	# everything ok


	def LoadMap(self, gamemap) :
		Common.LoadMap(gamemap.mapfile, Common.GameArea(gamemap.gamearea_x, gamemap.gamearea_z, gamemap.gamearea_half_edge), 1)

		res = self.ConfigureForMap(gamemap)
		return res


	def CreateTeams(self) :
		pass


	def RespawnPlayer(self, gmpid, preferredgoal) :

		gm = Property.CAccess(gmpid)
		
		team = self.tpid2team.get(gm.team)
		if team :
			return self.RespawnFromSpawngroups(gmpid, team.spawngroups)

		return False


	def RespawnFromSpawngroups(self, gmpid, spawngroups, equipment = "") :

		res = False
		pos, roty = self.PickSpawnpoint(spawngroups)
		spid = 0
		
		delay = 0
		if self.delayGameStart > 0 :
			delay = self.delayGameStart
		
		if pos :
			if equipment :
				spid = Common.RespawnPlayer(gmpid, pos, roty, equipment, "", delay)
			else :
				spid = Common.RespawnPlayer(gmpid, pos, roty, "", "", delay )
			res = True
			
		return res

        def RespawnAtMovingSpawn(self, gmpid, mspvpid, spawngroups) :
                # spawn player at an extraction position of the vehicle
                pos = TupleToVector3(GameUnits.GetExitPosition(mspvpid))
                spid = 0
                forceYPos = 1 #tell the c++ code not to put the player on the ground
                res = False
                if pos :
                        spid = Common.RespawnPlayer(gmpid, pos, 0, "", "", 0, forceYPos )
                        # now that the player is techically spawned put him in a free seat of the gameunit
                        # if no seat is available the player will simply stay on the extraction position
                        GameUnits.EnterUser(mspvpid, gmpid)
                        res = True

                return res


	def PickSpawnpoint(self, spawngroups) :
		# default values, in case spawngroups are empty

		pos = Common.MapBase()
		roty = 0.0	# degrees, not radian

		# group all available spawnpoints together, pick random spawnpoint

		spawnpoints = list()
		for splist in spawngroups.values() : spawnpoints.extend(splist)

		if spawnpoints :
			spnum = random.randint(0, len(spawnpoints) - 1)
			sp = spawnpoints[spnum]
			pos = sp.GetPosition()
			roty = sp.GetYRotation()

		return pos, roty


	def RespawnVehicle(self, pid) :

		if not self.currentvehicles.has_key(pid) :
			LOG_WARN("RespawnVehicle: no vehicle found for %x" % pid)
			return

		vehicle = self.currentvehicles[pid]
		vehicle.respawn_scheduled = 1
		vehicle.respawn_starttime = default.CurrentTime()


	def OnRespawnVehicle(self, pid) :
		pass


	def SpawnSpectator(self, gmpid, option) :

		# default spawnpoint
		v = Common.MapBase()

		# use spawnpoint from map
		if self.spectator_spawnpoints :
			spnum = random.randint(0, len(self.spectator_spawnpoints) - 1)
			sp = self.spectator_spawnpoints[spnum]
			v = sp.GetPosition()

		Common.CreateSpectator(gmpid, v, option)


	def StartNextRound(self) :

		# reset variables

		self.highestfrags = 0
		self.highestcaps = 0
		self.highestteamscore = 0
		self.rca_ctf_autodrop_atteched = [False, False]
		self.rca_ctf_autodrop_touchtime = [0, 0]

		for team in self.teams :
			team.Reset()


		# spawn items and vehicles for current map

		self.currentvehicles = {}	# remember vehicles so if one is destroyed we know which one

		LOG("have %d items and vehicles" % len(self.items_vehicles))
		for thing in self.items_vehicles :
			pid = thing.Create()
			if pid :
				if isinstance(thing, MapInfos.VehicleInfo) :
					self.currentvehicles[pid] = thing
					self.OnRespawnVehicle(pid)
					#LOG("have vehicle info for %x" % pid)

		# reset moneyspirits

		self.moneyspirit1_done = [ False, False, False ]


	def CreateWaypoints(self, gmpid) :
		pass


	def Tick(self, gametime) :

		# e.g. handle time-dependent score (Conquest)



		#
		# build a list of none neutral vehicles and handle timeouts for vehicle-neutralisation
		#

		if advanced_serverconfig["neutraldestruct_percentage_timeout"] > 0 :
			for gmpid in self.cid2gm.values() :
				gm = Property.CAccess(gmpid)
				vhid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
				if vhid :
					self.vehicle_neutral_timeout[vhid] = gametime + (advanced_serverconfig["neutraldestruct_percentage_timeout"] * 1000)


		for vnto in self.vehicle_neutral_timeout.keys() :
			if self.vehicle_neutral_timeout[vnto] < gametime :
				del self.vehicle_neutral_timeout[vnto]


		#
		# handle vehicle spawning: there is a respawn waittime to every vehicle
		#

		vehicles = self.currentvehicles.values()
		for vehicle in vehicles :
			if vehicle.respawn_scheduled :

				# goal vehicles will respawn immediately, skipping the respawn timer

				respawn = 0
				isRespawnAllowed = GameUnitVehicle.CheckSpawnPosition(vehicle.pos.x,vehicle.pos.y,vehicle.pos.z,1.5)
								
				if isinstance(vehicle, MapInfos.VehicleTarget) :
					LOG("respawn scheduled for goal vehicle %x, skipping respawn timer" % vehicle.vpid)
					respawn = 2
				else :
					serverconfig = Property.CAccess(self.serverconfigpid)
					if default.CurrentTime() - vehicle.respawn_starttime >= serverconfig.vehicle_respawn_time * 1000 :
						respawn = 1
				if respawn and isRespawnAllowed :
					if respawn == 2 :
						olditemid = vehicle.GoalID()
					del self.currentvehicles[vehicle.GetPID()]
					vpid = vehicle.Create()
					if vpid :
						self.currentvehicles[vpid] = vehicle
						self.OnRespawnVehicle(vpid)

						# update waypoints
						if respawn == 2 :
							Common.UpdateWaypoints(olditemid, vehicle.GoalID())

		#
		# tick spirit(s)
		#

		if self.supports_moneyspirit1 :
			self.TickMoneySpirit1(gametime)


		#
		# code for SPM smoothless gametime
		#
		if self.spm_clock_active :
			if default.CurrentTime() - self.spm_clock_last_tick > self.spm_clock_real_time :
				self.spm_clock_last_tick = default.CurrentTime()
				hh, mm, ss, w = Common.GetDaytime()
				t = hh * 60 + mm + self.spm_clock_game_time
				mm = t % 60
				hh = ( t - mm ) / 60 % 24
				Common.SetDaytime(hh, mm, ss)


		#
		# code for Clan-Ad
		#
		if self.rca_clanad_showtime :
			if gametime > self.rca_clanad_timer :
				self.rca_clanad_timer = gametime + (self.rca_clanad_showtime * 60000)
				if not advanced_serverconfig["admsg_server_line1"] == "" : Common.SendGlobalMessage( advanced_serverconfig["admsg_server_line1"] )
				if not advanced_serverconfig["admsg_server_line2"] == "" : Common.SendGlobalMessage( advanced_serverconfig["admsg_server_line2"] )
				if not advanced_serverconfig["admsg_server_line3"] == "" : Common.SendGlobalMessage( advanced_serverconfig["admsg_server_line3"] )
				if not advanced_serverconfig["admsg_server_line4"] == "" : Common.SendGlobalMessage( advanced_serverconfig["admsg_server_line4"] )








	def HandleScore(self, fromplayer, toplayer, weaponname) :

		gametime = default.CurrentTime()
		self.delayGameStart = 0

		# generic score handling method
		# fromplayer = gmpid of player who is supposed to score; may be zero which is an anonymous kill
		# toplayer = gmpid of victim player, or a vehicle pid if a vehicle was destroyed

		fromgm = Property.CAccess(fromplayer)

		# no money for modified clients
		if fromgm and fromgm.hasModifiedData == 1 : return

		if MsgSys.PropertyExists(toplayer) and DI.getFCC(toplayer) != DI.T_GAMEMAIN :
			if fromgm :
				# this is a vehicle or a flyer
				sc = Property.CAccess(self.serverconfigpid)

				##**********************************************************************************
				## Info for new implementation:
				##
				##  1) make sure "toplayer" is a vehicle (done here allready)
				##  2) get price of the vehicle, and only affect score if the price is != 0
				##  3) if the vehicle is an eampty (neutral) vehicle, use new implementation
				##
				##**********************************************************************************
				
				price = Terminal.getItemPrice(GameUnitVehicle.GetRootKey(toplayer))
				LOG("destroyed vehicle, price %d at %f%%" % (price, sc.vehicle_destruction_cash_percentage))
				if price :
					addcash_value = int(price * sc.vehicle_destruction_cash_percentage)

					driver = GameUnitVehicle.GetDriver(toplayer) # returns gmpid of driver
					if not driver :

						#----------------------------------------------------------------------------------------------------------
						# Check if destroyed vehicle is in timeout range and apply score
						# else, just account cash to the player
						#----------------------------------------------------------------------------------------------------------
						if advanced_serverconfig["neutraldestruct_percentage_timeout"] > 0 and self.vehicle_neutral_timeout.has_key(toplayer) and self.vehicle_neutral_timeout[toplayer] >= gametime :

							#--------------------------------------------------------------------------------------------------
							# precalculate both, cash for normal and also neutral vehicles
							#--------------------------------------------------------------------------------------------------
							addcash_value = int(price * sc.vehicle_destruction_cash_percentage)
							addcash_neutral = int(price * advanced_serverconfig["neutraldestruct_percentage"])

							#--------------------------------------------------------------------------------------------------
							# check if the admin tries to give more money for neutral vehicles than for "hot" ones... this is stupied!
							#--------------------------------------------------------------------------------------------------
							if addcash_neutral > addcash_value :
								addcash_neutral = 0

							#--------------------------------------------------------------------------------------------------
							# If the "smooth" feature is enabled, calculate the money value again (based on eamty time)
							#--------------------------------------------------------------------------------------------------
							if advanced_serverconfig["neutraldestruct_percentage_smooth"] :
								timeout = int(advanced_serverconfig["neutraldestruct_percentage_timeout"] * 1000)
								timeleft = int(self.vehicle_neutral_timeout[toplayer] - gametime)
								addcash_value = addcash_neutral + int( float(addcash_value-addcash_neutral) * float( float(timeleft) / float(timeout) ) )

							Common.AddCash(fromplayer, addcash_value)
							RankedServerStats.WriteEvent(0, gametime, fromplayer, toplayer, weaponname, addcash_value, 0)


						else:
							addcash_value = int(price * advanced_serverconfig["neutraldestruct_percentage"])
							Common.AddCash(fromplayer, addcash_value)
							RankedServerStats.WriteEvent(0, gametime, fromplayer, toplayer, weaponname, addcash_value, 0)

					else :
						Common.AddCash(fromplayer, addcash_value)
						RankedServerStats.WriteEvent(0, gametime, fromplayer, toplayer, weaponname, addcash_value, 0)


					#--------------------------------------------------------------------------------------------------
					# Check if passengers had to be "payed out" too ;-)
					# How it works:
					#   - is the "destroyer" inside a vehicle
					#   - get a list of users currently playing
					#   - check if a user (read from list) is in the same vehicle as in "toplayer"
					#   - add cash to the player(s)
					#   - do not add the money to team again
					#
					# Note:
					# It is possible to check out how is driver and how is gunner. The gunner get the shoot anyway
					# and the driver is encountered by GameUnitVehicle.GetDriver(x).
					# This fix the issure where "simple" passengers get also money, couz they are also inside the
					# vehicle. But: This may work fine for Helicopter, wiche are all the time activ. But for tanks
					# where the driver decide to go passiv this will prevent adding of money to this "driver".
					# A timeout to check how was driver is the past may fix this, but makes this also very complex.
					#--------------------------------------------------------------------------------------------------

					fromplayer_vhid = GameUnitSoldier.CurrentVehicle(fromgm.soldierunit)

					if advanced_serverconfig["passengerdestruct_percentage"] > 0 and fromplayer_vhid :
						for gmpid in self.cid2gm.values() :
							gm = Property.CAccess(gmpid)
							vhid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
							if vhid == fromplayer_vhid and fromgm.soldierunit != gm.soldierunit :
								Common.AddCash(gmpid, int(addcash_value * advanced_serverconfig["passengerdestruct_percentage"]), False)
								RankedServerStats.WriteEvent(2, gametime, gmpid, toplayer, "", int(addcash_value * advanced_serverconfig["passengerdestruct_percentage"]), 0)

			return

		togm = Property.CAccess(toplayer)
		if not togm : return

		# no handle score if killed player had modified data
		if togm.hasModifiedData == 1 : return

		fromteam = None
		if fromgm : fromteam = Property.CAccess(fromgm.team)

		acct = Property.CAccess(self.accountingpid)
		scor = Property.CAccess(self.scoringpid)

		if scor == None :
			LOG_WARN( "BaseGameMode.py::BaseGameMode::HandleScore(): scor is None." )
			return

		points = self.scoring.enemy_player_killed
		addkills = 1
		adddeaths_from = 0
		adddeaths_to = 0

		if fromgm and fromplayer == toplayer :
			#---------------------------------------------------------
			# suicide
			#---------------------------------------------------------
			points = self.scoring.team_player_killed
			addkills = 0
			adddeaths_from = 1
			# Huffel 2010-10-24: Deactivated money penalty of team account for selfkill
			Common.AddCash(fromplayer, acct.selfkill, False)
			Common.AddScore(fromplayer, scor.selfkill)
			RankedServerStats.WriteEvent(0, gametime, fromplayer, toplayer, weaponname, acct.selfkill, scor.selfkill)

		else :
			#---------------------------------------------------------
			# player has killed someone else; check for teamkill
			#---------------------------------------------------------
			toteam = Property.CAccess(togm.team)
			if fromteam and toteam and fromteam.alliance == toteam.alliance :

				#--------------------------
				# teamkill !!!
				#--------------------------
				points = self.scoring.team_player_killed
				addkills = 0
				Common.AddCash(fromplayer, acct.teamkill, False)
				Common.AddScore(fromplayer, scor.teamkill)
				RankedServerStats.WriteEvent(1, gametime, fromplayer, toplayer, weaponname, acct.teamkill, scor.teamkill)

			adddeaths_to = 1


		#---------------------------------------------------------
		# handle from-player score
		#---------------------------------------------------------
		if fromgm :
			fromgm.Lock()
			fromgm.score += points
			fromgm.kills += addkills
			fromgm.deaths += adddeaths_from
			self.highestfrags = max(fromgm.score, self.highestfrags)
			fromgm.Unlock(Net.netprioLow)

			# handle money
			if addkills > 0 :
				kill_money = acct.kill
				kill_score = scor.kill

				if fromgm.kills % 3 == 0 :
					kill_money += acct.three_kills
					kill_score += scor.three_kills

				#--------------------------------------------------------------------------------------------------
				# Add cash and score to player how killed an enemy
				#--------------------------------------------------------------------------------------------------
				Common.AddCash(fromplayer, kill_money)
				Common.AddScore(fromplayer, kill_score)
				RankedServerStats.WriteEvent(0, gametime, fromplayer, toplayer, weaponname, kill_money, kill_score)

				#--------------------------------------------------------------------------------------------------
				# Handle score and money for vehicle passengers
				#--------------------------------------------------------------------------------------------------
				kill_money = int(kill_money * advanced_serverconfig["passengerdestruct_percentage"])
				kill_score = int(kill_score * advanced_serverconfig["passengerdestruct_percentage"])

				fromplayer_vhid = GameUnitSoldier.CurrentVehicle(fromgm.soldierunit)

				if advanced_serverconfig["passengerdestruct_percentage"] > 0 and fromplayer_vhid :
					for gmpid in self.cid2gm.values() :
						gm = Property.CAccess(gmpid)
						vhid = GameUnitSoldier.CurrentVehicle(gm.soldierunit)
						if vhid == fromplayer_vhid and fromgm.soldierunit != gm.soldierunit :
							Common.AddCash(gmpid, kill_money, False)
							Common.AddScore(gmpid, kill_score)
							RankedServerStats.WriteEvent(2, gametime, gmpid, toplayer, weaponname, kill_money, kill_score)


		#---------------------------------------------------------
		# handle to-player score
		#---------------------------------------------------------
		if adddeaths_to :
			togm.Lock()
			togm.deaths += adddeaths_to
			togm.Unlock(Net.netprioLow)


		#---------------------------------------------------------
		# handle teamscore
		#---------------------------------------------------------
		if fromteam :
			fromteam.Lock()
			fromteam.score += points
			self.highestteamscore = max(fromteam.score, self.highestteamscore)
			fromteam.Unlock(Net.netprioLow)




	def CaptureScore(self, teampid, points) :
		tprop = Property.CAccess(teampid)
		tprop.Lock()
		tprop.caps += points
		tprop.Unlock(Net.netprioLow)

		if tprop.caps > self.highestcaps :
			self.highestcaps = tprop.caps


	def OnTouchGoalItem(self, gmpid, item, gametime) :
		# this is called when a player touches a goal item
		pass


	def OnDropGoalItem(self, gmpid, itempid, gametime) :
		pass


	def AddMobileSpawnpoint(self, vehiclepid, teamid) :
		pass


	def RemoveMobileSpawnpoint(self, vehiclepid, displaymsg) :
		pass


	def CheckBotKill(self, fromplayer, toplayer) :
		return None


	def TickMoneySpirit1(self, gametime) :
		sc = Property.CAccess(self.serverconfigpid)
		if not sc.moneyspirit1_enabled : return

		gs = None
		for i in range(3) :
			if not self.moneyspirit1_done[i] :
				if not gs : gs = Property.CAccess(Common.gamestatepid)
				if gametime - gs.gamestarttime > sc.moneyspirit1_time[i] * 60000 :
					self.AddCashToAllPlayers(sc.moneyspirit1_amount[i])
					Common.SendTeamSound("benefactor", 0) # send to all players
					Common.SendGlobalMessage( Common.LocalizedMessageFormat( "MsgMoneyFromBenefactor" ) )
					self.moneyspirit1_done[i] = True


	def AddCashToAllPlayers(self, amount) :
		for gmpid in self.cid2gm.values() :
			gm = Property.CAccess(gmpid)
			gm.Lock()
			gm.cash += amount
			gm.Unlock(Net.netprioLow)


	def PlayerReachedGoal(self, gmpid) :
		serverconfig = Property.CAccess(self.serverconfigpid)
		if serverconfig.respawntimer_start >= 0 :
			gm = Property.CAccess(gmpid)
			if gm :
				# clear respawn timer
				#LOG("PlayerReachedGoal %d %d" % (gm.score, self.scoring.capture_teamcaps))
				#Common.PlayerScore(gmpid, self.scoring.capture_teamcaps)
				#LOG("PlayerReachedGoal %d %d" % (gm.score, self.scoring.capture_teamcaps))
				gm.Lock()
				gm.respawntimer_seconds = 0
				gm.Unlock(Net.netprioLow)

	def OnPlayerDeath(self, gmpid) :
		# this is called when a player dies
		pass


class TeamGameMode (BaseGameMode) :

	def __init__(self) :
		BaseGameMode.__init__(self)

		# init teams

		team1 = Team("Team Blue", 1, 1)
		team2 = Team("Team Red", 2, 2)
		self.teams = [ team1, team2 ]


	def CreateTeams(self) :
		self.tpid2team = {}
		for team in self.teams :
			pid = team.Create()
			self.tpid2team[pid] = team


	def Tick(self, gametime) :
		BaseGameMode.Tick(self, gametime)
		self.CheckTargets(gametime)



	def CheckTargets(self, gametime) :
		pass


	def CreateWaypoints(self, gmpid) :
		BaseGameMode.CreateWaypoints(self, gmpid)

		# create one waypoint for each objective
		for team in self.teams :
			for obj in team.objectives :
				Common.AddWaypoint(gmpid, obj.target.GoalID(), team.pid, obj.target.Name(), GamePlay.wptypeTarget)


	def MapGoalsAchieved(self, gametime) :

		if self.playingrounds and self.spawnonce :
			#
			# end round if all members of any team are eliminated
			#
			for team in self.teams :
				if team.ally : # exclude hostage team
					teamsize = GamePlay.TeamSize(team.pid)
					if teamsize :
						dead = Common.CountDeadPlayers(team.pid)
						if dead == teamsize :
							return 200 + self.teams.index(team)

		return 0


	def AddMobileSpawnpoint(self, vehiclepid, teamid) :

		team = None
		for t in self.teams :
			if t.tid == teamid :
				team = t
				break

		if not team :
			LOG_WARN("AddMobileSpawnpoint: cannot add %x, unable to find team %d" % (vehiclepid, teamid))
			return

		splist = team.spawngroups["_mobile"]
		sp = MapLoader.MobileSpawnpoint(vehiclepid)
		splist.append(sp)

		pos = sp.GetPosition()
		LOG("AddMobileSpawnpoint: added %x to team %d @ (%f,%f,%f)" % (vehiclepid, teamid, pos.x, pos.y, pos.z))

		params = { "name" : GameUnitVehicle.GetGameName(vehiclepid) }
		msg = Common.LocalizedMessageFormat( "MobileSpawnpointReady", repr( params ) )
		Common.SendTeamMessage(msg, team.pid)


	def RemoveMobileSpawnpoint(self, vehiclepid, displaymsg) :

		for team in self.teams :
			splist = team.spawngroups["_mobile"]
			for sp in splist :
				if sp.vehiclepid == vehiclepid :
					splist.remove(sp)
					LOG("RemoveMobileSpawnpoint: removed %x from team %d" % (vehiclepid, team.tid))
					if displaymsg :
						params = { "teamname" 	: MsgSys.GetPropertyName(team.pid),
								   "spname" 	: GameUnitVehicle.GetGameName(vehiclepid)
								   }
						Common.SendGlobalMessage( Common.LocalizedMessageFormat( "LostMobileSpawnpointForTeam", repr( params) ) )
					break


class RescueGameMode (TeamGameMode) :

	def __init__(self) :
		TeamGameMode.__init__(self)

		self.playingrounds = 1
		self.spawnonce = 1
		self.scoretableflags = Common.scoretableflags.showTeamCaps
		self.gamemodetype = GamePlay.gmtRescue

		team1 = Team("SWAT Team", 1, 1)
		team2 = Team("Terrorists", 2, 2)
		self.teams = [ team1, team2 ]

		self.rescuezones = []

		self.sound_we_took_objective = "we_took_the_enemy_flag"
		self.sound_our_objective_was_taken = "our_flag_was_taken"
		self.sound_objective_captured = "capture"
		self.sound_objective_destroyed = "" # empty means, don't play a sound


	def ConfigureForMap(self, gamemap) :

		res = TeamGameMode.ConfigureForMap(self, gamemap)
		if res : return res

		#
		# load spawnpoints from map
		#

		for team in self.teams :
			spawngroups = gamemap.GetSpawnGroups(self.modename, team.tid)
			if not spawngroups :
				return "no spawnpoints for mode '%s' team %d" % (self.modename, team.tid)
			team.spawngroups.update(spawngroups)

		#
		# load target zones from map
		#

		self.rescuezones = gamemap.GetExtractionZones(self.modename)
		if not self.rescuezones : return "no rescue zone"

		return None


	def CreateWaypoints(self, gmpid) :
		TeamGameMode.CreateWaypoints(self, gmpid)

		# add waypoints for extraction zones
		for zone in self.rescuezones :
			Common.AddWaypoint(gmpid, zone.GetPosition(), 0, "Extraction", GamePlay.wptypeExtractionZone)


	def MapGoalsAchieved(self, gametime) :

		res = TeamGameMode.MapGoalsAchieved(self, gametime)
		if res : return res

		serverconfig = Property.CAccess(self.serverconfigpid)

		res = self.TimelimitReached(serverconfig, gametime)
		if res : return res

		for team in self.teams :
			if team.ally : # only player teams, not the hostage team
				# check if a team killed the wrong objective
				for obj in team.objectives :
					if obj.destroyedby :
						gm = Property.CAccess(obj.destroyedby)
						if gm :
							if gm.team == self.teams[0].pid :
								return 301 # other team wins
							elif gm.team == self.teams[1].pid :
								return 300 # other team wins

			# all objectives reached?
			l = len(team.objectives)
			if l > 0 and team.numtargetscompleted >= l :
				return 100 + self.teams.index(team)

		return 0


	def CheckTargets(self, gametime) :

		# if a target has been completed, handle capture score for its team.

		for team in self.teams :
			for obj in team.objectives :
				if not obj.finished :
					if obj.target.IsDestroyed() :
						obj.finished = 2
						team.numtargetscompleted += 1
						obj.destroyedby = obj.target.GetAttackerID()
						Common.SendTeamSound(self.sound_objective_destroyed, 0) # send to all players
						RankedServerStats.WriteEvent(12, gametime, obj.destroyedby, 0, obj.target.Name())
					else :
						for zone in self.rescuezones :
							if obj.target.IsInsideZone(zone) :

								obj.finished = 1
								team.numtargetscompleted += 1
								team.numtargetsfinished += 1

								obj.target.CaptureAndDisengage()

								msg = self.Message_Completed(team.name, obj.target, zone.name)
								Common.SendGlobalMessage(msg)
								Common.SendTeamSound(self.sound_objective_captured, team.pid)

								if obj.lastcarrier :
									acct = Property.CAccess(self.accountingpid)
									Common.AddCash(obj.lastcarrier, acct.objective_secured)
									scor = Property.CAccess(self.scoringpid)
									Common.AddScore(obj.lastcarrier, scor.objective_secured)									
									RankedServerStats.WriteEvent(13, gametime, obj.lastcarrier, 0, obj.target.Name(), acct.objective_secured, scor.objective_secured)


	def OnTouchGoalItem(self, gmpid, itempid, gametime) :

		gm = Property.CAccess(gmpid)

		# skip if soldier is dead
		if not gm.soldierunit or GameUnitSoldier.IsDead(gm.soldierunit) :
			return

		# skip if goal is a item and soldier is in a vehicle
		# (soldier must leave the vehicle in order to touch a flag or a flagstaff)
		type, subtype = Item.GetType(itempid)
		if subtype != "vehicle" and GameUnitSoldier.CurrentVehicle(gm.soldierunit) :
			return

		team = self.teams[0]
		if gm.team != team.pid : return

		for obj in team.objectives :

			if obj.target.GoalID() == itempid :
				# pick up the item
				obj.target.Take(gm.soldierunit)

				msg = self.Message_Taken(GamePlay.GetPlayerName(gmpid), obj.target)
				Common.SendGlobalMessage(msg)
				Common.SendTeamSound(self.sound_we_took_objective, team.pid)
				Common.SendTeamSound(self.sound_our_objective_was_taken, self.teams[1].pid)

				obj.lastcarrier = gmpid

				RankedServerStats.WriteEvent(10, gametime, gmpid, 0, obj.target.Name())


	def OnDropGoalItem(self, gmpid, itempid, gametime) :

		team = self.teams[0]
		obj = team.objectives[0] # only one objective

		obj.lastdroptime = gametime
		obj.target.Drop()

		gm = Property.CAccess(gmpid)

		# Send message
		params = { "player" : GamePlay.GetPlayerName(gmpid), "objective" : obj.target.Name() }
		msg = Common.LocalizedMessageFormat( "DroppedRescueObjective", repr( params ) )
		Common.SendGlobalMessage(msg)
		RankedServerStats.WriteEvent(11, gametime, gmpid, 0, obj.target.Name())


	def WinnerTeam(self, how) :

		winnerteam = None

		if how >= 300 :
			#
			# a team has destroyed one of its objectives
			#
			teamindex = how - 300
			winnerteam = self.teams[teamindex]

		elif how >= 200 :
			#
			# one team is dead, the other one wins
			#
			teamindex = how - 200
			winnerteam = self.teams[1 - teamindex]

		elif how >= 100 :
			#
			# a team has reached all its goals
			#
			team = self.teams[how - 100]
			if team.numtargetsfinished == team.numtargetscompleted :
				winnerteam = team

		elif how == 1 :
			#
			# round/map timelimit reached: the team with objectives has not fulfilled them
			#
			if self.teams[0].objectives and not self.teams[1].objectives :
				winnerteam = self.teams[1]
			elif self.teams[1].objectives and not self.teams[0].objectives :
				winnerteam = self.teams[0]

		if winnerteam :
			self.CaptureScore(winnerteam.pid, 1)
			return winnerteam.tid

		return 0


	def Message_Taken(self, playername, target) :
		params = { "player" : playername, "objective" : target.Name() }
		return Common.LocalizedMessageFormat( "TookRescueObjective", repr( params ) )


	def Message_Completed(self, teamname, target, zonename) :
		params = { "teamname" : teamname,
				   "objective" : target.Name(),
				   "location" : zonename
				   }
		return Common.LocalizedMessageFormat( "SecuredRescueObjective", repr( params ) )


	def CheckBotKill(self, fromplayer, toplayer) :
		for team in self.teams :
			for obj in team.objectives :
				if isinstance(obj.target, MapInfos.PlayerTarget) and obj.target.gmpid == toplayer :
					if fromplayer :
						RankedServerStats.WriteEvent(14, default.CurrentTime(), fromplayer, 0, obj.target.Name())
						fromgm = Property.CAccess(fromplayer)
						params = { "player" : GamePlay.GetPlayerName(fromplayer) }
						return Common.LocalizedMessageFormat( "HostageKilledPublic", repr( params ) )
					return Common.LocalizedMessageFormat( "HostageKilledPrivate" )
		return None



class DestroyGameMode (TeamGameMode) :

	def __init__(self) :
		TeamGameMode.__init__(self)

		self.playingrounds = 1
		self.spawnonce = 1
		# the "spawnonce" feature is not discussed yet.
		# how to handle teamchange or joining during the round?
		self.gamemodetype = GamePlay.gmtDestroy

		self.scoretableflags = Common.scoretableflags.showTeamCaps

		team1 = Team("Terrorists", 1, 1)
		team2 = Team("SWAT Team", 2, 2)
		self.teams = [ team1, team2 ]

		self.sound_objective_destroyed = Sound.GetLocalizedSoundName("vct")


	def ConfigureForMap(self, gamemap) :

		res = TeamGameMode.ConfigureForMap(self, gamemap)
		if res : return res

		#
		# load spawnpoints from map
		#

		for team in self.teams :
			spawngroups = gamemap.GetSpawnGroups(self.modename, team.tid)
			if not spawngroups : return "no spawnpoints for mode '%s' team %d" % (self.modename, team.tid)
			team.spawngroups.update(spawngroups)

		return None


	def CreateWaypoints(self, gmpid) :
		TeamGameMode.CreateWaypoints(self, gmpid)

		#
		# have one team base waypoint
		#
		gm = Property.CAccess(gmpid)
		team = self.tpid2team.get(gm.team)
		if team :
			for sgname, spawnpoints in team.spawngroups.items() :
				if sgname != "_mobile" and spawnpoints :
					sp = spawnpoints[0]
					Common.AddWaypoint(gmpid, sp.pos, 0, "Base", GamePlay.wptypeTeamBase)
					break


	def MapGoalsAchieved(self, gametime) :

		res = TeamGameMode.MapGoalsAchieved(self, gametime)
		if res : return res

		serverconfig = Property.CAccess(self.serverconfigpid)

		res = self.TimelimitReached(serverconfig, gametime)
		if res : return res

		# check objectives: if all objectives of any team are completed, this map is finished
		for team in self.teams :
			# the other team destroyed our objective - we won!
			if team.numtargetscompleted > team.numtargetsfinished :
				return 300 + self.teams.index(team)

			l = len(team.objectives)
			if l > 0 and team.numtargetscompleted >= l :
				return 100 + self.teams.index(team)

		return 0


	def CheckTargets(self, gametime) :

		# if a target has been completed, handle capture score for its team.

		for team in self.teams :
			for obj in team.objectives :
				if not obj.finished :
					if obj.target.IsDestroyed() :
						obj.finished = 2
						team.numtargetscompleted += 1

						# count success only if the right team destroys the target
						# otherwise lose this round (see MapGoalsAchieved())
						gmpid = obj.target.GetAttackerID()
						gm = Property.CAccess(gmpid)
						if gm and gm.team == team.pid :
							team.numtargetsfinished += 1

						params = { "player" : GamePlay.GetPlayerName(gmpid), "objective" : obj.target.Name() }
						Common.SendGlobalMessage( Common.LocalizedMessageFormat( "DestroyedObjective", repr( params ) ) )
						Common.SendTeamSound(self.sound_objective_destroyed, 0)

						if obj.lastcarrier :
							acct = Property.CAccess(self.accountingpid)
							Common.AddCash(obj.lastcarrier, acct.target_detroyed)
							scor = Property.CAccess(self.scoringpid)
							Common.AddScore(obj.lastcarrier, scor.target_detroyed)
							RankedServerStats.WriteEvent(13, gametime, gmpid, 0, obj.target.Name())
							


	def WinnerTeam(self, how) :

		winnerteam = None

		if how >= 300 :
			#
			# the other team has destroyed one of our objectives
			#
			teamindex = how - 300
			winnerteam = self.teams[teamindex]

		elif how >= 200 :
			#
			# one team is dead, the other one wins
			#
			teamindex = how - 200
			winnerteam = self.teams[1 - teamindex]

		elif how >= 100 :
			#
			# a team has reached all its goals
			#
			team = self.teams[how - 100]
			if team.numtargetsfinished == team.numtargetscompleted :
				winnerteam = team

		elif how == 1 :
			#
			# round/map timelimit reached
			#
			if self.teams[0].objectives and not self.teams[1].objectives :
				winnerteam = self.teams[1]
			elif self.teams[1].objectives and not self.teams[0].objectives :
				winnerteam = self.teams[0]

		if winnerteam :
			self.CaptureScore(winnerteam.pid, 1)
			return winnerteam.tid

		return 0


class CaptureGameMode (TeamGameMode) :

	def __init__(self) :
		TeamGameMode.__init__(self)

		self.playingrounds = 0
		self.scoretableflags = Common.scoretableflags.showTeamCaps
		self.gamemodetype = GamePlay.gmtCapture

		# this is looked for in the map (later: XML-config).
		# type (item or vehicle), name of item XML file
		self.objectives = None, None

		# sound names
		self.sound_our_flag_returned = "our_flag_returned"
		self.sound_enemy_flag_returned = "enemy_flag_returned"
		self.sound_we_took_the_enemy_flag = Sound.GetLocalizedSoundName("vrf") # was: "we_took_the_enemy_flag"
		self.sound_our_flag_was_taken = Sound.GetLocalizedSoundName("vre") # was: "our_flag_was_taken"
		self.sound_we_captured_the_flag = "capture"

		self.sound_our_flag_autoreturn = "our_flag_return_warning"
		self.sound_enemy_flag_autoreturn = "enemy_flag_return_warning"

        # Huffel 28-08-2010: Enable mobile respawn for capture gamemodes
	def RespawnPlayer(self, gmpid, preferredgoal) :

		# spawn at given goal from manual spawnpoint selection
                itemtype, itemsubtype = Item.GetType(preferredgoal)

		sgname = ""
		# if a mobile respawn is selected, spawn player there
		if itemtype == "simo" :
			sgname = "_mobile"
			gm = Property.CAccess(gmpid)
			team = self.tpid2team.get(gm.team)
			if team and team.spawngroups.has_key(sgname) :
                                # pick the mobile spawnpoint from the list of all mobile spawnpoints for this team
				spawnpoints = team.spawngroups[sgname]
				mspvpid = Item.GetOwner(preferredgoal) # get vehicle pid
				splist = [ msp for msp in spawnpoints if msp.vehiclepid == mspvpid ]
				if splist :
                                        spawngroups = { sgname : splist }
					if GameUnitVehicle.IsMovingSpawn(mspvpid) :
						return self.RespawnAtMovingSpawn(gmpid, mspvpid, spawngroups)
					else :
        					return self.RespawnFromSpawngroups(gmpid, spawngroups)
					return self.RespawnFromSpawngroups(gmpid, spawngroups)

                # if no mobile respawn is selected, spawn player at base 
                else :
                        gm = Property.CAccess(gmpid)
			team = self.tpid2team.get(gm.team)
			if team :
                                # get first spawngroup that is not a mobile respawn and spawn player there
                                for sg in team.spawngroups :
                                        if not sg == "_mobile" :
                                                spawnpoints = { sg : team.spawngroups[sg] }
               					return self.RespawnFromSpawngroups(gmpid, spawnpoints)

			LOG("cannot spawn %x '%s' at %x: strange item type '%s' '%s'" % (
			gmpid, MsgSys.GetPropertyName(gmpid), preferredgoal, itemtype, itemsubtype))

		# if there is no spawngroup found, spawn player at random spawnpoint
		return TeamGameMode.RespawnPlayer(self, gmpid, preferredgoal)	


	def ConfigureForMap(self, gamemap) :

		res = TeamGameMode.ConfigureForMap(self, gamemap)
		if res : return res

		#
		# load spawnpoints from map
		#

		for team in self.teams :
			spawngroups = gamemap.GetSpawnGroups(self.modename, team.tid)
			if not spawngroups : return "no spawnpoints for '%s' team %d" % (self.modename, team.tid)
			team.spawngroups.update(spawngroups)

		#
		# load goal items from map
		#

		for team in self.teams :
			targets = gamemap.GetGoals(self.modename, team.tid)
			if not targets : return "goals missing"
			target = targets[0]
			LOG("Capture game mode configuration: have target '%s' for team %d" % (target.Name(), team.tid))
			team.objectives = [ Objective(target) ]
			self.items_vehicles.append(target)


		# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!
		#
		# Read map specifications:
		#
		# !!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!!

		try :
			vars = {}

			gs = Property.CAccess(Common.gamestatepid)
			gmp = SpecLoader.GameMapSpecifications( gs.gamemap_mapresource )
			gmp.getOptions( "default", self.modename, vars )

			if vars.has_key( "flagreturn_time" ) :
				self.rca_ctf_autodrop_time = int( vars["flagreturn_time"] )
			else :
				self.rca_ctf_autodrop_time = 0

		except :
			self.rca_ctf_autodrop_time = 0
			pass

		return None




	def MapGoalsAchieved(self, gametime) :

		res = TeamGameMode.MapGoalsAchieved(self, gametime)
		if res : return res

		serverconfig = Property.CAccess(self.serverconfigpid)

		res = self.TimelimitReached(serverconfig, gametime)
		if res : return res

		res = self.CapturelimitReached(serverconfig)
		if res : return res

		return 0


	def CheckTargets(self, gametime) :

		# has any touched flag timed out? if so, return it to its original position.

		self.CheckFlagReturn(gametime, self.teams[0], self.teams[1])
		self.CheckFlagReturn(gametime, self.teams[1], self.teams[0])


	def CheckFlagReturn(self, gametime, ahhteam, ohhteam) :
		obj = ahhteam.objectives[0]

		if obj.target.IsDropped() and gametime - obj.lastdroptime >= obj.flagreturntimeout * 1000 :
			obj.target.Return()
			self.rca_ctf_autodrop_atteched[ahhteam.tid-1] = False
			Common.SendGlobalMessage( Common.LocalizedMessageFormat( "FlagReturned", repr( { "teamname" : ahhteam.name } ) ) )
			Common.SendTeamSound(self.sound_our_flag_returned, ahhteam.pid)
			Common.SendTeamSound(self.sound_enemy_flag_returned, ohhteam.pid)


		#
		# Check if enemy took the flag too long
		#
		if self.rca_ctf_autodrop_activ == 1 and self.rca_ctf_autodrop_time and self.rca_ctf_autodrop_atteched[ohhteam.tid-1] == True :

			delta_time = gametime-self.rca_ctf_autodrop_touchtime[ohhteam.tid-1]
			return_time = (self.rca_ctf_autodrop_time * 1000) - delta_time

			if delta_time >= (self.rca_ctf_autodrop_time * 1000) :
				ohhteam.objectives[0].target.Return()
				Common.SendGlobalMessage( Common.LocalizedMessageFormat( "FlagReturned", repr( { "teamname" : ohhteam.name } ) ) )
				Common.SendTeamSound(self.sound_our_flag_returned, ohhteam.pid)
				Common.SendTeamSound(self.sound_enemy_flag_returned, ahhteam.pid)
				self.rca_ctf_autodrop_atteched[ohhteam.tid-1] = False

			else :
				warning_levels = [120, 60, 30, 10, 9, 8, 7, 6, 5, 4, 3, 2, 1]

				for timelevel in warning_levels :
					# XXsec. warning
					if return_time <= (timelevel * 1000) and self.rca_ctf_autodrop_cntdownmsg[ohhteam.tid-1] <= warning_levels.index(timelevel) and timelevel <= self.rca_ctf_autodrop_time:
						self.rca_ctf_autodrop_cntdownmsg[ohhteam.tid-1] = warning_levels.index(timelevel) + 1
						Common.SendGlobalMessage( "Warning: %s will loose flag in %d seconds!" % (ahhteam.name, timelevel) )
						Common.SendTeamSound(self.sound_our_flag_autoreturn, ahhteam.pid)
						Common.SendTeamSound(self.sound_enemy_flag_autoreturn, ohhteam.pid)



	def OnDropGoalItem(self, gmpid, itempid, gametime) :

		if dropgoal_flag : return

		enemyteam = None

		if self.teams[0].objectives[0].target.GoalID() == itempid :
			enemyteam = self.teams[0]
		elif self.teams[1].objectives[0].target.GoalID() == itempid :
			enemyteam = self.teams[1]

		if enemyteam :

			enemyobj = enemyteam.objectives[0] # only one objective
			if enemyobj.target.touched :

				if isinstance(enemyobj.target, MapInfos.ItemTarget) :
					# drop only items, not vehicles

					# return goal immediately if dropped outside game area
					if enemyobj.target.IsBeyondSoftBorder() :
						enemyobj.flagreturntimeout = 0
					else :
						enemyobj.flagreturntimeout = 60
					enemyobj.lastdroptime = gametime
					enemyobj.target.Drop()

				params = { "player" : GamePlay.GetPlayerName(gmpid),
						   "teamname" : enemyteam.name,
						   "itemname" : enemyobj.target.Name()
						   }
				Common.SendGlobalMessage( Common.LocalizedMessageFormat( "DroppedCaptureItem", repr( params ) ) )
				RankedServerStats.WriteEvent(11, gametime, gmpid, 0, enemyobj.target.Name())


	def OnTouchGoalItem(self, gmpid, itempid, gametime) :

		global dropgoal_flag

		gm = Property.CAccess(gmpid)

		# skip if soldier is dead
		if not gm.soldierunit or GameUnitSoldier.IsDead(gm.soldierunit) :
			return

		# skip if goal is a item and soldier is in a vehicle
		# (soldier must leave the vehicle in order to touch a flag or a flagstaff)
		type, subtype = Item.GetType(itempid)
		if subtype == "vehicle" :
			# goal is a vehicle
			pass
		else :
			# goal is an item
			if GameUnitSoldier.CurrentVehicle(gm.soldierunit) :
				return


		ourteam = None
		enemyteam = None

		if gm.team == self.teams[0].pid :
			ourteam = self.teams[0]
			enemyteam = self.teams[1]
		elif gm.team == self.teams[1].pid :
			ourteam = self.teams[1]
			enemyteam = self.teams[0]

		if ourteam and enemyteam :
			ourflag = ourteam.objectives[0].target
			enemyflag = enemyteam.objectives[0].target

			if enemyflag.GoalID() == itempid :

				# we have touched the enemy flag, pick it up

				enemyflag.Take(gm.soldierunit)

				# send message + sound request
				params = { "player" : GamePlay.GetPlayerName(gmpid),
						   "teamname" : enemyteam.name,
						   "itemname" : enemyflag.Name()
						   }
				Common.SendGlobalMessage( Common.LocalizedMessageFormat( "TookCaptureItem", repr( params ) ) )
				Common.SendTeamSound(self.sound_we_took_the_enemy_flag, ourteam.pid)
				Common.SendTeamSound(self.sound_our_flag_was_taken, enemyteam.pid)
				RankedServerStats.WriteEvent(10, gametime, gmpid, 0, enemyflag.Name())

				#
				# Set auto-flag-return "attached" flag
				#
				if self.rca_ctf_autodrop_atteched[enemyteam.tid-1] == False :
					self.rca_ctf_autodrop_atteched[enemyteam.tid-1] = True		# enemy flag attached!
					self.rca_ctf_autodrop_touchtime[enemyteam.tid-1] = gametime	# time where enemy flag was attached
					self.rca_ctf_autodrop_cntdownmsg[enemyteam.tid-1] = 0


			elif ourflag.GoalID() == itempid :

				# we have touched our own flag

				if ourflag.touched :

					dropgoal_flag = 1 # this prevents a "has dropped goal"-message from being sent

					# remember vehicle pid; in Return() it is deleted and recreated!
					oldpid = 0
					if isinstance(ourflag, MapInfos.VehicleInfo) :
						oldpid = ourflag.GetPID()

					# return the own flag
					ourflag.Return()

					# update vehicle mapping
					if oldpid :
						pid = ourflag.GetPID()
						if self.currentvehicles.has_key(oldpid) :
							del self.currentvehicles[oldpid]
						self.currentvehicles[pid] = ourflag
						self.OnRespawnVehicle(pid)

					Common.PlayerScore(gmpid, self.scoring.flagreturn)

					# send message + sound request
					params = { "player" : GamePlay.GetPlayerName(gmpid),
							   "teamname" : ourteam.name, "itemname" : ourflag.Name()
							   }
					Common.SendGlobalMessage( Common.LocalizedMessageFormat( "ReturnedCaptureItem", repr( params ) ) )
					Common.SendTeamSound(self.sound_our_flag_returned, ourteam.pid)
					Common.SendTeamSound(self.sound_enemy_flag_returned, enemyteam.pid)
					RankedServerStats.WriteEvent(15, gametime, gmpid, 0, ourflag.Name(), 0, self.scoring.flagreturn)

					#
					# Reset auto-flag-return "attached" flag
					#
					self.rca_ctf_autodrop_atteched[ourteam.tid-1] = False	# Team returnd flag from enemy



				elif GameUnitSoldier.CurrentGoalItem(gm.soldierunit) == enemyflag.GoalID() :

					# score!

					dropgoal_flag = 1 # this prevents a "has dropped goal"-message from being sent

					self.CaptureScore(gm.team, 1)

					# remember vehicle pid; in CaptureAndReturn() it is deleted and recreated!
					oldpid = 0
					if isinstance(enemyflag, MapInfos.VehicleInfo) :
						oldpid = enemyflag.GetPID()

					# flag is captured
					enemyflag.CaptureAndReturn()

					# update vehicle mapping
					if oldpid :
						pid = enemyflag.GetPID()
						if self.currentvehicles.has_key(oldpid) :
							del self.currentvehicles[oldpid]
						self.currentvehicles[pid] = enemyflag
						self.OnRespawnVehicle(pid)

					# send score message + sound request
					params = { "player" : GamePlay.GetPlayerName(gmpid),
							   "teamname" : enemyteam.name, "itemname" : enemyflag.Name()
							   }

					Common.SendGlobalMessage( Common.LocalizedMessageFormat( "CapturedCaptureItem", repr( params ) ) )
					Common.SendTeamSound(self.sound_we_captured_the_flag, ourteam.pid)

					# give cash

					acct = Property.CAccess(self.accountingpid)
					scor = Property.CAccess(self.scoringpid)
					Common.AddCash(gmpid, acct.capture)
					Common.AddScore(gmpid, scor.capture)

					RankedServerStats.WriteEvent(13, gametime, gmpid, 0, enemyflag.Name(), acct.capture, scor.capture)

                                        # Huffel: 2010-11-26: Added commander score for game mode goal
                                        commID = GamePlay.GetActiveCommander(ourteam.pid)
                                        if commID and commID != gmpid :
                                                Common.AddScore(commID, scor.comm_goal)
                                                # TODO: Add Ranking Event


					self.PlayerReachedGoal(gmpid)

					#
					# Reset auto-flag-return "attached" flag
					#
					self.rca_ctf_autodrop_atteched[enemyteam.tid-1] = False	# flag from enemy captured

				dropgoal_flag = 0


	def WinnerTeam(self, how) :

		t0 = Property.CAccess(self.teams[0].pid)
		t1 = Property.CAccess(self.teams[1].pid)

		if t0.caps > t1.caps :
			return t0.id
		elif t1.caps > t0.caps :
			return t1.id

		return 0
