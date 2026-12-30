###############################################################################
##
## King Of The Hill build menu, opened with "]" (toggles.py). A piece's button
## shows it see-through in front of the player (BuildPreview). R turns it, "]"
## snaps it to a grid. U then sends "!rcon build <piece> <turn>", and its grid
## square if it has one, to the server, which checks the cost and limits and
## builds it there; Escape cancels. "Undo" sends "!rcon undo".
##
###############################################################################
import math
import o2ds
import sgp
import console
import MsgSys
import Property
import WingsInput
import Sound
import GameUnitSoldier
import shared
import KingOfTheHillZone
from DI import T_SGP3DOBJECT
from default import LOG
from ui import FrameWindowBase, ShowEnable, HideDisable

# the buttons ("dlg.koth.build.<piece>") and labels; prices come from the item files
PIECES = ( ( "wall", "Wall" ), ( "straight", "Straight" ), ( "round", "Round" ), ( "corner", "Corner" ),
           ( "tanktrap", "Concrete tank trap" ), ( "hedgehog", "Steel hedgehog" ),
           ( "dugout_long", "Dugout (long)" ), ( "dugout_square", "Dugout (square)" ),
           ( "watchtower", "Watchtower" ), ( "ramp", "Ramp" ),
           ( "tow", "TOW stand" ), ( "stinger", "Stinger stand" ), ( "drill", "Drill" ) )

PREVIEW_OPACITY = 0.5
PLACE_KEY = 302                 # the "Place Goal Item" key's axis (Bin/Config/Default_Soldiers.xml), U by default
ROTATE_KEY = 403                # the "Reload" key's axis, R by default
ROTATE_HOLD = 6                 # ticks the key is held before it keeps turning
ROTATE_STEP = ( 15, 2 )         # degrees a step, and ticks between steps while held
ROTATE_STEP_GRID = ( 45, 6 )    # the same on the grid
GRID_MODEL = "koth_grid"        # a flat patch of the grid's lines, 4 x 4 squares
GRID_PATCH = 4.0 / KingOfTheHillZone.BUILD_GRID     # its size (units)
GRID_PATCHES = 1                # patches each way from the piece's own
GRID_LIFT = 0.004               # units above the ground
GRID_OPACITY = 0.5
HINT = "U: build     R: rotate     ]: grid %s     Esc: cancel"

