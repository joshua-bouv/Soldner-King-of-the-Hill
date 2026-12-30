import math, random
import GameUnitSoldier, sgp, ODB, Terminal
import Common, Property, default


#
# King of the Hill settings and the Zone checks, shared by the server mode (GameModes/KingOfTheHill.py)
# and the HUD (MileStone.py).
#
# Distances are in world units: one unit is 10 m, so 0.3 is 3 m and 50 is 500 m.
#

HOLD_TIME = 30000			# ms between Zone ticks; the leading team scores at each (31000 at most, see the HUD fields below)
ZONE_CASH = 100				# paid at each Zone tick to everyone alive in the Zone
HOT_ZONE_CASH = 200			# the same, in the Hot Zone
DROP_CASH = 50				# paid to a human transport pilot for each teammate who gets out alive in the Zone, having got in outside it
DROP_SURVIVE_CASH = 50		# paid to that pilot too for each of them still alive DROP_SURVIVE_TIME (ms) later
DROP_SURVIVE_TIME = 30000
DROP_HOT_TIMES = 2			# both are paid this many times for one who gets out in the Hot Zone
DROP_LOAD_TIME = 3000		# drops less than this many ms apart are one load, paid with one message
MONEY_SOUND = "KingOfTheHill_Money"	# coin sound with the "+$" line for kill money (Xml/Sound/soundinfos.xml); "" for none
ZONE_MONEY_SOUND = "KingOfTheHill_ZoneMoney"	# the quieter coin for Zone money; "" for none
CASH_FILE = "$0/bin/Config/koth_cash.txt"	# players' cash by name, kept across restarts and maps (one line each: cash, a tab, the name)
								# delete it with the server stopped to start everyone at start_amount again
CASH_SAVE_INTERVAL = 30000		# ms between writes of CASH_FILE, when a player's cash has changed
ZONE_RADIUS = 50.0			# units (500 m); a map's "radius" in MAPS overrides it
HOT_ZONE_RADIUS = 10.0		# units (100 m); the Hot Zone wanders inside the Zone, and a player in it counts as 2
ZONE_MARKER_ITEM = "KingOfTheHill_ZoneMarker"	# goal item marking the Zone on the map; "Flagstaff" shows Conquest's flag pole as well
ZONE_RING_MARKERS = 12		# markers round the Zone's edge, drawing it on the map; 0 for none
HOT_ZONE_RING_MARKERS = 8	# markers spread along the Hot Zone's edge; 0 for none
HOT_ZONE_MOVE_TIME = 240000	# ms the Hot Zone takes to glide to its next spot (about 1.5 m/s on average); 0 keeps it in the middle

# How often the server checks things, in ms: lower reacts sooner but costs more server time
ZONE_SCAN_TIME = 250			# who's in the Zone; the Zone counts, the HUD fields and the bot director share it
HOT_ZONE_MARKER_TIME = 1000		# moving the Hot Zone's map and commander markers
DRILL_TICK_TIME = 500			# the drills and the toolkit trucks
BOT_TICK_TIME = 500				# waiting, riding and patrolling bots, and the shuttles
BOT_BALANCE_TIME = 1000			# bot counts against BOT_TEAM_SIZE
CASH_CHECK_TIME = 1000			# new players' saved cash (CASH_FILE)
BUILD_CHECK_TIME = 1000			# destroyed built pieces
GOAL_CHECK_TIME = 1000			# the capture and time limits


#
# What players can build ("!rcon build <name>" or the "]" menu):
#   name : (kind, item definition, distance ahead in units, rise depth in units)
# Prices are in the item files. Pieces and structures are goal items that rise out of the ground over
# BUILD_TIME, starting their own height down so the top shows straight away. Emplacements are the map's
# weapon stands (vehicles) and appear after BUILD_TIME.
#
BUILDABLE = {
	"wall" :			("piece", "KingOfTheHill_Sandbags_Wall", 0.3, 0.15),
	"straight" :		("piece", "KingOfTheHill_Sandbags_Straight", 0.3, 0.075),
	"round" :			("piece", "KingOfTheHill_Sandbags_Round", 0.3, 0.075),
	"corner" :			("piece", "KingOfTheHill_Sandbags_Corner", 0.3, 0.09),
	"tanktrap" :		("piece", "KingOfTheHill_TankTrap_Concrete", 0.3, 0.16),
	"hedgehog" :		("piece", "KingOfTheHill_TankTrap_Steel", 0.3, 0.15),
	"dugout_long" :		("structure", "KingOfTheHill_Dugout_Long", 0.6, 0.23),
	"dugout_square" :	("structure", "KingOfTheHill_Dugout_Square", 0.5, 0.27),
	"watchtower" :		("structure", "KingOfTheHill_Watchtower", 0.6, 1.5),
	"ramp" :			("structure", "KingOfTheHill_Ramp", 0.7, 0.5),
	"tow" :				("emplacement", "tow_stand", 0.5, 0.0),
	"stinger" :			("emplacement", "stinger_stand", 0.5, 0.0),
	"drill" :			("drill", "KingOfTheHill_Drill", 0.5, 0.2),
}

BUILD_SIDE = { "tow" : 0.2, "stinger" : 0.2 }	# units to the right, for pieces the soldier would hide
LOOK_TURN = math.radians(45.0)	# how far a soldier's aim turns before the body follows

def BuildFile(piece) :
	# the piece's item file; emplacement files are named "RB_" + the key
	kind, definition, distance, depth = BUILDABLE[piece]
	if kind == "emplacement" :
		definition = "RB_" + definition
	return ODB.OpenKey(definition)

def BuildPrice(piece) :
	# price from the item file, as the base game reads it
	return Terminal.getItemPrice(BuildFile(piece))

def BuildModel(piece) :
	# the name of the piece's 3D model, from its item file
	key = BuildFile(piece)
	return ODB.QueryValue(ODB.OpenSubKey(key, "Item") or ODB.OpenSubKey(key, "Vehicle"), "sModel")

def BuildSpot(soldierpid, piece) :
	# where a soldier's piece goes and the direction it faces, the way the soldier looks: x, z, fx, fz, or None
	so = Property.CAccess(soldierpid)
	obj = so and so.SGPObjectPropertyID and Property.CAccess(so.SGPObjectPropertyID)
	ctl = so and so.SoldierCtrlID and Property.CAccess(so.SoldierCtrlID)
	if not obj or not ctl :
		return None
	look = ctl.iRotY * 7.0 / 32767.0 + ctl.iTargetX / 127.0 * LOOK_TURN
	fx, fz = math.sin(look), -math.cos(look)
	ahead, side = BUILDABLE[piece][2], BUILD_SIDE.get(piece, 0.0)
	return obj.Position.x + fx * ahead - fz * side, obj.Position.z + fz * ahead + fx * side, fx, fz

BUILD_STAND_FLOOR = 0.1			# units (1 m): TOW and Stinger stands fall through floors, so none are built on one higher than this
BUILD_FLOOR_MIN = 0.01			# units (10 cm): a soldier standing this far above the terrain is on a floor, a roof or an object

