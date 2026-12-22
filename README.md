# King Of The Hill for Söldner: Secret Wars

![King Of The Hill](preview.png)

Three teams fight over the Zone in the middle of the map.

- Every 30 seconds the team with the most players in the Zone scores a point. A tie scores nobody.
- Players in the wandering Hot Zone count double.
- Everyone in the Zone earns $100 per tick ($200 in the Hot Zone). Cash carries over between rounds and maps.
- First team to 50 points wins.
- Bots fill each team up to 11 fighters. They go for the Hot Zone, enemy players and drills. Some carry an anti-tank launcher or a Stinger, and about one per team is a sniper who sees further.
- Blue and Red get AI helicopter shuttles that fly bots to the Zone.
- Players can build sandbags, tank traps, dugouts, a watchtower, a ramp and TOW/Stinger stands.
- Each team can build one drill in the Zone. Fill it with tools from a toolkit truck (M977 HEMMT or Fuchs), up to 3 loads, then start it: while it runs it pulls the Hot Zone towards it, and enemy bots attack it. A truck reloads at your base.

## Install

Download [`KingOfTheHill.pak`](KingOfTheHill.pak). The server and every player need it.

1. Copy `KingOfTheHill.pak` into the `mods` folder next to `Bin` (create it if it's missing).
2. Add `-uncertified -mods:KingOfTheHill.pak` to the client's and the server's command lines. To do so, create or copy a desktop shortcut, right-click it, choose **Properties** and add the parameters to **Target**, after the closing `"` of the `.exe` path:

```
SoeldnerSecretWars.exe -user:Client -uncertified -mods:KingOfTheHill.pak
SoeldnerSecretWarsServer.exe -uncertified -mods:KingOfTheHill.pak
```

3. In the server's `Bin\Config\server.ini`, set `gamemode = King Of The Hill` and a supported map:

| Map | `gamemap` |
|---|---|
| Al-Shedin | `Siberia_al-shedin` |
| Allpass | `Siberia_allpass` |
| Bone Mountain | `Siberia_Bonemountain` |
| Carpathian Mountains | `Siberia_CarpathianMountains` |
| Fastlane | `Siberia_Conquest_CoastArea02` |
| K-Town | `Siberia_bone_03` |
| Power | `siberia_cyl_power` |
| River Delta | `Siberia_RiverDelta` |
| Snow | `siberia_cyl_snow` |
| Winterspring | `Siberia_Winterspring` |

Allpass is by team HARDCORE (hCORE_mitsai and hCORE_MM), included with their permission.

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
```

- `bot_team_size`: fighters per team that bots fill up to; 0 for no bots. More bots means more load on the server.
- `zone_cash`, `hot_zone_cash`: money per Zone tick for each player in the Zone or Hot Zone.
- `bot_launcher_chance`, `bot_stinger_chance`, `bot_sniper_chance`: chance (0 to 1) that a bot spawns with an anti-tank launcher, a Stinger, or as a sniper.
- `drill`: 0 turns drills off.

Points to win are the capture limit, 50 by default. The web admin can change it, but it goes back to 50 when the server restarts.

## Controls

- `]` opens the build menu. Pick a piece to see it see-through where you look, then press **U** to buy it or **Esc** to cancel.
- In the build menu, **Start drill** starts your team's drill when you're within 15 m of it. **Undo** removes your last piece and refunds it.
- In a helicopter, `]` drops the bots riding with you. Land a transport at your base to pick bots up.

## Changes outside King Of The Hill

While the pak is loaded, these apply in every game mode:

- Most cash rewards are cut to about 30%.
- TOW and Stinger stands pay cash when destroyed.
- The commander's "Scuba needed" marker becomes the Hot Zone marker, and "Engineer needed" the drill marker.
- Completed commander orders no longer pay cash.
- Bots carrying an RPG-7, RPG-18, AT4, Panzerfaust 3 or LAW 80 now attack armoured vehicles with it, and bots carrying a Stinger fire it at helicopters.

The mod replaces whole game files (`Common.py`, `Server.py`, `MileStone.py`, `soundinfos.xml` and others). It won't work alongside another mod that replaces the same files.
