###############################################################################
##
## King Of The Hill build menu, opened with "]" (toggles.py). Each button sends
## "!rcon build <piece>" to the server, which checks the cost and limits and
## builds in front of the player; "Undo" sends "!rcon undo".
##
###############################################################################
import o2ds
import console
import Sound
import GameUnitSoldier
import shared
import KingOfTheHillZone
from ui import FrameWindowBase

# the buttons ("dlg.koth.build.<piece>") and labels; prices come from the item files
PIECES = ( ( "wall", "Wall" ), ( "straight", "Straight" ), ( "round", "Round" ), ( "corner", "Corner" ),
           ( "tanktrap", "Concrete tank trap" ), ( "hedgehog", "Steel hedgehog" ),
           ( "dugout_long", "Dugout (long)" ), ( "dugout_square", "Dugout (square)" ),
           ( "watchtower", "Watchtower" ), ( "ramp", "Ramp" ),
           ( "tow", "TOW stand" ), ( "stinger", "Stinger stand" ), ( "drill", "Drill" ) )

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
        # the store's purchase sound
        Sound.Play2D( "TerminalBuy" )
        console.Exec( "!rcon build %s" % piece )
        self.Hide()

    def onStartDrill( self ):
        # the server checks you're at your team's drill
        console.Exec( "!rcon drill" )
        self.Hide()

    def onUndo( self ):
        console.Exec( "!rcon undo" )
        self.Hide()

    def onClose( self ):
        self.Hide()