def BuildFloor(soldierpid) :
	# the height of the floor a soldier stands on in a building, or None on the terrain or in the air
	so = Property.CAccess(soldierpid)
	obj = so and so.SGPObjectPropertyID and Property.CAccess(so.SGPObjectPropertyID)
	ctl = so and so.SoldierCtrlID and Property.CAccess(so.SoldierCtrlID)
	# in the air: jumping (stance 2), or a posture from 9 (swimming, falling, climbing)
	if not obj or not ctl or (ctl.controlBitField0 >> 4 & 3) == 2 or (ctl.controlBitField1 >> 1 & 15) > 8 :
		return None
	pos = obj.Position
	if pos.y - sgp.HeightAt(pos.x, pos.z) < BUILD_FLOOR_MIN :
		return None
	return pos.y

def BuildHeight(x, z, floor) :
	# the height a piece stands at: on the floor (BuildFloor), or on the terrain where that is higher
	return max(sgp.HeightAt(x, z), floor or 0.0)

def BuildRotation(fx, fz, turn = 0) :
	# heading in degrees and rotation of a piece facing (fx, fz), turned clockwise by turn degrees
	heading = math.degrees(math.atan2(fx, fz)) + BUILD_TURN - turn
	return heading, default.Euler2Quaternion(heading, 0, 0)
BUILD_GRID = 16					# squares per unit of the build grid (62.5 cm each)
BUILD_GRID_REACH = 0.4			# units (4 m) the square a player asks for may be from the spot the server finds

def BuildSquare(x, z) :
	# the grid square nearest (x, z)
	return int(round(x * BUILD_GRID)), int(round(z * BUILD_GRID))

# how many of each kind a player can have standing at once
BUILD_PIECE_LIMIT = 50			# sandbags and tank traps
BUILD_STRUCTURE_LIMIT = 6		# dugouts, watchtowers and ramps
BUILD_EMPLACEMENT_LIMIT = 4		# TOW and Stinger stands

def BuildLimit(kind) :
	# a drill is one per team, and only inside the Zone
	return { "piece" : BUILD_PIECE_LIMIT, "structure" : BUILD_STRUCTURE_LIMIT, "emplacement" : BUILD_EMPLACEMENT_LIMIT, "drill" : 1 }[kind]

BUILD_LADDERS = {				# a ladder put up with a structure, as the maps place the watchtower's:
	"watchtower" : ("Ladder14", 0.3, -0.058, 180.0),	# item, x and z offset in the structure's frame (units), turn (degrees)
}
BUILD_TURN = 0.0				# degrees added to the soldier's heading to line the models up
BUILD_DESTROYED_TIME = 10000	# ms a destroyed piece stays before it's deleted
BUILD_UNDO_REFUND = 1.0			# share of the cost "!rcon undo" gives back; destroyed pieces can't be undone
BUILD_TIME = 3000				# ms a piece takes to rise; emplacements appear after the same time
BUILD_COOLDOWN = 2000			# ms after a build before the same player can build again

# The drill: while it runs it pulls the Hot Zone towards it. It stores
# tools, counted in seconds of drilling, which the toolkit trucks bring: a truck carries one load, empties it
# into its team's drill when a player of that team drives it close, and is full again at its team's base.
# A player starts it from the build menu at the drill; it runs until its tools are used up, then rests.
DRILL_ENABLED = 1				# 0: the server refuses drill builds (the build menu still shows the button)
DRILL_TRUCKS = ( "M977 HEMMT", "Fuchs TPz 1 A7" )	# the toolkit trucks, by their game name (sGameName)
DRILL_TRUCK_LOAD = 100			# seconds of drilling one truck carries
DRILL_MAX_RUN = 300				# seconds: the most tools a drill stores (3 truck loads), so the longest run
DRILL_COOLDOWN = 180000			# ms a drill rests after a run ends
DRILL_TOOL_RANGE = 1.5			# units (15 m): a truck this near its team's drill unloads, and a player this near starts it
DRILL_PULL_SPEED = 0.6			# units a second (6 m/s) the Hot Zone moves towards running drills
DRILL_BOT_SPREAD = 3.0			# units (30 m): bots attacking or defending a drill go to a spot this near it

BOT_TEAM_SIZE = 11				# fighters per team: bots top each team up to this once a human has spawned; 0 for no bots.
								# A team with a shuttle also gets its pilot as an extra player.
BOT_ORDER_ARRIVED = 5.0			# units (50 m): Zone bots go by order to the spots the bot director picks; one this near its spot gets
								# its next. They only move while a human is alive somewhere on the map.

# The bot director picks each Zone bot's next spot. Every DIRECTOR_PLAN_TIME each team
# is "ahead" (it leads the Zone), "behind" (another team leads and it can't catch up by stepping into the Hot Zone)
# or "push", and its bots are split between jobs: hold (the Hot Zone), attack (an enemy soldier on foot in the
# Zone) and contest (anywhere in the Zone).
DIRECTOR_PLAN_TIME = 15000		# ms between team plans
DIRECTOR_SHARES = {				# state -> share of the team's Zone bots that hold, attack and contest
	"ahead" : (0.50, 0.25, 0.25),
	"push" : (0.75, 0.25, 0.0),
	"behind" : (0.25, 0.75, 0.0),	# behind: attackers only go for the leading team
}
DIRECTOR_HOT_NEAR = 10.0		# units (100 m): a bot this near the Hot Zone's edge goes in
DIRECTOR_HOT_LEAD = 30000		# ms: holders head for where the Hot Zone will be this far ahead
DIRECTOR_MIN_STEP = 10.0		# units (100 m): the shortest hold or contest walk, where there's room
DIRECTOR_HOLD_STAY = ( 30000, 45000 )	# ms, shortest and longest: a holder that has arrived inside the Hot Zone stays this long
								# before its next spot, or until it is out of the Hot Zone
DIRECTOR_ATTACK_PER_TARGET = 2	# most attackers one team sends at one enemy
DIRECTOR_ATTACK_REACH = 20.0	# units (200 m): an attacker only takes a target this near; with none it holds
DIRECTOR_RETARGET = 10.0		# units (100 m): an attacker is re-ordered when its target moves this far from its spot
DIRECTOR_MAX_LEG = 20.0			# units (200 m): the longest director order; a further spot is reached in legs this long
DIRECTOR_STEEP_WAIT = 15000		# ms: a bot that hasn't moved 10 m in this, on ground too steep to climb,
								# walks off it first and then gets a new spot
DIRECTOR_STEEP_WALK = 40000		# ms it has for that
DIRECTOR_SPOT_TRIES = 10		# spots tried for a bot when a fence lies between it and the first
DIRECTOR_ORDER_TIMEOUT = 600000	# ms: a bot that hasn't arrived gets a new order by then
BOT_LEAVE_DELAY = 10000			# ms after a leaving bot's death before it's deleted; deleting it sooner crashed the engine
BOT_BASE_RADIUS = 20.0			# units (200 m) round the middle of a team's spawn points that count as its base
BOT_MOBILE_SPAWN_CHANCE = 0.5	# chance a shuttle team's bot uses that mobile spawn point instead of waiting at the base
BOT_TRANSPORTS = ( "chinook", "uh60", "uh1d", "mi-17", "mi-38", "cougar", "ka-60", "ka-29", "dauphin", "osprey", "c130", "an-72", "y-7h" )
								# helicopters and transport planes bots ride in: the vehicle's key contains one of these (lower case)