class BuildPreview:
    # The picked piece, see-through where it would stand: a scene object only this player has. It
    # follows the player and turns with the view until U buys it or something cancels it.

    def __init__( self ):
        self.pid = 0            # the scene object, 0 for no preview
        self.piece = None
        self.keys = None
        self.keydown = True
        self.turn = 0           # degrees clockwise from the way the player looks; on the grid, from the map's own direction
        self.grid = False       # on the grid; kept for the next piece
        self.square = None      # its grid square
        self.lines = []         # the scene objects showing the grid's lines
        self.turnticks = 0      # ticks the rotate key has been down
        self.hint = None

    def Start( self, piece ):
        self.Stop()
        model = KingOfTheHillZone.BuildModel( piece )
        mesh = MsgSys.GetPropertyID( MsgSys.GetFolderID( "\\Scenegraph\\Data\\Mesh" ), model )
        if not mesh:
            LOG( "kothbuildmenu: no model '%s' for %s" % ( model, piece ) )
            return
        if self.hint is None:
            self.keys = WingsInput.CreateController( "Soldiers" )
            self.hint = o2ds.I2DWindow( "hud.kothbuildhint" )
            self.listener = o2ds.IWindowListener( self )
            self.hint.AddWindowListener( self.listener )
        self.piece = piece
        self.keydown = True     # a key already held doesn't count
        self.turnticks = -1     # -1: held since before the preview
        self.SetGrid( self.grid )
        self.pid = Property.Create( MsgSys.GetFolderID( "\\Scenegraph\\Scene" ), "KotHBuildPreview", T_SGP3DOBJECT )
        if self.Place( mesh ):
            ShowEnable( self.hint )
        else:
            self.Stop()

    def Stop( self ):
        if not self.pid: return
        if MsgSys.PropertyExists( self.pid ):
            Property.Delete( self.pid )
        self.pid = 0
        self.HideLines()
        HideDisable( self.hint )

    def SetGrid( self, grid ):
        # on the grid the piece faces the map direction nearest the way the player looks, and stays that way
        self.grid = grid
        self.turn = 0
        spot = grid and self.Soldier() and KingOfTheHillZone.BuildSpot( self.Soldier(), self.piece )
        if spot:
            self.turn = -int( round( math.degrees( math.atan2( spot[2], spot[3] ) ) / 90.0 ) ) * 90 % 360
        self.hint.SetUniText( HINT % ( grid and "on" or "off" ) )

    def HideLines( self ):
        for pid in self.lines:
            if MsgSys.PropertyExists( pid ):
                Property.Delete( pid )
        self.lines = []

    def ShowLines( self, x, z, floor ):
        # the grid's lines round (x, z), each patch lying along the ground or the floor
        height = KingOfTheHillZone.BuildHeight
        new = not self.lines
        mesh = new and MsgSys.GetPropertyID( MsgSys.GetFolderID( "\\Scenegraph\\Data\\Mesh" ), GRID_MODEL )
        if new and not mesh: return
        side = range( -GRID_PATCHES, GRID_PATCHES + 1 )
        half = GRID_PATCH / 2
        for i, ( px, pz ) in enumerate( [ ( x + a * GRID_PATCH, z + b * GRID_PATCH ) for a in side for b in side ] ):
            if new:
                self.lines.append( Property.Create( MsgSys.GetFolderID( "\\Scenegraph\\Scene" ), "KotHBuildGrid%d" % i, T_SGP3DOBJECT ) )
            obj = Property.CAccess( self.lines[i] )
            if not obj: continue
            west, east = height( px - half, pz, floor ), height( px + half, pz, floor )
            north, south = height( px, pz - half, floor ), height( px, pz + half, floor )
            # the ground's normal, and the turn from straight up to it
            nx, nz = ( west - east ) / GRID_PATCH, ( north - south ) / GRID_PATCH
            size = math.sqrt( nx * nx + 1 + nz * nz )
            nx, ny, nz = nx / size, 1 / size, nz / size
            size = math.sqrt( nz * nz + nx * nx + ( 1 + ny ) * ( 1 + ny ) )
            obj.Lock()
            if new:
                obj.flags = 2       # no collision
                obj.MeshID = mesh
                obj.LastMeshID = 0
                obj.Scale.set( 1, 1, 1 )
            obj.Position.x, obj.Position.y, obj.Position.z = px, ( west + east + north + south ) / 4 + GRID_LIFT, pz
            obj.Rotation.set( nz / size, 0, -nx / size, ( 1 + ny ) / size )
            obj.opacity = GRID_OPACITY
            obj.Unlock()

    def Soldier( self ):
        # the player's own soldier, alive and on foot, or 0
        gm = Property.CAccess( GameUnitSoldier.GetLocalGameMain() )
        soldierpid = gm and gm.soldierunit
        if not soldierpid or GameUnitSoldier.IsDead( soldierpid ) or GameUnitSoldier.CurrentVehicle( soldierpid ): return 0
        return soldierpid

    def Place( self, mesh = 0 ):
        # moves the object to where the server would build the piece now; mesh only the first time
        soldierpid = self.Soldier()
        spot = soldierpid and KingOfTheHillZone.BuildSpot( soldierpid, self.piece )
        obj = Property.CAccess( self.pid )
        if not spot or not obj: return False
        x, z, fx, fz = spot
        floor = KingOfTheHillZone.BuildFloor( soldierpid )
        self.square = None
        if self.grid:
            self.square = KingOfTheHillZone.BuildSquare( x, z )
            x, z = [ v / float( KingOfTheHillZone.BUILD_GRID ) for v in self.square ]
            fx, fz = 0.0, 1.0
            self.ShowLines( x, z, floor )
        else:
            self.HideLines()
        heading, rotation = KingOfTheHillZone.BuildRotation( fx, fz, self.turn )
        obj.Lock()
        if mesh:
            obj.flags = 2       # no collision
            obj.MeshID = mesh
            obj.LastMeshID = 0
            obj.Scale.set( 1, 1, 1 )
        obj.Position.x, obj.Position.y, obj.Position.z = x, KingOfTheHillZone.BuildHeight( x, z, floor ), z
        obj.Rotation.set( *rotation )
        obj.opacity = PREVIEW_OPACITY
        obj.Unlock()
        return True

    def Turn( self, chatting ):
        # R turns the piece a step, and keeps turning it while held
        if self.keys.GetState( ROTATE_KEY ) == 0:
            self.turnticks = 0
        elif chatting:
            self.turnticks = -1
        elif self.turnticks >= 0:
            step, repeat = self.grid and ROTATE_STEP_GRID or ROTATE_STEP
            held = self.turnticks - ROTATE_HOLD
            if self.turnticks == 0 or held >= 0 and held % repeat == 0:
                self.turn = ( self.turn + step ) % 360
            self.turnticks += 1

    def Tick( self, running ):
        # called every game tick; running: the round is on
        if not self.pid: return
        chatting = o2ds.I2DWindow( "consoleInputParent" ).Visible()
        self.Turn( chatting )
        if not running or shared.TheMenu.Visible() or shared.TheMenu.keyboard_mouse_grabbed or not self.Place():
            self.Stop()
            return
        keydown = self.keys.GetState( PLACE_KEY ) != 0
        if keydown and not self.keydown and not chatting:
            self.Stop()
            # the store's purchase sound
            Sound.Play2D( "TerminalBuy" )
            command = "!rcon build %s %d" % ( self.piece, self.turn )
            if self.square:
                command += " %d %d" % self.square
            console.Exec( command )
        self.keydown = keydown

    # the hint window's events
    def OnShow( self, wnd ): pass
    def OnHide( self, wnd ): pass
    def OnEscapeKey( self, wnd ):
        self.Stop()
        return True

