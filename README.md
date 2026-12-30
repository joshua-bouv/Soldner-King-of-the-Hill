# King Of The Hill for Söldner: Secret Wars

![King Of The Hill](preview.png)

Three teams fight over the Zone in the middle of the map.

- Every 30 seconds the team with the most players in the Zone scores a point. A tie scores nobody.
- Players in the wandering Hot Zone count double. It drifts towards the side of the team with the fewest points.
- Your own base is marked on the compass and with a "Base" label.
- Everyone in the Zone earns $100 per tick ($200 in the Hot Zone). Cash carries over between rounds and maps.
- A round lasts 50 minutes; the team with the most points wins.
- Transport pilots and truck drivers earn $50 for each teammate, player or bot, they drop in the Zone, and $50 more if that teammate is still alive 30 seconds later. Both are doubled for teammates dropped in the Hot Zone.
- Players can take waiting bots to the Zone in a transport helicopter or plane, or in a big truck: M977 HEMMT, Fuchs, Ural-6301 or GAZ-66. Park it at your base and they get in.
- Bots fill each team up to 11 fighters. They go for the Hot Zone, enemy players and drills. Some carry an anti-tank launcher or a Stinger, and about one per team is a sniper with a Stinger. Bots with a Stinger see further and lock on to aircraft flown by enemy players within 300 m, after 2 seconds in clear view. Flares break the lock. The pilot gets the missile warning when one is fired.
- Blue and Red get AI helicopter shuttles that fly bots to the Zone. A team's shuttle stays away while one of its players flies a transport, and comes back 60 seconds after they stop. A shuttle circles while a vehicle stands on its pad. An empty one is removed after a minute if no player is within 100 m.
- The teams take turns to send an AI armoured car into the Zone, one every 3 to 5 minutes and one per team at a time (not on Winterspring or Dead Island). It shoots enemies within 200 m: players and bots on foot, and vehicles, helicopters and planes that players drive, if its guns can hurt them. It stays until it's destroyed. Players can't ride in it.
- When a player has driven an armoured vehicle for 30 seconds, each enemy team without an armoured car sends one at once, with a gun that can hurt that vehicle. On some maps a team has none that can hurt a tank. A team that lost its car waits 2 minutes before it answers again.
- Now and then an AI attack helicopter, Blue's AH-64 or Red's Mi-24, flies passes over the Hot Zone for about 2 minutes. It shoots the same targets.
- On Dead Island there are no AI helicopters: Blue and Red bots come ashore in Combat Boat 90s, seven at a time. Players can take the free gun seats at the base and ride along.
- Any player can lead up to 3 of their team's bots (`squad_size`) with the gesture menu (see Controls). They follow you, also into vehicles (not big trucks), and shoot enemies within 200 m. When you die, or get more than 300 m away, they go back to the team.
- Players can build sandbags, tank traps, dugouts, a watchtower, a ramp and TOW/Stinger stands.
- Each team can build one drill in the Zone. Fill it with tools from a toolkit truck (M977 HEMMT or Fuchs), up to 3 loads, then start it: while it runs it pulls the Hot Zone towards it, and enemy bots attack it. A truck reloads at your base.

## Install

