import math, random, struct
import sgp, Net, MsgSys, Item, ODB, default, DI, Property, Common
import GamePlay, GameUnitSoldier, GameUnits, GameUnitVehicle, GameUnitBotAI, Message
from default import LOG
from Common import Vector3, TupleToVector3
import KingOfTheHillNames
import KingOfTheHillZone
from KingOfTheHillZone import BOT_ARMOUR, BOT_CHUTE_FALL, BOT_LAUNCHERS, BOT_RIFLES, BOT_SNIPER_RIFLES, BOT_SNIPER_TYPE, BOT_STINGER, BOT_TRANSPORTS, BOT_TRUCKS, DIRECTOR_MIN_STEP, DRILL_TRUCKS, ZONE_MARKER_ITEM


#
# King of the Hill helpers that don't use the mode's state: positions, vehicles, markers, orders
# and bot areas. Server only.
#

EVENT_USE_REQUEST = 4		# the engine's eOnUseRequest item event (RequestParachute)


#
# Positions
#

def SoldierPosition(soldierpid) :
	# the engine keeps a soldier's position on its SGP object (the kill feed reads it the same way)
	so = Property.CAccess(soldierpid)
	obj = so and so.SGPObjectPropertyID and Property.CAccess(so.SGPObjectPropertyID)
	if not obj :
		return None
	return Vector3(obj.Position.x, obj.Position.y, obj.Position.z)


def LookDirection(soldierpid) :
	# which way a soldier on foot faces, as (x, z) of length 1; None in a vehicle
	so = Property.CAccess(soldierpid)
	obj = so and not GameUnitSoldier.CurrentVehicle(soldierpid) and so.SGPObjectPropertyID and Property.CAccess(so.SGPObjectPropertyID)
	if not obj :
		return None
	q = obj.Rotation
	x, z = -2.0 * (q.x * q.z + q.w * q.y), 2.0 * (q.x * q.x + q.y * q.y) - 1.0
	d = math.hypot(x, z)
	return d > 0.1 and (x / d, z / d) or None


def UnitPosition(soldierpid) :
	# where a soldier is (its vehicle's position if it's in one)
	vpid = GameUnitSoldier.CurrentVehicle(soldierpid)
	if vpid :
		try :
			return TupleToVector3(GameUnits.GetExitPosition(vpid))
		except Exception :
			return None
	return SoldierPosition(soldierpid)


def Direction(a, b) :
	# unit vector from a to b along the ground; (0, 0) if they're the same spot
	dx, dz = b.x - a.x, b.z - a.z
	d = math.hypot(dx, dz)
	if d < 0.001 :
		return 0.0, 0.0
	return dx / d, dz / d


def SideBySide(p, dx, dz, along, off, heading) :
	# the spot along units from p in direction (dx, dz) and off units to its side, as (x, y, z, heading)
	x, z = p.x + dx * along - dz * off, p.z + dz * along + dx * off
	return x, sgp.HeightAt(x, z), z, heading


def SpotAwayFrom(pos, centre, radius) :
	# a random spot within radius of centre, at least DIRECTOR_MIN_STEP from pos if there's room, else the furthest tried
	best = None
	for i in range(20) :
		d, a = radius * math.sqrt(random.random()), random.random() * 2 * math.pi
		x, z = centre.x + d * math.sin(a), centre.z + d * math.cos(a)
		away = math.hypot(x - pos.x, z - pos.z)
		if away >= DIRECTOR_MIN_STEP :
			return x, z
		if not best or away > best[0] :
			best = (away, x, z)
	return best[1], best[2]


def OnGround(vpid) :
	# under 5 m off the ground counts as landed
	try :
		x, y, z = GameUnits.GetExitPosition(vpid)
	except Exception :
		return False
	return y - sgp.HeightAt(x, z) < BOT_CHUTE_FALL


#
# Vehicles
#

def IsTransport(vpid) :
	# a transport helicopter or plane; goes by the vehicle's name, e.g. "Chinook"
	try :
		if DI.getFCC(vpid) != DI.T_FLYER :
			return False
		key = str(MsgSys.GetPropertyName(vpid))
	except Exception, e :
		LOG("KingOfTheHill: reading vehicle %x raised %s" % (vpid, e))
		return False
	transport = False
	for name in BOT_TRANSPORTS :
		if name in key.lower() :
			transport = True
	return transport