BOT_TRUCKS = DRILL_TRUCKS + ( "Ural-6301", "GAZ-66" )	# trucks bots ride in with a player driving, by their game name
BOT_TRUCK_STAND = 3000			# ms a truck stands still at its team's base before bots are called to it
BOT_TRUCK_MOVED = 0.03			# units (0.3 m): one that covers more between two checks (BOT_TICK_TIME) is moving
BOT_TRUCK_STOPPED = 1000		# ms after a truck last moved before bots get out of it
BOT_CHUTE_FALL = 0.5			# units (5 m): a jumping bot opens its chute after falling this far; from lower, it just gets out
BOT_CHUTE_TIMEOUT = 15000		# ms a jumping bot is watched for that fall before it's left to itself
BOT_BOARD_TIMEOUT = 60000		# ms a waiting bot has to walk to a helicopter and get in before it waits on
BOT_WAIT_HOP_MIN = 1.4			# units (14 m): shortest hop of a bot strolling round its base while it waits
BOT_WAIT_HOP_MAX = 1.9			# units (19 m): longest hop
BOT_WAIT_REHOP = 0.9			# units (9 m): its next hop goes out this near its spot
BOT_WAIT_REORDER = 10000		# ms with no new hop before one is sent anyway
BOT_WAIT_ROUTE = 2.0			# units (20 m): a waiting bot this far from the middle of its area, outside it, gets a normal MoveTo there
BOT_WAIT_ROUTE_TIMEOUT = 60000	# ms such a bot gets to reach its area before it's sent again
BOT_BOARD_ENTER_RANGE = 1.8		# units (18 m) from a helicopter's centre a bot walking to it gets its Enter order
BOT_BOARD_ENTERING = 3			# bots at most with an Enter order for one helicopter at once
BOT_BOARD_SIDE = 1.0			# units (10 m) to the side of a helicopter's centre where bots walk before they get in
BOT_BOARD_CLEAR = 1000			# ms after the last bot on its way into a helicopter was called off before that helicopter is deleted
BOT_BOARD_REWALK = 5000			# ms after its walk order a called bot still outside BOT_BOARD_ENTER_RANGE gets that order again
BOT_BOARD_FAR = 3.0				# units (30 m): a bot this far from a helicopter's centre only gets its walk order again if it
BOT_BOARD_FAR_REWALK = 30000	# hasn't got BOT_BOARD_FAR_STEP nearer in this many ms
BOT_BOARD_FAR_STEP = 2.0		# units (20 m)
BOT_BOARD_FAR_TIMEOUT = 150000	# BOT_BOARD_TIMEOUT for a bot called from that far
BOT_PAD_WAIT_SIDE = 1.8			# units (18 m) beside its shuttle on its pad: the middle of the area a shuttle team's bots wait in
BOT_PAD_WAIT_SIZE = 0.8			# units (8 m) each way round that middle
BOT_PAD_POINT = 0.4				# units (4 m): a shuttle this near its pad's own spot stands on it; one back from a trip lands short of it
BOT_BOARD_CALL_RANGE = 1.9		# units (19 m): a shuttle whose team waits beside its pad only calls bots this near their spot beside it
BOT_SQUAD_SEATS = { "Chinook" : 15, "Mi-38" : 11 }	# passenger seats per shuttle helicopter, until its own are counted on its pad
BOT_SQUAD_SPARE = 1				# a waiting squad is full at its shuttle's passenger seats less this
BOT_WALK_SQUAD = 7				# bots in a squad that walks in
BOT_SHUTTLES = { 1 : "Chinook", 2 : "Mi-38" }	# team id -> its AI shuttle's helicopter, on maps with a helicopter terminal at its base
BOT_SHUTTLE_HEADING = 180.0		# degrees: a bought helicopter faces this + its terminal's SpawnOrientation, and so does the shuttle
BOT_SHUTTLE_DROP_HOT = 10.0		# units (100 m): each trip's drop spot is this far from where the Hot Zone's middle will be when the
								# shuttle gets there, on the team's own side of it
