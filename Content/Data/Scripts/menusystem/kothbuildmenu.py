###############################################################################
##
## King Of The Hill build menu, opened with "]" (toggles.py). A piece's button
## shows it see-through in front of the player (BuildPreview). U then sends
## "!rcon build <piece>" to the server, which checks the cost and limits and
## builds it there; Escape cancels. "Undo" sends "!rcon undo".
##
###############################################################################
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

class BuildPreview:
    # The picked piece, see-through where it would stand: a scene object only this player has. It
    # follows the player and turns with the view until U buys it or something cancels it.

    def __init__( self ):
        self.pid = 0            # the scene object, 0 for no preview
        self.piece = None
        self.keys = None
        self.keydown = True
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
        HideDisable( self.hint )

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
        heading, rotation = KingOfTheHillZone.BuildRotation( fx, fz )
        obj.Lock()
        if mesh:
            obj.flags = 2       # no collision
            obj.MeshID = mesh
            obj.LastMeshID = 0
            obj.Scale.set( 1, 1, 1 )
        obj.Position.x, obj.Position.y, obj.Position.z = x, sgp.HeightAt( x, z ), z
        obj.Rotation.set( *rotation )
        obj.opacity = PREVIEW_OPACITY
        obj.Unlock()
        return True

    def Tick( self, running ):
        # called every game tick; running: the round is on
        if not self.pid: return
        if not running or shared.TheMenu.Visible() or shared.TheMenu.keyboard_mouse_grabbed or not self.Place():
            self.Stop()
            return
        keydown = self.keys.GetState( PLACE_KEY ) != 0
        if keydown and not self.keydown and not o2ds.I2DWindow( "consoleInputParent" ).Visible():
            self.Stop()
            # the store's purchase sound
            Sound.Play2D( "TerminalBuy" )
            console.Exec( "!rcon build %s" % self.piece )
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