def IsTruck(vpid) :
	# a truck bots ride in
	try :
		return DI.getFCC(vpid) == DI.T_VEHICLE and GameUnitVehicle.GetGameName(vpid) in BOT_TRUCKS
	except Exception :
		return False


def IsToolTruck(vpid) :
	try :
		return GameUnitVehicle.GetGameName(vpid) in DRILL_TRUCKS
	except Exception :
		return False


#
# Map and commander markers
#

def CreateMarkerItem(name, typename, pos) :
	try :
		pid = Item.createItem(name, typename, pos.x, pos.y, pos.z, 0, 0, 1)
	except Exception, e :
		LOG("KingOfTheHill: marker '%s' from '%s' raised %s" % (name, typename, e))
		return 0

	if not pid :
		LOG("KingOfTheHill: marker '%s' from '%s' returned 0" % (name, typename))
		return 0

	# team 0 = neutral
	Item.SetByteUserValue(pid, 0, 0, 0)
	return pid


def CreateRing(label, centre, radius, count) :
	pids = []
	for i in range(count) :
		pid = CreateMarkerItem("KingOfTheHill %s Ring %d" % (label, i), ZONE_MARKER_ITEM, KingOfTheHillZone.RingPoint(centre, radius, i, count))
		if pid :
			pids.append(pid)
	if count :
		LOG("KingOfTheHill: %d of %d %s ring markers placed (radius %f)" % (len(pids), count, label, radius))
	return pids


def CreateCommanderMarker(team, label, kind, c) :
	# a commander marker of the given kind; returns its id, or 0
	pid = 0
	try :
		pid = Property.Create(Common.folders.targetManager, "Target", 0x74677274)
		tg = Property.CAccess(pid)
		tg.Lock()
		SetMarkerPosition(tg, c)
		tg.gameUnitID = 0
		tg.teamID = team.pid
		tg.userValue0 = 0
		tg.userValue1 = 0
		tg.type = kind
		tg.eTargetReceiver = 1
		tg.updateFrequency = 0
		tg.lastUpdateTime = default.CurrentTime()
		tg.flags = 2
		tg.receiver = 1
		tg.Unlock()
		Net.AddNetProperty(pid, Net.localClient, Net.reliableOnly)
	except Exception, e :
		LOG("KingOfTheHill: %s's %s marker raised %s" % (team.name, label, e))
		if pid and MsgSys.PropertyExists(pid) :
			Property.Delete(pid)
		return 0
	return pid


def SetMarkerPosition(tg, c) :
	# marker positions are relative to the game area's centre
	m = Common.MapBase()
	tg.position.x, tg.position.y, tg.position.z = c.x - m.x, sgp.HeightAt(c.x, c.z), c.z - m.z


#
# Bot orders, AI areas, kit and parachutes
#

def MakeOrder(kind, d0, d1, ownergm, commandergm) :
	# a script order of the engine's type kind with its two data values, built like a commander's (ExpirationTime can't be written from script)
	pid = 0
	try :
		pid = Property.Create(Common.folders.GameTickers, "Commander_Task_0", DI.T_COMMANDERTASK)
		tk = Property.CAccess(pid)
		tk.Lock()
		try :
			tk.Type = kind
			tk.Data[0], tk.Data[1] = d0, d1
			tk.OwnerGMId = ownergm
			tk.CommanderGMId = commandergm
			tk.WayPointId = 0
			tk.VehicleIcon = 0
		finally :
			tk.Unlock()
		Net.AddNetProperty(pid, Net.localClient, Net.reliableOnly)
	except Exception, e :
		if pid and MsgSys.PropertyExists(pid) :
			Property.Delete(pid)
		raise Exception("%s; record %x deleted" % (e, pid))
	return pid


def MakeMoveOrder(ownergm, tx, tz, commandergm) :
	# a script MoveTo order (type 0, data = the spot in 1/256 units)
	return MakeOrder(0, int(tx * 256), int(tz * 256), ownergm, commandergm)