BOT_SHUTTLE_DROP_SPREAD = 3.0	# units (30 m): the drop spot is moved up to this far at random
BOT_SHUTTLE_SPEED = 1.3			# units a second (13 m/s): a shuttle's average speed from its pad to its drop
BOT_SHUTTLE_DROP_NEAR = 10.0	# units (100 m): passengers jump this close to the drop spot, slower than
BOT_SHUTTLE_DROP_SPEED = 0.5	# units a second (5 m/s), and at least
BOT_SHUTTLE_DROP_HEIGHT = 3.0	# units (30 m) up, so jumpers aren't hit at speed
BOT_SHUTTLE_LANDINGS = ( (-5.0, 1.0), (-3.5, 1.0), (-6.5, 1.0), (-5.0, -1.0), (-5.0, 3.0) )	# where its bots come down: units on from the drop spot, and to the right along the flight
BOT_SHUTTLE_FILL_TIME = 20000	# ms after the first passenger gets in before it takes off, if it isn't full first
BOT_SHUTTLE_WAIT_TIME = 20000	# ms after the fill time it waits at most for bots still walking to it
BOT_WAKE_TIME = 15000			# ms a human must have been about before any bot is given an order; orders given while bots sleep get lost
BOT_SHUTTLE_RESPAWN = 30000		# ms after a shuttle is lost or ended before a new one comes
BOT_SHUTTLE_PLAYER_RESPAWN = 60000	# the same after a player of the team stops flying a transport
BOT_SHUTTLE_BOX_MARGIN = 20.0	# units (200 m) the pilot's order box and the squads' reach past the pad, the base and the Zone's edge
BOT_SHUTTLE_CLIMB_LIMIT = 5.0	# units (50 m): a flight is blocked where the ground rises more than this within
BOT_SHUTTLE_CLIMB_DISTANCE = 10.0	# units (100 m) ahead of any point on it
BOT_SHUTTLE_PATH_STEP = 1.0		# units (10 m) between the ground heights checked along a flight
BOT_SHUTTLE_CORRIDOR = 2.0		# units (20 m): the same check on lines this far to each side
BOT_SHUTTLE_ROUTE_TRIES = 20		# drop spots tried in its usual part of the Zone, further round on that side, and anywhere in it: each
BOT_SHUTTLE_VIA_NEAR = 5.0		# units (50 m): a shuttle this near its waypoint is sent on to its spot
BOT_PAD_CLEAR = 3.0				# units (30 m) round its pad that must be free of vehicles before a shuttle lands or a new one is made
BOT_PAD_HOLD = 20.0				# units (200 m) from the pad a shuttle circles until then
BOT_PAD_ABANDONED = 60000		# ms after which an empty vehicle there is removed, if no player is within
BOT_PAD_PLAYER = 10.0			# units (100 m) of the pad
# The bot attack helicopter: now and then one flies passes over the Hot Zone, from the pad of a team whose shuttle is away
BOT_GUNSHIPS = { 1 : "AH64-MR", 2 : "Mi-24" }	# team id -> its attack helicopter, on maps where the team has a shuttle; {} = none
BOT_GUNSHIP_FIRST = ( 300000, 600000 )	# ms from the bots' arrival to the first visit, at random between these
BOT_GUNSHIP_AGAIN = ( 480000, 720000 )	# ms from the end of a visit to the next
BOT_GUNSHIP_STAY = 120000		# ms it flies passes
BOT_GUNSHIP_LIFE = 600000		# ms after which it is removed wherever it is
BOT_GUNSHIP_TAKEOFF = 40000		# ms it has to leave the pad, or it is removed
BOT_GUNSHIP_STUCK = 20000		# ms in which it must have moved 10 m once in the air, or it is removed
BOT_GUNSHIP_PASS = 20.0			# units (200 m): a pass ends this far beyond the Hot Zone's middle
BOT_GUNSHIP_NEAR = 6.0			# units (60 m) from a pass's end it gets its next one
BOT_GUNSHIP_ORDER_TIME = 45000	# ms after which it gets its next pass anyway
BOT_GUNSHIP_AWAY = 15.0			# units (150 m): how far from the pad the shuttle must be when it takes off, and it is on its way home when removed
BOT_GUNSHIP_CLEAR = 12.0		# units (120 m): it steers clear of a helicopter it would come this near to in the next
BOT_GUNSHIP_AHEAD = 20			# seconds
BOT_GUNSHIP_SPEED = 1.7			# units a second (17 m/s): how fast it flies
BOT_GUNSHIP_GUNS = {			# the gunner's gun: its item, its place in the hull (units: right, up, back), degrees its mount is tilted back, degrees it turns to each side, up and down, its power
	"AH64-MR" : ("CANNON_0", (0.0, 0.04, -0.33), 0.0, 85, 10, 64, 165.0),
	"Mi-24" : ("CANNON_1", (0.0, 0.12, -0.61), 5.0, 70, 8, 90, 102.0),
}
BOT_GUN_HURTS = 10.0			# a gun is used on a vehicle if its power is this much above the armour
BOT_GUNSHIP_RANGE = 20.0		# units (200 m) it shoots at enemies on foot, and at vehicles enemy players drive
BOT_GUNSHIP_LOOK_TIME = 500		# ms between looks for another target, the armoured car's too
BOT_GUNSHIP_FIRE_TIME = 120		# ms between rounds
BOT_GUNSHIP_TARGET_TIME = 4000	# ms on one target before it tries another, if there is one; the armoured car's too
BOT_GUNSHIP_SCATTER = 1.4		# degrees its aim is off by at random, up to this far up, down and to each side
BOT_GUNSHIP_LEAD = 0.1			# seconds of its own flight the aim allows for
# The bot armoured cars: the teams take turns to send one into the Zone, one per team at a time, along the points in KingOfTheHillRoads.py
BOT_CARS = { 1 : ( "Centauro", "luchs" ), 2 : ( "BTR-90", "BTR-70" ), 3 : ( "BTR-90", ) }	# team id -> its cars, one at random each time
BOT_CAR_MAPS = {				# (map, team id) -> the ones it has there instead
	("Siberia_allpass", 1) : ( "BTR-90", ),
	("Siberia_bone_03", 1) : ( "BTR-90", ),
	("siberia_cyl_snow", 1) : ( "Centauro", ),
	("Siberia_RiverDelta", 1) : ( "luchs", ),
}
BOT_CAR_FIRST = ( 180000, 300000 )	# ms from the bots' arrival to the first car, at random between these
BOT_CAR_AGAIN = ( 180000, 300000 )	# ms from the end of one car to the next
# An enemy player at the controls of an armoured vehicle for BOT_CAR_ANSWER brings a team's car at once, one whose main gun
# hurts that vehicle: if none of the team's own does, BOT_CAR_HEAVY.
BOT_CAR_ARMOUR = 150.0			# armour (fResistanceSide) from which a vehicle counts as armoured: the Fennek and up, tanks too
BOT_CAR_ANSWER = 30000			# ms
BOT_CAR_REST = 120000			# ms after a team lost its car before it answers again
BOT_CAR_DRIVER = 30000			# its driver's health
BOT_CAR_HEAVY = "Centauro"
BOT_CAR_NO_HEAVY = (				# (map, team id) without it
	("Siberia_RiverDelta", 1), ("Siberia_RiverDelta", 2), ("Siberia_allpass", 2),
	("Siberia_allpass", 1), ("Siberia_Conquest_CoastArea02", 2),
)
BOT_CAR_NEXT = 2.5				# units (25 m) from a point it gets its next one, or once past it within
BOT_CAR_PAST = 6.0				# units (60 m)
BOT_CAR_THERE = 2.0				# units (20 m) from its last point it has arrived
BOT_CAR_AWAY = 10.0				# units (100 m) from there it is sent back
BOT_CAR_ORDER_AGAIN = 20000		# ms on the throttle without covering 10 m after which it gets its order again
BOT_CAR_STUCK = 60000			# ms of that after which it is given up: it goes once no player is within BOT_CAR_UNSEEN
BOT_CAR_WAIT = 240000			# ms on the brake after which it is given up too
BOT_CAR_UNSEEN = 30.0			# units (300 m)
BOT_CAR_GUNS = {				# units its guns are above its position, degrees they turn up, then its machine gun and its main gun, each:
								# ms between rounds, power, units a second its shell flies (0: hits at once)
	"Centauro" : ( 0.0, 20, ( 120, 83.0, 0 ), ( 6000, 710.0, 74.0 ) ),
	"luchs" : ( 0.1, 45, ( 160, 105.0, 0 ), ( 380, 265.0, 0 ) ),
	"BTR-90" : ( 0.2, 37, ( 120, 83.0, 0 ), ( 500, 290.0, 0 ) ),
	"BTR-70" : ( 0.2, 40, ( 120, 83.0, 0 ), ( 300, 165.0, 0 ) ),
}
BOT_CAR_LEAD = 0.1				# seconds ahead of a vehicle it aims
BOT_CAR_RANGE = 20.0			# units (200 m) it shoots at enemies on foot, and at vehicles enemy players drive
BOT_CAR_BLIND = 20000			# ms it leaves a target alone that its fire didn't hurt
# Bots in the machine gun seats of vehicles: the script aims and fires for them
BOT_GUNNER_RANGE = 20.0			# units (200 m) they shoot at enemies on foot, and at vehicles enemy players drive
BOT_GUNNER_SCATTER = 0.5		# degrees their aim is off by at random, up to this far up, down and to each side
BOT_GUNNER_FIRST = 1000			# ms before the first shot at a new target
BOT_GUNNER_BURST = 500			# ms they fire,
BOT_GUNNER_PAUSE = 1000			# ms they then wait
BOT_GUNNER_LEAD = 0.161			# seconds of the vehicle's own way the aim allows for
BOT_GUNNER_WEAPONS = {			# power, ms between presses
	"light" : ( 83.0, 120 ),
	"medium" : ( 105.0, 170 ),
	"heavy" : ( 165.0, 350 ),
}
BOT_GUNNER_GUNS = {				# a vehicle's game name -> its guns: weapon, place in the hull (units: right, up, back), middle of its arc (degrees clockwise from the bow), degrees it turns to each side of that, up and down
	"AGF Wolf/LIV Serval" : {"CANNON_1" : ("light", (0.061, 0.165, -0.079), 0, 55, 30, 10)},
	"PCV Jeep MG" : {"CANNON_0" : ("light", (-0.004, 0.173, 0.023), 0, 45, 45, 25)},
	"Fuchs TPz 1 A7" : {"CANNON_1" : ("light", (0.065, 0.254, -0.186), 0, 180, 45, 10)},
	"M998 HMMWV" : {"CANNON_0" : ("light", (0.002, 0.213, -0.003), 0, 180, 45, 25)},
	"ATF 2 Dingo 1" : {"CANNON_0" : ("light", (0.02, 0.29, 0.035), 0, 180, 45, 15)},
	"VBL MILAN" : {"CANNON_0" : ("light", (0.013, 0.099, 0.168), 0, 155, 45, 18)},
	"K1Sh1 Infauna" : {"CANNON_0" : ("heavy", (-0.012, 0.214, 0.073), 180, 149, 35, 9)},
	"Mungo ESK" : {"CANNON_0" : ("light", (-0.077, 0.22, -0.013), -90, 60, 30, 25), "CANNON_1" : ("light", (0.084, 0.216, 0.0), 90, 60, 30, 25), "CANNON_2" : ("light", (-0.091, 0.221, 0.114), -90, 60, 30, 25), "CANNON_3" : ("light", (0.07, 0.217, 0.13), 90, 60, 30, 25)},
	"DPV - Desert Patrol Vehicle" : {"CANNON_0" : ("light", (-0.012, 0.215, 0.094), 0, 66, 45, 15), "CANNON_1" : ("medium", (0.034, 0.15, 0.0), 0, 66, 30, 5)},
	"Eagle III" : {"CANNON_0" : ("light", (-0.015, 0.23, 0.102), 0, 180, 35, 10)},
	"Vityaz DT-10P" : {"CANNON_0" : ("light", (0.103, 0.282, -0.226), 0, 180, 45, 8)},
	"Mark V" : {"CANNON_1" : ("medium", (-0.257, 0.368, 0.14), -90, 75, 60, 30), "CANNON_2" : ("medium", (0.254, 0.372, 0.138), 90, 75, 60, 30)},
	"Riverine Assault Craft (RAC)" : {"CANNON_0" : ("medium", (-0.003, 0.254, -0.427), 0, 135, 45, 15), "CANNON_1" : ("light", (-0.144, 0.237, 0.006), -90, 80, 35, 10), "CANNON_2" : ("light", (0.139, 0.24, 0.007), 90, 80, 35, 25)},
	"Ridged Inflatable Boat (RIB)" : {"CANNON_0" : ("medium", (-0.003, 0.195, -0.318), 0, 80, 35, 15), "CANNON_1" : ("light", (-0.002, 0.167, 0.326), 180, 75, 35, 15)},
	"Special Operations Craft-Riverine (SOC-R)" : {"CANNON_0" : ("medium", (0.144, 0.186, -0.298), 90, 80, 35, 25), "CANNON_1" : ("medium", (-0.144, 0.185, -0.299), -90, 80, 35, 25), "CANNON_4" : ("light", (0.001, 0.2, 0.186), 180, 85, 35, 20)},
	"Very Slender Vessel (VSV)" : {"CANNON_0" : ("medium", (-0.119, 0.177, 0.274), -90, 75, 35, 25), "CANNON_1" : ("medium", (0.112, 0.18, 0.274), 90, 75, 35, 25)},
	"Combat Boat 90 AA" : {"CANNON_2" : ("medium", (0.174, 0.357, -0.083), 90, 80, 60, 25), "CANNON_3" : ("medium", (-0.18, 0.353, -0.084), -90, 80, 60, 25)},
	"Combat Boat 90" : {"CANNON_1" : ("medium", (0.174, 0.357, -0.083), 90, 80, 60, 25), "CANNON_2" : ("medium", (-0.18, 0.353, -0.084), -90, 80, 60, 25)},
	"IPS-18 Tir class" : {"CANNON_1" : ("heavy", (-0.003, 0.306, 0.417), 180, 160, 35, 5)},
	"Gyurza Class" : {"CANNON_2" : ("heavy", (0.0, 0.206, 0.269), 180, 135, 60, 12)},
}
# The bots' boats, on maps with "boats" in MAPS: one a team, one way; it goes once its bots are ashore
BOT_BOAT = "cb90h"				# the Combat Boat 90
BOT_BOAT_SEATS = 7				# bots it brings: its passenger seats (the two gun seats stay free for players)
BOT_BOAT_FILL_TIME = 40000		# ms after the team's first missing bot a boat leaves with fewer
BOT_BOAT_FIRST_ORDER = 2000		# ms from a boat's making to its driver's first order
BOT_BOAT_NEXT = 6.0				# units (60 m) from a point it gets its next one
BOT_BOAT_THERE = 10.0			# units (100 m) from its last point it has landed once it stands
BOT_BOAT_STOPPED = 3000			# ms without covering BOT_BOAT_MOVED before it stands
BOT_BOAT_MOVED = 0.3			# units (3 m)
BOT_BOAT_EMPTY = 10000			# ms after its last bot got out before it goes, if no player is in it
BOT_BOAT_LATE = 180000			# ms after which a boat that hasn't landed is given up
BOT_BOAT_AGAIN = 30000			# ms after a lost boat before the next one
BOT_EQUIPMENT = "Minimal"		# the bots' basic kit (Soldier/CharacterTemplates.xml): knife and M1911; they also get a random rifle and armour, and maybe a launcher
BOT_PILOT_ARMOUR = "BodyArmor"	# shuttle pilots wear heavy armour
BOT_RIFLES = ( "G36", "M4A1", "M4Carbine", "SopModM4", "G3A3", "HK53", "AK47", "AK74", "AK74SU", "A-91", "Type95",
	"Famas", "aug", "Galil", "L85A1", "FN_F2000", "AK5D" )		# item definitions (Weapons/Rifles): one each