preview = BuildPreview()

class DlgKothBuild( FrameWindowBase ):

    def __init__( self, overlay, parent = None ):
        o2ds.LoadOverlayFromXML( overlay )
        FrameWindowBase.__init__( self, "dlg.koth.build", parent, True )  # close on escape

        self.m_btnUndo = self.listenTo( "dlg.koth.build.undo" )
        self.m_btnClose = self.listenTo( "dlg.koth.build.close" )
        self.m_btnStartDrill = self.listenTo( "dlg.koth.build.startdrill" )
        self.dispatchers = { self.m_btnUndo.ID : self.onUndo, self.m_btnClose.ID : self.onClose,
                             self.m_btnStartDrill.ID : self.onStartDrill }

        for piece, label in PIECES:
            button = self.listenTo( "dlg.koth.build." + piece )
            button.SetUniText( "%s   $%d" % ( label, KingOfTheHillZone.BuildPrice( piece ) ) )
            self.dispatchers[ button.ID ] = lambda piece = piece: self.onBuild( piece )

    def OnShow( self, wnd ):
        FrameWindowBase.OnShow( self, wnd )
        if wnd == self.ID:
            # a mouse cursor for the buttons, and the soldier stops moving
            shared.TheMenu.GrabKeyboardAndMouse()
            GameUnitSoldier.StopMovement( GameUnitSoldier.GetOwnSoldierID() )

    def OnHide( self, wnd ):
        FrameWindowBase.OnHide( self, wnd )
        if wnd == self.ID:
            shared.TheMenu.ReleaseKeyboardAndMouse()

    def onBuild( self, piece ):
        self.Hide()
        preview.Start( piece )

    def onStartDrill( self ):
        # the server checks you're at your team's drill
        console.Exec( "!rcon drill" )
        self.Hide()

    def onUndo( self ):
        console.Exec( "!rcon undo" )
        self.Hide()

    def onClose( self ):
        self.Hide()