def MakeEnterOrder(ownergm, vpid) :
	# a script Enter order (type 1, data = the vehicle); its record stays until the bot is seated
	return MakeOrder(1, vpid, 0, ownergm, ownergm)


def MakeLeaveOrder(ownergm, vpid) :
	# a script Leave order (type 2, data = the vehicle)
	return MakeOrder(2, vpid, 0, ownergm, ownergm)


def TellFollow(soldierpid, leaderpid) :
	# the bot follows that soldier, dropping its orders; 0: nobody any more
	Message.Create(0x28, 0, Property.CAccess(soldierpid).BotID, 0, 1, leaderpid)


def TellFire(soldierpid, fire) :
	# the bot may shoot, or stops shooting even when shot at
	Message.Create(fire and 0x2a or 0x29, 0, Property.CAccess(soldierpid).BotID)


def TellSeen(soldierpid) :
	# the bot sees its target ("targetspotted" in StateMachines.xml)
	bot = Property.CAccess(soldierpid).BotID
	Message.Create(0x3a, bot, bot)


def AttackState(bot) :
	# the state a bot's attack is in (KingOfTheHillGuardSM.xml), None if it isn't attacking
	sm = Property.CAccess(MsgSys.GetPropertyID(MsgSys.GetFolderID("\\AI\\StateMachines"), "SM_kothguard_%d" % bot))
	state = sm and Property.CAccess(sm.CurrentState)
	return state and state.Type or None


def TellWalkOn(bot) :
	# a bot waiting in "initattack" walks closer to its enemy ("noaim" in StateMachines.xml)
	Message.Create(0x3f, bot, bot)


def LastShot(gmpid) :
	# when a player or bot last fired a gun (engine time, 0: never)
	shot = Property.CAccess(gmpid).instantshot
	return shot and Property.CAccess(shot).launchtime or 0


def TellNoNoise(soldierpid) :
	# the bot drops the noise it would go and look at, if any
	Message.Create(0x22, 0, Property.CAccess(soldierpid).BotID, 0, 1, 4)


def MapReach(c) :
	# how far a wake box near c must reach to cover the whole map
	gs = Property.CAccess(Common.gamestatepid)
	sc = Property.CAccess(gs.serverconfig)
	m = Common.MapBase()
	return gs.gamemap_gamearea_half_edge + sc.hardborder + max(abs(c.x - m.x), abs(c.z - m.z))


def CreateCentredArea(name, c, size, reach) :
	# GameUnitBotAI.CreateArea(name, a, b, c, d, x, y, z):
	#  - (c, d): bots patrol from (x, z) to (x + 2c, z + 2d)
	#  - (a, b): wake box centred on (x, z)
	#  - MoveTo orders only reach (x, z) +/- (c, d)
	return GameUnitBotAI.CreateArea(name, size + reach, size + reach, size, size, c.x - size, c.y, c.z - size)


def BotName(tid, taken) :
	# a name for a bot of that team, e.g. "bot_Ivan Petrenko", not one of the taken ones; with an unused
	# first name while there are any left
	used = [ n.split(" ")[0] for n in taken ]
	names = [ ("bot_" + first, family) for firsts, families in KingOfTheHillNames.NAMES[tid] for first in firsts for family in families ]
	names = [ n for n in names if n[0] not in used ] or names
	return random.choice([ "%s %s" % n for n in names if "%s %s" % n not in taken ] or [ "%s %s" % names[0] ])


def BotGear(armour = None) :
	# a rifle, armour and at most one launcher: a Stinger with chance BOT_STINGER_CHANCE, else an
	# anti-tank one with chance BOT_LAUNCHER_CHANCE; shuttle pilots (given their armour) get none.
	# With chance BOT_SNIPER_CHANCE a fighting bot is a sniper instead: a sniper rifle, armour and
	# a Stinger (BotType gives its AI file). The chances are read from KingOfTheHillZone each time, as
	# LoadSettings can change them.
	if not armour and random.random() < KingOfTheHillZone.BOT_SNIPER_CHANCE :
		return [ random.choice(BOT_SNIPER_RIFLES), random.choice(BOT_ARMOUR), BOT_STINGER ]
	gear = [ random.choice(BOT_RIFLES), armour or random.choice(BOT_ARMOUR) ]
	if not armour :
		r = random.random()
		chance = KingOfTheHillZone.BOT_STINGER_CHANCE
		if r < chance :
			gear.append(BOT_STINGER)
		elif r < chance + KingOfTheHillZone.BOT_LAUNCHER_CHANCE :
			gear.append(random.choice(BOT_LAUNCHERS))
	return gear