BOT_ARMOUR = ( "BodyArmorL", "BodyArmorM", "BodyArmor" )		# light, medium, heavy (Items): one each
BOT_LAUNCHER_CHANCE = 0.2		# chance a fighting bot also gets one of these launchers (Weapons/Launchers), each time it spawns:
BOT_LAUNCHERS = ( "INF_RPG7_Launcher", "INF_RPG18_Launcher", "INF_AT4CS_Launcher", "INF_Pzf3_Launcher", "INF_LAW80_Launcher" )
								# RPG-7, RPG-18, AT4, Panzerfaust 3, LAW 80; unguided only, as bots never lock on
BOT_STINGER_CHANCE = 1.0 / 12	# chance a fighting bot gets a Stinger instead (never both), each time it spawns
BOT_STINGER = "INF_Stinger_Launcher"	# its rocket file carries the payload's damage, or bots never fire it
BOT_STINGER_LOCK = 30.0			# units (300 m): how near an aircraft flown by an enemy player must be for a bot holding a Stinger to lock on to it
BOT_STINGER_LOCK_TIME = 2000	# ms it must have been in view for that, no hill in between
BOT_STINGER_FLARE = 10.0		# units (100 m): a flare this near the aircraft breaks the lock
BOT_STINGER_FLARE_TIME = 3000	# ms each flare does that for
BOT_STINGER_AGAIN = 2000		# ms from a bot's missile until it gets its next one, to reload
BOT_SNIPER_CHANCE = 0.09		# chance a fighting bot is a sniper for that life (about 1 per team of 11), each time it spawns
BOT_SNIPER_TYPE = "KingOfTheHill_Sniper"	# the snipers' and Stinger bots' AI file (Bots/Bot_<type>.xml): Bot_KingOfTheHill.xml that sees further
BOT_SNIPER_RIFLES = ( "SVD", "PSG1", "SSG3000", "SV98", "walther_2000" )	# a sniper gets one of these instead of a BOT_RIFLES one, and a BOT_STINGER
BOT_TYPE = "KingOfTheHill"		# the bots' AI file (Bots/Bot_<BOT_TYPE>.xml): the game's "Soldier" without the slow patrol walk
BOT_PILOT_TYPE = "KingOfTheHillPilot"	# the pilots' AI file: the same, but they don't attack from a vehicle, so they keep flying their orders

