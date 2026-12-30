###############################################################################
#
# Toggle handling
#
# \author   \pat
#
###############################################################################

import sys
import o2ds
import gui
import menusystem, Common, Net, default, console
import MsgSys as GDB
import Property
import GameUnitSoldier

def toggleWindowState( wnd ):
    if wnd.Visible():
        wnd.Hide()
    else:
        wnd.Show()

hudOff = False

def IsKingOfTheHill():
    # True while an online King Of The Hill game is running
    if not Net.IsOnline() or not Common.gamestatepid:
        return False
    gs = Property.CAccess( Common.gamestatepid )
    return gs and gs.gamemodename == "GMKingOfTheHill"

def InVehicle():
    # whether the local player's soldier is in a vehicle (for King Of The Hill's "]")
    try:
        gm = Property.CAccess( GameUnitSoldier.GetLocalGameMain() )
        return bool( gm and gm.soldierunit and GameUnitSoldier.CurrentVehicle( gm.soldierunit ) )
    except:
        return False

def ToggleHandler( key, state ):
    """
    Simple toggle handler
        \param key name of toggle as specified in Data\XML\OVL\toggles.xml
        \param state if true, key is down, else key up event
    """
    try:
        # King Of The Hill: "]" opens the build menu, or in a vehicle drops the bots riding with you,
        # or while placing a piece switches the grid.
        # Escape disables the menu, so it's enabled when shown.
        if key == "dlg.configure.scenario" and IsKingOfTheHill():
            if state:
                if InVehicle():
                    console.Exec( "!rcon drop" )
                    return
                if menusystem.kothbuildmenu.preview.pid:
                    menusystem.kothbuildmenu.preview.SetGrid( not menusystem.kothbuildmenu.preview.grid )
                    return
                wnd = o2ds.I2DWindow( "dlg.koth.build" )
                if wnd.Visible():
                    wnd.Hide()
                else:
                    wnd.Enable()
                    wnd.Show()
            return

        # Default handling - these windows have toggle type "down" and simple
        # toggle on/off every time the axis is activated
        if key in ( "gameTime", "particleinfo", "SO_HUD", "channelstealer", "dlg.dress.bot", "dlg.configure.squad", "dlg.configure.scenario" ):
            if state:
                toggleWindowState( o2ds.I2DWindow( key ) )
            return

        # Client list has toggle type "down|up", so we just switch on/off
        # on each event
        # In single player mode, this calls the current campaign menu
        if key == Common.scoretablename:
            if Net.IsOnline():
                # Online: Just toggle...
                if state :
                    o2ds.I2DWindow( key ).Show()
                else :
                    o2ds.I2DWindow( key ).Hide()
            else:
                configpid = GDB.GetPropertyID( GDB.GetFolderID( "\\Config" ), "Config" )
                config = Property.CAccess( configpid )
                if config.bFlipMouseButton:      
                    # Single player does it on the way down ;)
                    if state:
                        wnd = o2ds.I2DWindow( "campaign" )
                        wnd.SetUniText( "tab" )         # Hacky notification that we aren't in main menu structure
                        wnd.Show()
                        wnd.Enable()                
            return

        # Vote is only relevant in MP
        if key == "dlg.vote.ordinary":
            if Net.IsOnline() and state:
                toggleWindowState( o2ds.I2DWindow( key ) )
            return

        # These only want to be opened if they aren't already
        if key in ( "teamchatInput", "consoleInput" ):
            wnd = o2ds.I2DWindow( "consoleInputParent" )
            if key == "teamchatInput":
                o2ds.I2DWindow("consoleInput").SetWindowLong( console.TeamChat )
            else:
                o2ds.I2DWindow("consoleInput").SetWindowLong( console.GlobalChat )

            if state and not wnd.Visible():
                wnd.Enable()
                wnd.Show()
            return

        # UCS toggle
##        if key.lower() == 'ucs' and state:
##            menusystem.Display( "ucs" )
##            return

        huds = ( "HUD_Health",      #F9
                 "HUD_Armor",       #F8
                 "HUD_MiniMap",     #F3
                 "HUD_Weapon",      #F7
                 "HUD_Primary",     #F5
                 "HUD_Secondary"    #F6
                 )

        # HUD stuff
        global hudOff
        if key.lower() == 'hud_all':
            hudOff = not hudOff
            for hud in huds:
                if hudOff:
                    o2ds.I2DWindow( hud ).Hide()
                else:
                    o2ds.I2DWindow( hud ).Show()
            return
            
        if key in huds:
            toggleWindowState( o2ds.I2DWindow( key ) )
            return
    except:
        default.LOG( "Exception in toggle.py:ToggleHandler: " + str( sys.exc_info()[0] ) )