def BotType(gear) :
	# the AI file for a bot with this BotGear kit: snipers and Stinger bots see further
	if gear and (gear[0] in BOT_SNIPER_RIFLES or BOT_STINGER in gear) :
		return BOT_SNIPER_TYPE
	return KingOfTheHillZone.BOT_TYPE


def StingerOf(soldierpid) :
	# the Stinger a bot carries, or 0
	for pid in MsgSys.GetPropertyList(Common.folders.Items) :
		if Item.GetOwner(pid) == soldierpid and str(MsgSys.GetPropertyName(pid)).find(BOT_STINGER) >= 0 :
			return pid
	return 0


def LockStinger(itempid, vpid) :
	# locks a launcher on to an aircraft's body item, 0 for none
	target = vpid and BodyItem(vpid)
	bits = struct.unpack("<f", struct.pack("<L", target))[0]
	it = Property.CAccess(itempid)
	it.Lock()
	try :
		v = it.UserVector_0
		v.x, v.y, v.z = bits, bits, 0.0
		it.UserVector_0 = v
		it.Event = 13
		it.EventTrigger = (it.EventTrigger + 1) & 0xff
	finally :
		it.Unlock()


def SetSeatUser(seat, user, old = None) :
	# sets who uses a seat; with old, players' games are told of the change
	it = Property.CAccess(seat)
	it.Lock()
	try :
		it.UserID = user
		if old is not None :
			it.PreviousUserID = old
			it.Event = Item.ON_USE
			it.EventTrigger = it.ClEventTrigger = (it.EventTrigger + 1) & 0xff
	finally :
		it.Unlock()


def EndSeatUse(seat, soldierpid) :
	# tells a soldier's game that their use of a seat a bot has is over
	vpid, bot = Item.GetOwner(seat), Property.CAccess(seat).UserID
	pos = Property.CAccess(vpid).Position
	free = [ it for it in Item.GetItemsInSphere(pos.x, pos.y, pos.z, 2.0, "seat") if Item.GetOwner(it) == vpid and not Property.CAccess(it).UserID ][:1]
	for it in free :
		SetSeatUser(it, soldierpid)
	for user, old in ((0, bot), (soldierpid, 0), (0, soldierpid), (bot, 0)) :
		SetSeatUser(seat, user, old)
	for it in free :
		SetSeatUser(it, 0)


def Flares(pos, radius) :
	# the flares an aircraft has let go of near pos; the one still loaded has an owner
	return [ it for it in Item.GetItemsInSphere(pos.x, pos.y, pos.z, radius, "grenade") if str(MsgSys.GetPropertyName(it)).find("Flare_") >= 0 and not Item.GetOwner(it) and not Property.CAccess(it).UserID ]


def VehiclePosition(vpid) :
	p = Property.CAccess(vpid).Position
	return Vector3(p.x, p.y, p.z)


def Armour(vpid) :
	# the armour on a vehicle's sides
	return ODB.QueryValue(ODB.OpenSubKey(GameUnitVehicle.GetRootKey(vpid), "Vehicle"), "fResistanceSide") or 0.0


def TakeSpares(itempid) :
	# takes the spare missiles out of a loaded launcher (user value 0: byte 0 loaded, byte 1 spares); returns how many
	v = Item.GetUserValue(itempid, 0)
	spares = (v >> 8) & 0xff
	if not v & 0xff or not spares :
		return 0
	Item.SetUserValue(itempid, 0, v & ~0xff00)
	return spares


def GiveSpare(itempid) :
	# one spare missile into an empty launcher: its bot reloads
	Item.SetUserValue(itempid, 0, (Item.GetUserValue(itempid, 0) & ~0xffff) | 0x100)