# Player squads ("fireteam" in the code)
FIRETEAM_SIZE = 3				# bots a player can lead, 7 at most
FIRETEAM_CALL_RANGE = 5.0		# units (50 m): how near a bot must be to be called
FIRETEAM_LOST_RANGE = 30.0		# units (300 m): a bot further than this from its leader
FIRETEAM_LOST_TIME = 10000		# ms for this long is let go
FIRETEAM_FIGHT_RANGE = 20.0		# units (200 m): a squad's bot only shoots while an enemy is this near
FIRETEAM_CLEAR_RANGE = 10.0		# units (100 m) from a helicopter about to be removed with its leader in it
FIRETEAM_HALT = 0.1				# units (1 m) in a second: a car slower than this has stopped
FIRETEAM_HOLD_RANGE = 1.5		# units (15 m): a bot holding its position goes back from further than this
FIRETEAM_HOLD_BACK = 0.6		# units (6 m): how near it goes
FIRETEAM_HOLD_TIME = 10000		# ms between move orders
FIRETEAM_LOOK_STEP = 0.7		# units (7 m): how far it steps back to come forward the way its player looked
FIRETEAM_LOOK_NEAR = 0.3		# units (3 m) from that point
FIRETEAM_LOOK_TIME = 4000		# ms at most
FIRETEAM_WAKE_TIME = (1000, 10000)	# ms after "open fire" or a kill, from and to: a bot that doesn't shoot is told that it sees its target
FIRETEAM_WAKE_RANGE = 8.0		# units (80 m)
FIRETEAM_WAKE_SHOT = 2000		# ms without a shot after that: it starts over
FIRETEAM_WAKE_AGAIN = 4000		# ms until it is told again
BOT_LOOK_TIME = 1500			# ms a bot that starts an attack looks for its enemy before it walks closer
BOT_RELOAD_TIME = 6000		# ms after its last shot a bot may still be reloading
# gestures: (group key - 0x40) << 8 | (gesture key - 0x40)
FIRETEAM_FOLLOW = (0x0f06, 0x0d0a, 0x0906, 0x0106)		# Offensive, Follow me!; Military, Join me!; AI Commands, Follow me; AI, Follow me
FIRETEAM_LET_GO = 0x0d03								# Military, Continue!
FIRETEAM_HOLD = (0x0408, 0x0908)						# Defensive, Hold Position!; AI Commands, Hold Position!
FIRETEAM_CEASE_FIRE = (0x0d18, 0x0918, 0x0118)			# Military; AI Commands; AI
FIRETEAM_OPEN_FIRE = (0x0d19, 0x090f, 0x010f)			# Military; AI Commands; AI

# Settings a server owner can change in SETTINGS_FILE (section [KingOfTheHill]), read by the server at each
# round start; a missing file, key or bad value leaves the value above.
SETTINGS_FILE = "$0/bin/Config/kingofthehill.ini"
SETTINGS = (					# key, the setting it changes, its type, lowest and highest value (None: no limit)
	( "bot_team_size", "BOT_TEAM_SIZE", int, 0, None ),
	( "zone_cash", "ZONE_CASH", int, 0, None ),
	( "hot_zone_cash", "HOT_ZONE_CASH", int, 0, None ),
	( "bot_launcher_chance", "BOT_LAUNCHER_CHANCE", float, 0.0, 1.0 ),
	( "bot_stinger_chance", "BOT_STINGER_CHANCE", float, 0.0, 1.0 ),
	( "bot_sniper_chance", "BOT_SNIPER_CHANCE", float, 0.0, 1.0 ),
	( "drill", "DRILL_ENABLED", int, 0, 1 ),
	( "squad_size", "FIRETEAM_SIZE", int, 1, 7 ),
	( "build_piece_limit", "BUILD_PIECE_LIMIT", int, 0, None ),
	( "build_structure_limit", "BUILD_STRUCTURE_LIMIT", int, 0, None ),
	( "build_emplacement_limit", "BUILD_EMPLACEMENT_LIMIT", int, 0, None ),
)
SETTINGS_DEFAULTS = {}			# the values above, kept by the first LoadSettings

def LoadSettings() :
	# sets the SETTINGS from SETTINGS_FILE, each back to its default where the file, its key or a good value
	# is missing; returns lines for the log
	import os, ConfigParser, default
	values = globals()
	if not SETTINGS_DEFAULTS :
		for key, name, kind, low, high in SETTINGS :
			SETTINGS_DEFAULTS[name] = values[name]
	lines = []
	found = {}
	path = default.CreatePathName(SETTINGS_FILE)
	if os.path.exists(path) :
		parser = ConfigParser.RawConfigParser()
		try :
			parser.read(path)
			if parser.has_section("KingOfTheHill") :
				found = dict(parser.items("KingOfTheHill"))
			else :
				lines.append("%s has no [KingOfTheHill] section" % SETTINGS_FILE)
		except ConfigParser.Error, e :
			lines.append("can't read %s: %s" % (SETTINGS_FILE, str(e).replace("\n", " ")))
	for key, name, kind, low, high in SETTINGS :
		value = SETTINGS_DEFAULTS[name]
		if found.has_key(key) :
			try :
				v = kind(found[key].strip())
				if v < low or (high is not None and v > high) :
					raise ValueError
				value = v
			except ValueError :
				lines.append("%s = %s in %s is not valid; using %s" % (key, found[key], SETTINGS_FILE, value))
		values[name] = value
	lines.append("settings: " + ", ".join([ "%s %s" % (key, values[name]) for key, name, kind, low, high in SETTINGS ]))
	return lines