[Watch the install guide video](https://www.moddb.com/mods/sldner-king-of-the-hill/videos/install-guide#imagebox), or follow these steps.

Download [`KingOfTheHill.pak`](KingOfTheHill.pak). The server and every player need it.

1. Copy `KingOfTheHill.pak` into `game\mods` in your Söldner folder. Create the `mods` folder if it's missing.
2. Make a shortcut to the `.exe` in `game\Bin`: `SoeldnerSecretWars.exe` to play, `SoeldnerSecretWarsServer.exe` for a server.
3. Right-click the shortcut, choose **Properties** and add this to the end of **Target**, after a space (and outside the quotes, if there are any):

```
-uncertified -mods:KingOfTheHill.pak
```

4. **Optional, only if you're running a server:** in `game\Bin\Config\server.ini`, set `gamemode = King Of The Hill` and a supported map:

| Map | `gamemap` |
|---|---|
| Al-Shedin | `Siberia_al-shedin` |
| Allpass | `Siberia_allpass` |
| Carpathian Mountains | `Siberia_CarpathianMountains` |
| Dead Island | `Siberia_deadisland` |
| Fastlane | `Siberia_Conquest_CoastArea02` |
| K-Town | `Siberia_bone_03` |
| Power | `siberia_cyl_power` |
| River Delta | `Siberia_RiverDelta` |
| Snow | `siberia_cyl_snow` |
| Winterspring | `Siberia_Winterspring` |

Allpass is by team HARDCORE (hCORE_mitsai and hCORE_MM), included with their permission.

The zip also has an optional launcher by schranzkopp ([CC BY-NC 4.0](https://creativecommons.org/licenses/by-nc/4.0/)), in `Optional launcher`. With it you can skip steps 2 and 3: pick the mod and start the game. It needs Python 3; see its README.

Players' cash is saved in `Bin\Config\koth_cash.txt` on the server. To reset everyone's cash, delete that file while the server is stopped.

## Server settings

To change these, copy [`kingofthehill.ini`](kingofthehill.ini) into the server's `Bin\Config` folder and edit it. It holds the defaults. Only the server needs it. Leave out any line to keep its default. Changes apply from the next round.

```ini
[KingOfTheHill]
bot_team_size = 11
zone_cash = 100
hot_zone_cash = 200
bot_launcher_chance = 0.2
bot_stinger_chance = 0.0833
bot_sniper_chance = 0.09
drill = 1
squad_size = 3
build_piece_limit = 50
build_structure_limit = 6
build_emplacement_limit = 4
```

- `bot_team_size`: fighters per team that bots fill up to; 0 for no bots. More bots means more load on the server.
- `zone_cash`, `hot_zone_cash`: money per Zone tick for each player in the Zone or Hot Zone.
- `bot_launcher_chance`, `bot_stinger_chance`, `bot_sniper_chance`: chance (0 to 1) that a bot spawns with an anti-tank launcher, a Stinger, or as a sniper, who also carries a Stinger.
- `drill`: 0 turns drills off.
- `squad_size`: bots a player can lead, 1 to 7.
- `build_piece_limit`, `build_structure_limit`, `build_emplacement_limit`: how many each player can have standing at once of sandbags and tank traps, of dugouts, watchtowers and ramps, and of TOW and Stinger stands.

Put the mod's version in the server's name, for example `Soldner King Of The Hill v1.17`. Players with another version then see it in red in the server browser, and are asked before they join online.

A round lasts 50 minutes and has no points limit. The web admin can change the time limit and set a capture limit, but both go back when the server restarts.

## Controls

- `]` opens the build menu. Pick a piece to see it see-through where you look, then press **U** to buy it or **Esc** to cancel. **R** turns it; hold **R** to keep turning.
- While placing a piece, `]` switches a grid on or off. On the grid, pieces line up with each other and **R** turns them in 45° steps.
- Pieces stand on the floor you're on, so you can build upstairs and on roofs. TOW and Stinger stands only go on the ground.
- In the build menu, **Start drill** starts your team's drill when you're within 15 m of it. **Undo** removes your last piece and refunds it.
- In a transport helicopter or plane (C-130, An-72 or Y-7H), or a big truck, `]` drops the bots riding with you. From a moving truck they get out once you stop. Land or park at your base to pick bots up.
- Gesture menu, **Follow me!** (V, O, F) or **Join me!** (V, M, J): the nearest free bot within 50 m joins your squad. One bot each time, up to 3 (`squad_size`).
- Your squad is listed on the right of the screen: its orders, and each bot's distance or vehicle and health.
- Gesture menu, **AI Commands** (V, I): **Follow me!** (F), **Hold Position!** (H), **Cease Fire!** (X) and **Open fire!** (O).
- **Hold Position!** (also V, D, H): your squad stays where it is, facing the way you look, and stays in a vehicle when you get out. **Follow me!** calls it back.
- **Cease Fire!** (also V, M, X) and **Open fire!** (also V, M, Y) stop and start their shooting. **Continue!** (V, M, C) lets your squad go.
- Bots in the machine gun seats of land vehicles and boats shoot at enemies within 200 m. Unlock your vehicle (L) and your squad takes the gun seats. Tanks, helicopters, grenade launchers and missiles are left out.

## Changes outside King Of The Hill

While the pak is loaded, these apply in every game mode:

- Most cash rewards are cut to about 30%.
- TOW and Stinger stands pay cash when destroyed.
- The commander's "Scuba needed" marker becomes the Hot Zone marker, "Engineer needed" the drill marker, and "Medic needed" the base marker.
- Completed commander orders no longer pay cash.
- The home screen shows the mod's version, and the server browser marks King Of The Hill servers with another version.
- The gesture menu has an extra group, "AI Commands". Its orders only work in King Of The Hill.
- Bots carrying an RPG-7, RPG-18, AT4, Panzerfaust 3 or LAW 80 now attack armoured vehicles with it, and bots carrying a Stinger fire it at helicopters.

The mod replaces whole game files (`Common.py`, `Server.py`, `MileStone.py`, `soundinfos.xml` and others). It won't work alongside another mod that replaces the same files.