def GuidedMissiles() :
	# game main -> its guided missile now in the air
	return dict([ (Property.CAccess(pid).Player, pid) for pid in MsgSys.GetPropertyList(Common.folders.Shots) if DI.getFCC(pid) == DI.T_ROCKETV2 ])


def Aboard(vpid) :
	# whether anyone sits in the vehicle
	p = Property.CAccess(vpid).Position
	for it in Item.GetItemsInSphere(p.x, p.y, p.z, 2.0, "seat") :
		if Item.GetOwner(it) == vpid and Property.CAccess(it).UserID :
			return True
	return False


def BodyItem(vpid) :
	# the item the engine keeps a vehicle's health and lock warnings in, or 0
	p = Property.CAccess(vpid).Position
	for it in Item.GetItemsInSphere(p.x, p.y, p.z, 0.5, "simo") :
		if Item.GetOwner(it) == vpid :
			return it
	return 0


def Health(pid) :
	# a soldier's or a vehicle's health
	if DI.getFCC(pid) == DI.T_SOLDIER :
		return GameUnitSoldier.GetHealth(pid)
	it = BodyItem(pid)
	return it and Item.GetUserValue(it, 2) & 0xffff or 0


def SetSoldierHealth(soldierpid, health) :
	# the low 16 bits of user value 2 of the item the engine keeps it in
	p = UnitPosition(soldierpid)
	for it in p and Item.GetItemsInSphere(p.x, p.y, p.z, 0.5, "simo") or [] :
		if Item.GetOwner(it) == soldierpid :
			Item.SetUserValue(it, 2, (Item.GetUserValue(it, 2) & ~0xffff) | health)
			return True
	return False


def VehicleItem(vpid, name) :
	# a vehicle's item by its name, e.g. "CANNON_0", or 0
	x, y, z = GameUnits.GetExitPosition(vpid)
	for it in Item.GetItemsInSphere(x, y, z, 3.0, "cannon") :
		if Item.GetOwner(it) == vpid and MsgSys.GetPropertyName(it) == name :
			return it
	return 0


def GunEvent(itempid, soldierpid, event, aim = None) :
	# an item event on a helicopter's gun nobody sits at: 13 aims it at (up, left), radians from the hull's own axes,
	# 7 presses the trigger, 9 lets go; the soldier is its user only for the call
	it = Property.CAccess(itempid)
	it.Lock()
	try :
		if aim :
			v = it.UserVector_3
			v.x, v.y, v.z = aim[0] % (2 * math.pi), aim[1] % (2 * math.pi), 0.0
			it.UserVector_3 = v
		it.UserID = soldierpid
		it.Event = event
		it.EventTrigger = (it.EventTrigger + 1) & 0xff
	finally :
		it.Unlock()
	it = Property.CAccess(itempid)
	it.Lock()
	try :
		it.UserID = 0
	finally :
		it.Unlock()


def TurnGun(itempid, aim) :
	# turns a land vehicle's gun whose driver sits at it: (up, turn) in radians, the turn as a compass bearing;
	# written every step
	it = Property.CAccess(itempid)
	it.Lock()
	try :
		v = it.UserVector_3
		v.x, v.y, v.z = aim[0] % (2 * math.pi), aim[1] % (2 * math.pi), 0.0
		it.UserVector_3 = v
	finally :
		it.Unlock()


def HeldGunEvent(itempid, event) :
	# an item event on a gun its user sits at: 7 presses its first trigger (the main gun), 9 lets go; 8 and 10 the
	# second (the machine gun)
	it = Property.CAccess(itempid)
	it.Lock()
	try :
		it.Event = event
		it.EventTrigger = (it.EventTrigger + 1) & 0xff
	finally :
		it.Unlock()


def Turned(q, v, back = False) :
	# (x, y, z) v turned by the quaternion q, or by its inverse
	s = back and -1.0 or 1.0
	x, y, z, w = s * q.x, s * q.y, s * q.z, q.w
	tx, ty, tz = 2 * (y * v[2] - z * v[1]), 2 * (z * v[0] - x * v[2]), 2 * (x * v[1] - y * v[0])
	return (v[0] + w * tx + y * tz - z * ty, v[1] + w * ty + z * tx - x * tz, v[2] + w * tz + x * ty - y * tx)