#
# Spawns are set in each map's XML, Content/Data/Xml/MapDescriptions/<map>.xml:
#   <gamemode name="King Of The Hill"> <spawngroup name="..." team="1"/> ... </gamemode>
#
# Per-map Zone, keyed by the map's resource name:
#   "zone" : (x, z) of the Zone centre; maps not listed use the middle of the game area
#   "radius" : the Zone's radius in units; default ZONE_RADIUS
#   "drop" : { team id : compass bearing } the side of the Zone a team's shuttle drops on (0 north, 90 east);
#            a team not listed drops on the side nearest its pad
#   "flight" : { team id : (x, z) } a waypoint the team's shuttle always flies by, to and from the Zone
#   "walkin" : { team id : [ (x, z), ... ] } points a bot of the team walking in from its base goes by first
#   "spawn" : { team id : (heading in degrees, [ (x, z), ... ]) } the team's own spawn points, for players and bots,
#            for a map with no spawn group in a good place
#   "botspawn" : { team id : [ (x, z), ... ] } open ground where the team's bots are made at its base
#   "padside" : { team id : (first, later) } compass bearings of the side of its shuttle the team's bots wait on:
#            first on the pad's own spot, later back from a trip
#   "boats" : { team id : [ (x, z), ... ] } a team whose bots come by boat, not by helicopter: where the boat
#            is made, then the points it drives by, the last one at its beach, where its "walkin" points start
#   "sea" : ground lower than this (units) is under deep water: bots drown there, so they get no spots across it
#   "name" : the map's display name, from its XML
#
MAPS = {
	# "Siberia_Example" : { "zone" : (199417.0, 293443.0), "name" : "Example" },
	"Siberia_RiverDelta" : { "zone" : (188538.0, 295659.0), "radius" : 67.0, "padside" : { 1 : (10.0, 15.0) }, "name" : "River Delta" },	# River Delta
	"Siberia_Conquest_CoastArea02" : { "zone" : (528732.0, 137056.0), "radius" : 42.0, "drop" : { 2 : 45.0 }, "walkin" : { 3 : [ (528724.0, 137027.0) ] }, "padside" : { 2 : (100.0, 80.0) }, "name" : "Fastlane" },	# Fastlane
	"Siberia_CarpathianMountains" : { "zone" : (24968.0, 48082.0), "radius" : 50.0, "padside" : { 2 : (10.0, 355.0) }, "padwait" : { 1 : (25023.7, 47946.1) }, "name" : "Carpathian Mountains" },	# Carpathian Mountains
	"Siberia_Winterspring" : { "zone" : (17583.0, 49231.0), "radius" : 51.0, "flight" : { 2 : (17696.0, 49228.0) }, "botspawn" : { 3 : [ (17640.2, 49317.1), (17642.2, 49318.6), (17653.7, 49309.6) ] }, "padside" : { 1 : (145.0, 125.0), 2 : (280.0, 355.0) }, "name" : "Winterspring" },	# Winterspring
	"siberia_cyl_power" : { "zone" : (146376.0, 200616.0), "radius" : 36.0, "botspawn" : { 3 : [ (146305.5, 200638.3), (146307.5, 200636.8), (146306.0, 200630.8) ] }, "home" : { 1 : (146346.0, 200790.0) }, "padside" : { 2 : (280.0, 225.0) }, "padwait" : { 1 : (146365.9, 200767.9) }, "name" : "Power" },	# Power
	"Siberia_bone_03" : { "zone" : (207268.0, 274631.0), "radius" : 64.0, "flight" : { 1 : (207303.4, 274691.0) }, "botspawn" : { 3 : [ (207261.5, 274707.3), (207261.0, 274709.8), (207256.5, 274708.3) ] }, "padside" : { 1 : (190.0, 225.0), 2 : (100.0, 150.0) }, "name" : "K-Town" },	# K-Town
	"siberia_cyl_snow" : { "zone" : (32495.0, 49359.0), "radius" : 43.0, "botspawn" : { 3 : [ (32434.6, 49386.1), (32432.1, 49390.1), (32430.1, 49377.1) ] }, "padside" : { 2 : (50.0, 125.0) }, "home" : { 1 : (32510.0, 49264.0) }, "padwait" : { 1 : (32473.7, 49265.2) }, "name" : "Snow" },	# Snow
	"Siberia_al-shedin" : { "zone" : (181836.0, 282819.0), "radius" : 30.0, "flight" : { 1 : (181858.0, 282811.0) }, "padside" : { 1 : (145.0, 80.0), 2 : (145.0, 20.0) }, "name" : "Al-Shedin" },	# Al-Shedin
	"Siberia_allpass" : { "zone" : (11248.0, 11552.0), "radius" : 40.0, "spawn" : { 3 : (180.0, [ (11240.0, 11460.0), (11243.0, 11462.0), (11246.0, 11461.0), (11250.0, 11461.0), (11253.0, 11462.0), (11256.0, 11460.0) ]) }, "walkin" : { 3 : [ (11248.0, 11480.0), (11248.0, 11515.0) ] }, "name" : "Allpass" },	# Allpass
	"Siberia_deadisland" : { "zone" : (100246.0, 276543.0), "radius" : 30.0, "sea" : 39.87, "botspawn" : { 3 : [ (100192.0, 276493.0), (100194.5, 276495.5), (100196.5, 276497.5) ] }, "boats" : { 1 : [ (100352.0, 276605.0), (100304.0, 276592.0), (100255.0, 276578.0) ], 2 : [ (100114.0, 276595.0), (100205.0, 276539.0) ] }, "walkin" : { 1 : [ (100244.5, 276578.0), (100246.5, 276574.0) ], 2 : [ (100205.0, 276530.0), (100217.5, 276531.5) ], 3 : [ (100211.0, 276510.0), (100221.0, 276517.0) ] }, "name" : "Dead Island" },	# Dead Island
}


#
# Commander marker kinds (T_TARGET type), not settings: each kind's label is fixed in TargetManager.xml
#
ZONE_MARKER_KIND = 1			# "Zone"
HOT_ZONE_MARKER_KIND = 10		# "Hot Zone"; the HUD takes the Hot Zone from its team's marker when it has one
DRILL_MARKER_KIND = 12			# Waypoint_Engineer, restyled as "Drill"
BASE_MARKER_KIND = 11			# Waypoint_Medic, restyled as "Base"


#
# The HUD gets the Zone state through two fields Server.py only uses at round end:
#   each team's winner_loser = its count in the Zone (1 per player, 2 in the Hot Zone), 0 to 255
#   the game state's winnerteam = leader team id * 32 + seconds into the tick + 1 (team 0 for no
#   leader, and 0 before the first update), so HOLD_TIME must stay under 32 s
# winner_loser is a signed byte, so it's read back modulo 256.
#

def ContributionToField(contribution) :
	return min(contribution, 255)


def ContributionFromField(value) :
	return value % 256


def PackLeaderState(leadertid, holdvalue) :
	return leadertid * 32 + holdvalue


def UnpackLeaderState(value) :
	# (leader team id, hold value); team 0 for no leader
	return value // 32, value % 32


#
# A bot in a player's squad carries two fields of its game main that only human players use: teamchange_time =
# its player's game main, 0 for none, and respawntimer_seconds = the most bots a squad can have * 4096 + its place in the squad * 512 + 256 if the
# squad holds fire + 128 if it holds its position + the bot's health.
#

def PackSquadState(place, holdfire, hold, health) :
	return (FIRETEAM_SIZE * 8 + place) * 512 + (holdfire and 256 or 0) + (hold and 128 or 0) + max(0, min(int(health), 100))


def UnpackSquadState(value) :
	# (place, holding fire, holding position, health, the most bots a squad can have)
	return value // 512 % 8, value // 256 % 2, value // 128 % 2, value % 128, value // 4096 or FIRETEAM_SIZE


def GroundPoint(x, z) :
	# a point just above the ground (0.3 units, 3 m)
	return Common.Vector3(x, sgp.HeightAt(x, z) + 0.3, z)


def MapFromName(name) :
	# the resource name of the map with this display name, or "" if it isn't in MAPS
	for mapname, setup in MAPS.items() :
		if setup.get("name") == name :
			return mapname
	return ""


def ZoneCentre(mapname = "") :
	# the Zone centre at ground height (per map, or the middle of the game area)
	setup = MAPS.get(mapname, {})
	if setup.has_key("zone") :
		return GroundPoint(*setup["zone"])
	return Common.MapBase()


def ZoneRadius(mapname = "") :
	# the Zone's radius (per map, or ZONE_RADIUS)
	return MAPS.get(mapname, {}).get("radius", ZONE_RADIUS)


def TeamSpawnPoints(mapname, tid) :
	# the team's own spawn points on this map (MAPS "spawn") as (position, heading in degrees), or []
	heading, spots = MAPS.get(mapname, {}).get("spawn", {}).get(tid, (0.0, []))
	return [ (GroundPoint(x, z), heading) for x, z in spots ]


def BotSpawnSpots(mapname, tid) :
	# open-ground spots where the team's bots are made at its base on this map, or []
	return MAPS.get(mapname, {}).get("botspawn", {}).get(tid, [])


def BoatRoute(mapname, tid) :
	# where the team's boat is made and the points it drives by on this map (MAPS "boats"), or []
	return MAPS.get(mapname, {}).get("boats", {}).get(tid, [])


def SeaLevel(mapname) :
	# ground lower than this is under deep water (MAPS "sea"), or None on a map where that doesn't matter
	return MAPS.get(mapname, {}).get("sea")


def WalkInPoints(mapname, tid) :
	# the points a bot of the team walking in from its base goes by on this map, in order
	return MAPS.get(mapname, {}).get("walkin", {}).get(tid, [])


def ShuttleWaypoint(mapname, tid) :
	# (x, z) the team's shuttle flies by to and from the Zone on this map, or None
	return MAPS.get(mapname, {}).get("flight", {}).get(tid)


def HomeWaypoint(mapname, tid) :
	# the same on its way home to its pad (MAPS "home", else "flight")
	return MAPS.get(mapname, {}).get("home", {}).get(tid) or ShuttleWaypoint(mapname, tid)


def PadWaitSpot(mapname, tid) :
	# (x, z) the middle of the area the team's bots wait in beside its pad (MAPS "padwait"), or None to work it out
	return MAPS.get(mapname, {}).get("padwait", {}).get(tid)


def ShuttleDropBearing(mapname, tid) :
	# the compass bearing of the side of the Zone the team's shuttle drops on, or None for the side nearest its pad
	return MAPS.get(mapname, {}).get("drop", {}).get(tid)


def PadSide(mapname, tid) :
	# (first, later): the bearings of the side of its shuttle the team's bots wait on, or None for the side
	# nearer its base
	return MAPS.get(mapname, {}).get("padside", {}).get(tid)


def HotZoneCentre(zonecentre, zoneradius, roundstarttime, gametime) :
	# Where the Hot Zone is: it starts in the middle and every HOT_ZONE_MOVE_TIME glides to a new random
	# spot. The spots are seeded with the round start time, so the server and every client work out the
	# same path without sending anything.
	if not HOT_ZONE_MOVE_TIME :
		return zonecentre

	elapsed = max(0, gametime - roundstarttime)
	leg = int(elapsed // HOT_ZONE_MOVE_TIME)
	f = float(elapsed % HOT_ZONE_MOVE_TIME) / HOT_ZONE_MOVE_TIME

	ax, az = HotZoneSpot(zonecentre, zoneradius, roundstarttime, leg)
	bx, bz = HotZoneSpot(zonecentre, zoneradius, roundstarttime, leg + 1)
	return GroundPoint(ax + (bx - ax) * f, az + (bz - az) * f)


def HotZoneSpot(zonecentre, zoneradius, roundstarttime, n) :
	# spot n of the path as (x, z); spot 0 is the middle. Every spot, and the line between two, keeps the
	# whole Hot Zone inside the Zone.
	if n == 0 :
		return zonecentre.x, zonecentre.z

	# a spot only changes every HOT_ZONE_MOVE_TIME, so keep the last few rather than seed a generator every tick
	key = (zonecentre.x, zonecentre.z, zoneradius, roundstarttime, n)
	if hotzonespots.has_key(key) :
		return hotzonespots[key]

	rnd = random.Random(long(roundstarttime) * 1000 + n)
	r = (zoneradius - HOT_ZONE_RADIUS) * math.sqrt(rnd.random())	# sqrt: spread evenly over the area
	a = 2.0 * math.pi * rnd.random()
	if len(hotzonespots) >= 8 :
		hotzonespots.clear()
	spot = hotzonespots[key] = (zonecentre.x + r * math.sin(a), zonecentre.z + r * math.cos(a))
	return spot

hotzonespots = {}		# (centre x, centre z, radius, round start, n) -> spot n, for HotZoneSpot


def RingPoint(centre, radius, i, count) :
	# point i of count spread round a circle, at ground height
	angle = math.radians(i * 360.0 / count)
	return GroundPoint(centre.x + radius * math.sin(angle), centre.z + radius * math.cos(angle))


def LivingSoldierPosition(gm) :
	# a game main's living soldier's position, from its SGP object; None if it has none (test with "is None")
	so = gm and gm.soldierunit and not gm.spectator and not GameUnitSoldier.IsDead(gm.soldierunit) and Property.CAccess(gm.soldierunit)
	obj = so and so.SGPObjectPropertyID and Property.CAccess(so.SGPObjectPropertyID)
	if not obj :
		return None
	return obj.Position


def DrillStatusText(state, tools, ready) :
	# a drill's state (0 idle, 1 running, 2 resting), seconds of tools and seconds until it's ready, as the
	# HUD shows it
	if state == 1 :
		return "running, %s left" % Clock(tools)
	if state == 2 :
		if tools :
			return "resting, ready in %s (%s)" % (Clock(ready), DrillLoads(tools))
		return "resting, ready in %s" % Clock(ready)
	if tools :
		return "%s, ready to start" % DrillLoads(tools)
	return "no tools"


def Clock(seconds) :
	# "2:45"
	seconds = max(0, int(seconds))
	return "%d:%02d" % (seconds // 60, seconds % 60)


def DrillLoads(tools) :
	# stored tools as truck loads, e.g. "2 of 3 loads"
	return "%d of %d loads" % (int(tools / float(DRILL_TRUCK_LOAD) + 0.5), DRILL_MAX_RUN // DRILL_TRUCK_LOAD)


def InZone(position, centre, radius) :
	# whether a position is in the sphere
	dx, dy, dz = position.x - centre.x, position.y - centre.y, position.z - centre.z
	return dx * dx + dy * dy + dz * dz <= radius * radius