def GroundBetween(a, b) :
	# whether a hill stands between two (x, y, z) points, looked at every 5 m
	n = int(math.hypot(b[0] - a[0], b[2] - a[2]) / 0.5) + 1
	for i in range(1, n) :
		k = float(i) / n
		if sgp.HeightAt(a[0] + (b[0] - a[0]) * k, a[2] + (b[2] - a[2]) * k) > a[1] + (b[1] - a[1]) * k :
			return True
	return False


def WayOffSlope(pos) :
	# None if a bot at pos has no ground of 42 degrees or more within 10 m; else (x, z) of flatter ground 30 to 80 m away
	# by the gentlest straight way, or pos's own if every way is too steep
	def around(x, z) :
		h = sgp.HeightAt(x, z)
		return max([ abs(sgp.HeightAt(x + a, z + b) - h) for a, b in ((1.0, 0.0), (-1.0, 0.0), (0.0, 1.0), (0.0, -1.0), (0.7, 0.7), (0.7, -0.7), (-0.7, 0.7), (-0.7, -0.7)) ])
	if around(pos.x, pos.z) < 0.9 :
		return None
	best = None
	for i in range(16) :
		dx, dz = 0.5 * math.sin(i * math.pi / 8), 0.5 * math.cos(i * math.pi / 8)
		h, worst = sgp.HeightAt(pos.x, pos.z), 0.0
		for n in range(1, 17) :
			x, z = pos.x + dx * n, pos.z + dz * n
			up = (sgp.HeightAt(x, z) - h) / 0.5
			h, worst = h + up * 0.5, max(worst, up)
			if worst > 1.0 :
				break
			if n >= 6 and (best is None or worst - 0.02 * n < best[0]) and around(x, z) < 0.6 :
				best = (worst - 0.02 * n, x, z)
	return best and best[1:] or (pos.x, pos.z)


def CanWalkStraight(pos, x, z) :
	# no climb steeper than 42 degrees on the straight line from pos
	d = math.hypot(x - pos.x, z - pos.z)
	n = int(d / 0.5) + 1
	h = sgp.HeightAt(pos.x, pos.z)
	for i in range(1, n + 1) :
		g = sgp.HeightAt(pos.x + (x - pos.x) * i / n, pos.z + (z - pos.z) * i / n)
		if g - h > 0.9 * d / n :
			return False
		h = g
	return True


def RequestParachute(gmpid, soldierpid) :
	# opens a bot's chute the way a player's game does; the bot must already be falling
	chutes = [ pid for pid in MsgSys.GetPropertyList(Common.folders.Items) if Item.GetOwner(pid) == soldierpid and Item.GetType(pid)[0] == "parachute" ]
	if not chutes :
		LOG("KingOfTheHill: parachute: '%s' has no parachute item" % GamePlay.GetPlayerName(gmpid))
		return
	name = "Item Interact %d" % Net.noClient
	iapids = [ pid for pid in MsgSys.GetPropertyList(Common.folders.Interact) if DI.getFCC(pid) == DI.T_ITEM_INTERACT and MsgSys.GetPropertyName(pid) == name ]
	if not iapids :
		LOG("KingOfTheHill: parachute: no '%s' property" % name)
		return
	try :
		ia = Property.CAccess(iapids[0])
		ia.Lock()
		ia.item = chutes[0]
		ia.UserID = soldierpid
		ia.OwnerID = 0
		ia.UserValue_0 = 0
		ia.UserValueIdx = 0
		ia.event = EVENT_USE_REQUEST
		ia.event_trigger = ia.event_trigger + 1
		ia.Unlock()
	except Exception, e :
		LOG("KingOfTheHill: parachute: request for '%s' raised %s" % (GamePlay.GetPlayerName(gmpid), e))


#
# Players and built things
#

def ChangeCash(gmpid, amount) :
	# player only; a negative amount charges
	Common.AddCash(gmpid, amount, False)


def ColouredName(team) :
	tm = Property.CAccess(team.pid)
	return "^%X%s^?" % (tm.textcolour, team.name)


def BuiltID(pid) :
	# pending emplacements have a name, not an id
	if isinstance(pid, str) :
		return pid
	return "%x" % pid
