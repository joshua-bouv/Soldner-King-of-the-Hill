##############################################################################
##
## Main menu handling
##
## \author \pat
##
##############################################################################

import o2ds, Net, default, gui, GamePlay, GameUnitSoldier, console, Sound, Common, Property, Camera

import ui, shared, portal, Net

from ui import FrameWindowBase, MessageBox

import MsgSys as GDB
from rsc import GetString as _
from default import LOG, LOG_WARN

from terminalmenu   		import TerminalMenu
from options        		import OptionsMenu
from config         		import ConfigPlayerMenu
from single         		import SinglePlayerMenu
from player					import PlayerMenu
from multiplayer    		import PortalMenu
from lan            		import LANBrowseMenu
from mpoverview     		import MPOverviewMenu
from commander      		import CommanderTCRWindow
from logocamomenu   		import TeamLogoCamouflageMenu
from voteordinarymenu   	import DlgVoteOrdinary
from dressbotmenu       	import DlgDressBot
from configuresquadmenu     import DlgConfigureSquad
from configurescenariomenu  import DlgConfigureScenario
from kothbuildmenu          import DlgKothBuild
import KingOfTheHillVersion
from keyentry				import CDKeyDialog

import sys, os, string

##############################################################################
##
## Load portal DLL (needed for package infos + cdkeys)
##
##############################################################################
def LoadPortalDLL():
    # Disable portal if older version (Hacky, Tempy)
    # Older versions don't have pdb directory
    #shared.PortalPath   = portal.JWDGetPortalBaseDirectory()
    shared.PortalPath = default.CreatePathName("$0\\..\\Portal\\")
    shared.PortalDLL    = portal.CPortalDLL()

    print "Own package: '%s'" % Net.GetPackageName()

    shared.PackageInfo = portal.CJWDPackageInfo( Net.GetPackageName() )

    print "Portal path: %s" % shared.PortalPath            
#    if shared.PortalDLL.Init( shared.PortalPath ) or not os.path.exists( os.path.join( shared.PortalPath, "pdb" ) ):
    if shared.PortalDLL.Init( shared.PortalPath ) or not os.path.exists( shared.PortalPath ):
        print "Portal DLL not loaded. Disallowing portal features..."
        shared.ALLOW_PORTAL = False
    else:
        shared.PortalDLL.GetPackageInfo( shared.PackageInfo )
    
    if not shared.PackageInfo.Version:
        shared.PackageInfo.Version = "%d" % Net.ProtoVersion()
   

def Validate( s ):
    validated = [ x for x in s if x in string.hexdigits ]
    return 40 == len( validated )

##############################################################################
##
## Handle UCS stuff with out resorting to C++
##
##############################################################################
class UCSMenu( FrameWindowBase ):
    ##########################################################################
    ##
    ## Constructor
    ##
    ##########################################################################
    def __init__( self, parent ):
        FrameWindowBase.__init__( self, "sck1", parent, True )            
        self.hideParent = False
        self.disableParent = False

        self.playerName = self.listenTo( "ucs.PlayerName" )
        
        self.logoCamo = self.listenTo( "ucs.LogoCamo" )

        self.dispatchers = { self.logoCamo.ID : self.onLogoCamo }

        self.logoCamoWindow = TeamLogoCamouflageMenu( "OVL_LogoCamoSelect", self )

        self.map_mode_to_restore = -1;
        

    ##########################################################################
    ##
    ## Invoke
    ##
    ##########################################################################
    def Invoke( self ):
        self.hideParent = True
        self.disableParent = True
        ui.ShowEnable( self )

    ##########################################################################
    ##
    ## Handle "Logo + Camo" button
    ##
    ##########################################################################
    def onLogoCamo( self ):
        ui.ShowEnable( self.logoCamoWindow )

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnShow
    ##
    ##########################################################################
    def OnShow( self, wnd ):
        if wnd == self.ID:
            self.playerName.SetUniText( console.GetUserName() )
            if console.AreNameChangesAllowed():
                self.playerName.Enable()
            else:
                self.playerName.Disable()

        # Remember current map mode for later restoration.
        #self.map_mode_to_restore = GamePlay.GetMapMode()
        #LOG( "### main.py::UCSMenu::OnShow: remembering map mode %d." % self.map_mode_to_restore )

        # Hide map if necessary.
        #if self.map_mode_to_restore > 0 :
        #    LOG( "### main.py::UCSMenu::OnShow: setting map mode to 0." )

        GamePlay.SetMapMode( 0 , "Py::UCSMenu::OnShow" )

        #else :
        #    LOG( "### main.py::UCSMenu::OnShow: leaving map mode untouched." )

        #LOG( "###" )

        #GamePlay.HideMap()

        FrameWindowBase.OnShow( self, wnd )

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnHide
    ##
    ##########################################################################
    def OnHide( self, wnd ):
        if wnd == self.ID:
            if console.AreNameChangesAllowed():
                name = self.playerName.GetUniText()
                if name: console.SetUserName( name )

        FrameWindowBase.OnHide( self, wnd )            

        # if wnd == self.ID :
            # Restore former map mode if needed.
            #if self.map_mode_to_restore != -1 :
            #    LOG( "### main.py::UCSMenu::OnHide: restoring map mode %d." % self.map_mode_to_restore )
            #    GamePlay.SetMapMode( self.map_mode_to_restore )
            #else :
            #    LOG( "### main.py::UCSMenu::OnHide: no map mode is to be restored." )

            #LOG( "###" )
            #self.map_mode_to_restore = -1
            # GamePlay.ShowMap()

##############################################################################
##
## Credits window
##
##############################################################################
class CreditsPane( FrameWindowBase ):
    ##########################################################################
    ##
    ## Constructor
    ##
    ##########################################################################
    def __init__( self, overlay, parent ):
        o2ds.LoadOverlayFromXML( overlay )
        FrameWindowBase.__init__( self, "main.credits.top", parent, True )

        self.exit = self.listenTo( "main.credits.exit" )
        self.view = self.listenTo( "main.credits.view" )

        self.dispatchers = { self.exit.ID : self.onExit }

        # Get texts to show from window text...
        self.currentText = 0
        self.texts = [ _( x ) for x in self.view.GetUniText().split( '|' ) ]

        self.mainmusic = False
        self.map_mode_to_restore = -1

    ##########################################################################
    ##
    ## Handle "Exit" button
    ##
    ##########################################################################
    def onExit( self ):
        ui.HideDisable( self )

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnShow
    ##
    ##########################################################################
    def OnShow( self, wnd ):
        FrameWindowBase.OnShow( self, wnd )
        if wnd == self.ID:
            # Start with initial text...
            self.currentText = 0
            self.view.SetUniText( self.texts[ self.currentText ] )

            self.mainmusic = False
            if Common.IsMusicPlaying() :
                self.mainmusic = True
            Common.StopMusic(3.0)
            Common.PlayMusic("credits")

            # Remember current map mode for later restoration.
            #self.map_mode_to_restore = GamePlay.GetMapMode()
            #LOG( "### main.py::CreditsPane::OnShow(): remembering map mode %d." % self.map_mode_to_restore )

            # Hide map if needed.
            #if self.map_mode_to_restore > 0 :
            #    LOG( "### main.py::CreditsPane::OnShow(): setting map mode to 0." )

            GamePlay.SetMapMode( 0, "Py::CreditsPane::OnShow" )

            #else :
            #    LOG( "### main.py::CreditsPane::OnShow(): leaving map mode untouched." )

            #LOG( "###" )

            # GamePlay.HideMap()

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnHide
    ##
    ##########################################################################
    def OnHide( self, wnd ):
        FrameWindowBase.OnHide( self, wnd )
        if wnd == self.ID :
            Common.StopMusic(3.0)
            if self.mainmusic :
                Common.PlayMusic("loadertune")

            # Restore map mode if necessary.
            #if self.map_mode_to_restore != -1 :
            #    LOG( "### main.py::CreditsPane::OnHide(): restoring map mode %d." % self.map_mode_to_restore )
            #    GamePlay.SetMapMode( self.map_mode_to_restore )
            #else :
            #    LOG( "### main.py::CreditsPane::OnHide(): no map mode is to be restored." )

            #LOG( "###" )

            #self.map_mode_to_restore = -1;

            # GamePlay.ShowMap()

    ##########################################################################
    ##
    ## Handle window signal
    ##
    ##########################################################################
    def OnSignal( self, wnd, signal, param1, param2 ):
        if wnd == self.view.ID:
            if o2ds.NOTIFY_CHANGE == signal:
                # This signal was sent by our view; a text has scrolled by, so
                # get the new... (skip an empty texts)
                count = len( self.texts )
                while count:
                    count -= 1
                    self.currentText = ( self.currentText + 1 ) % len( self.texts )
                    if self.texts[ self.currentText ]:
                        self.view.SetUniText( self.texts[ self.currentText ] )
                        break


##############################################################################
##
## Handle main menu events
##
##############################################################################
class StartMenu( FrameWindowBase ):
    ##########################################################################
    ##
    ## Constructor
    ##
    ##########################################################################
    def __init__( self, overlay, parent  ):
        o2ds.LoadOverlayFromXML( overlay )
        FrameWindowBase.__init__( self, "main.start", parent )

        self.hideParent = False     # don't need to do this
        self.disableParent = False

        self.messageBox = MessageBox( "main.popup", self )
        self.messageBoxHandler  = None
        self.postCDKeyAction    = None

        self.singlePlayerButton = self.listenTo( "main.singlePlayer" )
        self.configButton       = self.listenTo( "main.playerConfig" )
        self.multiPlayerButton  = self.listenTo( "main.multiPlayer" )
        self.portalButton   = self.listenTo( "main.portal" )
        self.creditsButton  = self.listenTo( "main.credits" )
        self.optionsButton  = self.listenTo( "main.options" )
        self.exitButton     = self.listenTo( "main.exit" )
        self.teamOverview   = self.listenTo( "main.teamOverview" )
        self.disconnect     = self.listenTo( "main.Disconnect" )
        self.backToGame = self.listenTo( "main.backToGame" )
        self.wndVersion = o2ds.I2DWindow( "main.version" )

        self.dispatchers = {
        self.singlePlayerButton.ID : self.onSinglePlayer,
        self.multiPlayerButton.ID : self.onMultiPlayer,
        self.portalButton.ID : self.onPortal,
        self.configButton.ID : self.onPlayerConfig,
        self.exitButton.ID : self.onExit,
        self.creditsButton.ID : self.onCredits,
        self.optionsButton.ID : self.onOptions,
        self.teamOverview.ID : self.onTeamOverview,
        self.disconnect.ID : self.onDisconnect,
        self.backToGame.ID : self.onBackToGame }

        self.frame = o2ds.I2DWindow( "main.start.frame" )

        self.map_mode_to_restore = -1
           
        LOG("Has addon = %d" % Net.FireGameLogicEvent2(6,2))
        self.logicEventFired = Net.FireGameLogicEvent2(4,1)

        self.wndVersion.SetUniText( "King Of The Hill v" + KingOfTheHillVersion.VERSION + "   " + _( "Main.Version" ) % Net.ProtoVersion() )
            

    ##########################################################################
    ##
    ## Called after all siblings have been initialized
    ##
    ##########################################################################
    def PostOverlayLoadInit( self ):
        self.cdkeyPane = CDKeyDialog( "main.cdkey.popup", self )

    ##########################################################################
    ##
    ## Handle message box results
    ##
    ##########################################################################
    def OnMessageBoxResult( self, result ):
        try:
            if self.messageBoxHandler and ( result == MessageBox.Yes or result == MessageBox.Ok ):
                apply( self.messageBoxHandler )
            self.messageBoxHandler = None
        except:
            print "StartMenu::OnMessageBoxResult::ERROR"


    ##########################################################################
    ##
    ## Handle "Enter cd-key" results
    ##
    ##########################################################################
    def CDKeyHandler( self, validKeyEntered ):
        if self.postCDKeyAction and validKeyEntered:
            apply( self.postCDKeyAction )
            
    def CDAddonKeyHandler( self, validKeyEntered ):
        if self.postCDKeyAction and validKeyEntered:
            apply( self.postCDKeyAction )
    

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnShow
    ##
    ##########################################################################
    def OnShow( self, wnd ):
        if wnd == self.ID:

            self.configButton.Enable()

            # Remember map mode for later restoration.
            #self.map_mode_to_restore = GamePlay.GetMapMode()
            #LOG( "### main.py::StartMenu::OnShow(): remembering map mode %d." % self.map_mode_to_restore )

            # Hide map if visible.
            #if self.map_mode_to_restore > 0 :
            #    LOG( "### main.py::StartMenu::OnShow(): setting map mode 0." )
            
            GamePlay.SetMapMode( 0, "Py::StartMenu::OnShow" )
            
            #else :
            #    LOG( "### main.py::StartMenu::OnShow(): leaving map mode untouched." )

            #LOG( "###" )

            # GamePlay.HideMap()

            # Some basic button configuration
            if Net.IsOnline():
                gm = Property.CAccess(shared.gamemain)
                if not gm.soldierunit :
                    ui.ShowEnable( self.teamOverview )
                else :
                    ui.HideDisable( self.teamOverview )
                    
                ui.ShowEnable( self.disconnect )
                ui.ShowEnable( self.backToGame )

                ui.HideDisable( self.singlePlayerButton )
                ui.HideDisable( self.multiPlayerButton )
                ui.HideDisable( self.portalButton )
            else:
                ui.HideDisable( self.teamOverview )
                ui.HideDisable( self.disconnect )
                ui.HideDisable( self.backToGame )

                ui.ShowEnable( self.multiPlayerButton )
                ui.ShowEnable( self.portalButton )
                ui.ShowEnable( self.singlePlayerButton )

            # Exceptions prove the rule...
            configpid = GDB.GetPropertyID( GDB.GetFolderID( "\\Config" ), "Config" )
            config = Property.CAccess( configpid )

#
#       [MarkusO]: SinglePlayerButton should be clickable, even if singleplayermode is disabled
#

#            if not config.bFlipMouseButton :
            # disable SinglePlayerButton
#            if Net.AllowSinglePlayer() != 1 :      
#               self.singlePlayerButton.Disable()

            # disable LANBrowser in BetaVersion (enable in Demo & Master)
            if Net.GetBuildVersion() == 0 :
                self.multiPlayerButton.Disable()

            # UCS can't always be opened...
            self.checkUCS()

            # Adjust menu to bottom button (currently options)
            sl, st, sw, sh = self.frame.GetScreenDimension()
            cl, ct, cw, ch = self.frame.GetClientRect()
            l, t, w, h = self.optionsButton.GetScreenDimension()

            self.frame.SetScreenDimension( sl, st, cw, (t + h) - ct )
            self.parent.Layout()

            # Register ticker
            shared.RegisterTickerWindow( self )

        FrameWindowBase.OnShow( self, wnd )

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnHide
    ##
    ##########################################################################
    def OnHide( self, wnd ):
        if wnd == self.ID:
            shared.UnregisterTickerWindow( self )

        FrameWindowBase.OnHide( self, wnd )                    

        #if wnd == self.ID:
            # Restore former map mode.
            #if self.map_mode_to_restore != -1 :
            #    LOG( "### main.py::StartMenu::OnHide(): restoring map mode %d." % self.map_mode_to_restore )
            #    GamePlay.SetMapMode( self.map_mode_to_restore )
            #else :
            #    LOG( "### main.py::StartMenu::OnHide(): no map mode is to be restored." )

            #LOG( "###" )

            #self.map_mode_to_restore = -1;

            # GamePlay.ShowMap()

    ##########################################################################
    ##
    ## Ticker handler
    ##
    ##########################################################################
    def Tick( self, gametime ) :
        if self.Visible() and self.parent.Visible():
            self.checkUCS()

    ##########################################################################
    ##
    ## Check status of "Configure Player" button is valid
    ##
    ##########################################################################
    def checkUCS( self  ):
        if gui.IsSafeToOpenUCS() and not self.parent.mpoverview_open:
            self.configButton.Enable()
        else:
            self.configButton.Disable()
        
    def doDisconnect( self ):
        # fix up some stuff before we go...
        self.parent.mpoverview_open = False
        self.parent.oldCameraMode = ( -1, self.parent.oldCameraMode[ 1 ], self.parent.oldCameraMode[ 2 ], self.parent.oldCameraMode[ 3 ] )
        # do it
        Net.ClientDisconnect()
        # brute force...
        self.parent.Hide()
        self.parent.Display()
        
    def doCheckWindow( self, gameType, actualScreen) :
        self.postCDKeyAction = actualScreen
        self.cdkeyPane.parent = self
        # Normal game key
        self.cdkeyPane.SetCheckType(gameType)
        ui.ShowEnable( self.cdkeyPane )        

    ##########################################################################
    ##
    ## Handle "Single player" button
    ##
    ##########################################################################
    def onSinglePlayer( self ):
        Net.SetLanGame(0)
#        if Net.GetBuildVersion() <= 1:
        if False : # Don't check for key
            if not Validate( shared.PackageInfo.PrivateKey  ):
                self.doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onSinglePlayer)
                return
            if self.logicEventFired:
                if not Validate( shared.PackageInfo.AddOnKey1  ):
                    self.doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onSinglePlayer)
                    return
         
        configpid = GDB.GetPropertyID( GDB.GetFolderID( "\\Config" ), "Config" )
        config = Property.CAccess( configpid )
#        if Net.AllowSinglePlayer() != 1 and not config.bFlipMouseButton:      
        if Net.AllowSinglePlayer() != 1:      
            self.messageBoxHandler = None
            self.messageBox.Display( "|INFO|^1Single player mode disabled in this version!", MessageBox.OK )
        else:
            if Net.IsOnline():
                self.messageBoxHandler = self.doDisconnect
                self.messageBox.Display( _("Main.DisconnectBeforeSP"), MessageBox.YESNO )
            else:
                self.parent.clickedSinglePlayer = True
                self.parent.singlePlayer.Invoke()

    ##########################################################################
    ##
    ## Handle "Teams" button (MP only)
    ##
    ##########################################################################
    def onTeamOverview( self ):
        if not self.parent.mpoverview_open:
            self.parent.mpoverview_open = True
            self.parent.invokedMpoverview = True
        self.parent.Hide()

    ##########################################################################
    ##
    ## Handle "Disconnect" button (MP only)
    ##
    ##########################################################################
    def onDisconnect( self ):
        self.messageBoxHandler = self.doDisconnect
        self.messageBox.Display( _("Main.ReallyDisconnectMP"), MessageBox.YESNO )
        
    ##########################################################################
    ##
    ## Handle "LAN browser" button
    ##
    ##########################################################################
    def onMultiPlayer( self ):
        if Net.GetBuildInfo() == Net.buildInfoBetaClient:
            self.messageBoxHandler = None
            self.messageBox.Display( "|INFO|^1LAN browser disabled!", MessageBox.OK )
        else:
            #try:
            #    if Net.GetBuildVersion() == 1 and not Validate( shared.PackageInfo.PrivateKey  ):
            #        doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onMultiPlayer)
            #    if Net.GetBuildVersion() == 1 and not Validate( shared.PackageInfo.PrivateKey  ) and self.hadAddonFlag:
            #        doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onMultiPlayer)
                #else:
                #    ui.ShowEnable( self.parent.multiPlayer )
            #except: return
#            if Net.GetBuildVersion() <= 1:
            if not Validate( shared.PackageInfo.PrivateKey  ):
                self.doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onMultiPlayer)
                return
#             if self.logicEventFired:
            if False : # we don't need this anymore
                 if not Validate( shared.PackageInfo.AddOnKey1  ):
                     self.doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onMultiPlayer)
                     return
                    
            ui.ShowEnable( self.parent.multiPlayer )
            

    ##########################################################################
    ##
    ## Handle "Play online" button
    ##
    ##########################################################################
    def onPortal( self ):
        #try:
        Net.SetLanGame(0)
#        if Net.GetBuildVersion() <= 1:
        if False : # Don't check for key
            if not Validate( shared.PackageInfo.PrivateKey  ):
                self.doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onPortal)
                return
            if self.logicEventFired:
                if not Validate( shared.PackageInfo.AddOnKey1  ):
                    self.doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onPortal)
                    return
        ui.ShowEnable( self.parent.portal )
        

        #if Validate( shared.PackageInfo.PrivateKey  ):
        #        ui.ShowEnable( self.parent.portal )
        #    else:
        #self.postCDKeyAction = self.onPortal
        #        self.cdkeyPane.parent = self
        #        ui.ShowEnable( self.cdkeyPane )
        #except: return
        

    ##########################################################################
    ##
    ## Handle "Credits" button
    ##
    ##########################################################################
    def onCredits( self ):
        ui.ShowEnable( self.parent.credits )

    ##########################################################################
    ##
    ## Handle "options" button
    ##
    ##########################################################################
    def onOptions( self ):
#        if Net.GetBuildVersion() <= 1:
        if False : # Don't check for key
            if not Validate( shared.PackageInfo.PrivateKey  ):
                self.doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onOptions)
                return
            if self.logicEventFired:
                if not Validate( shared.PackageInfo.AddOnKey1  ):
                    self.doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onOptions)
                    return

        self.parent.options.parent = self
        ui.ShowEnable( self.parent.options )
                
    ##########################################################################
    ##
    ## Handle "Configure Player" button
    ##
    ##########################################################################
    def onPlayerConfig( self ):
        # Need to ensure we're the parent, single player menu might have changed it
        self.parent.sck.parent = self
        if gui.IsSafeToOpenUCS():
#            if Net.GetBuildVersion() <= 1:
            if False : # Don't check for key
                if not Validate( shared.PackageInfo.PrivateKey  ):
                    self.doCheckWindow(self.cdkeyPane.checkTypeSSW, self.onPlayerConfig)
                    return
                if self.logicEventFired:
                    if not Validate( shared.PackageInfo.AddOnKey1  ):
                        self.doCheckWindow(self.cdkeyPane.checkTypeSSW_Addon1, self.onPlayerConfig)
                        return
            
            self.parent.configPlayer.Invoke()

    ##########################################################################
    ##
    ## Handle "Exit" button -> Exit the game!
    ##
    ##########################################################################
    def onExit( self ):        
        self.messageBoxHandler = self.doExit
        self.messageBox.Display( _("Main.ReallyQuit"), MessageBox.YESNO )

    def doExit( self ):        
	console.Exec( "!quit" )

    ##########################################################################
    ##
    ## Handle "Back to game" button (MP only)
    ##
    ##########################################################################
    def onBackToGame( self ):
        self.parent.OnEscape()

##############################################################################
##
## Main menu framework class
## 
##############################################################################
class MainMenu( FrameWindowBase ):
    # Hacky way to ensure we're the only window visible :)
    overrideWindows = [ "game", "hud", "frame", Common.scoretablename ]

    ##########################################################################
    ##
    ## Constructz
    ##
    ##########################################################################
    def __init__( self ):
        FrameWindowBase.__init__( self, "main.frame" )

        self.main                   = StartMenu             ( "OVL_main_start"              , self )
        self.singlePlayer           = SinglePlayerMenu      ( "campaign.singlePlayerForm"   , self.main )  # doesn't load overlay
        self.configPlayer           = ConfigPlayerMenu      ( "main.start.configPlayer"     , self.main )  # doesn't load overlay
        self.presets                = PlayerMenu            ( "OVL_main_player"             , self.main )
        self.multiPlayer            = LANBrowseMenu         ( "OVL_main_multi"              , self.main )
        self.portal                 = PortalMenu            ( "OVL_main_portal"             , self.main )
        self.options                = OptionsMenu           ( "OVL_main_options"            , self.main )
        self.credits                = CreditsPane           ( "OVL_main_credits"            , self.main )
        self.sck                    = UCSMenu( self.main )
        self.m_dlgVoteOrdinary      = DlgVoteOrdinary       ( "OVL_vote_ordinary"       )
        self.m_dlgDressBot          = DlgDressBot           ( "OVL_dress_bot"           )
        self.m_dlgConfigureSquad    = DlgConfigureSquad     ( "OVL_configure_squad"     )
        self.m_dlgConfigureScenario = DlgConfigureScenario  ( "OVL_configure_scenario"  )
        # King Of The Hill build menu; a failure must not stop the other menus loading
        try:    self.m_dlgKothBuild = DlgKothBuild          ( "OVL_koth_build"          )
        except: LOG( "MainMenu: King Of The Hill build menu failed: %s" % str( sys.exc_info()[1] ) )
        self.chatConsole            = o2ds.I2DWindow        ( "consoleInputParent"	)
        self.msgbox_confirmsplit    = o2ds.I2DWindow        ( "cmmd.msgbox_confirmsplit" )

        self.main.PostOverlayLoadInit()

        self.mpoverview = MPOverviewMenu()
        self.listen( self.mpoverview )
        self.mpoverview_open = False
        self.invokedMpoverview = False

        # create instance
        self.cmdr_tcr	= CommanderTCRWindow()

        # Load portal dll and set package info
        LoadPortalDLL()

        self.scoreTable = o2ds.I2DWindow( Common.scoretablename )

        # We need to keep track of whether we've invoked the singleplayer
        # mode at least once this session
        self.clickedSinglePlayer = False

        # Load this here too...
        self.terminalMenu = TerminalMenu( "OVL_terminal" )

        self.cachedStates = {}

        self.ConnectionStatusHandler = None
        self.keyboard_mouse_grabbed = False
        self.game_prepared = False

        # self.map_mode_to_restore = -1;

    ##########################################################################
    ##
    ## Display menu system
    ##
    ##########################################################################
    def Display( self ):
        for window in ( self.singlePlayer, self.configPlayer, self.multiPlayer, self.portal, self.credits, self.options ):
            ui.HideDisable( window )
        ui.ShowEnable( self )

    ##########################################################################
    ##
    ## This is the application-wide escape key handler, not necessarily our window
    ## It is invoked whenever there is no modal window to catch VK_ESCAPE down
    ##
    ##########################################################################
    def OnEscape( self ):

        # Other handlers...
        
        if self.invokedMpoverview and self.Visible():
            self.invokedMpoverview = False
            self.mpoverview_open = False
            self.Hide()
            return
        
        if self.mpoverview.HandleEscape() : return

        if self.m_dlgVoteOrdinary.Visible() : 
            self.m_dlgVoteOrdinary.Hide()
            return

        if self.msgbox_confirmsplit.Visible() :
            self.msgbox_confirmsplit.Hide()
            return
        
        if self.m_dlgDressBot.Visible() : 
            self.m_dlgDressBot.Hide()
            return
            
        if self.m_dlgConfigureSquad.Visible() : 
            self.m_dlgConfigureSquad.Hide()
            return
            
        if self.m_dlgConfigureScenario.Visible() : 
            self.m_dlgConfigureScenario.Hide()
            return

        # Potentially show the main menu...       
        if not self.Visible():
            # If in MP mode, do it
            if Net.IsOnline():
                # 2724
                # If spectator - escape to teamscreen!
                gm = Property.CAccess(shared.gamemain)
                if gm :
                    if gm.spectator != 0 :                                    
                        self.ShowTeamScreen(True)
                        return
                # ~2724

                # Finally, display window.
                self.Display()

            else:
                # If clicked single player mode already, show single player

                # Remember current map mode.

                # Finally, show window.
                self.Display()
                if self.clickedSinglePlayer:
                    self.singlePlayer.Invoke( True )

        else:
            # If online, toggle. If singleplayer, do nothing          
            if Net.IsOnline():        
                self.invokedMpoverview = False
                self.Hide()


    ##########################################################################
    ##
    ## Return current visible status
    ##
    ##########################################################################
    def Visible( self ):
        return self.window.Visible()

    ##########################################################################
    ##
    ## Shutdown menu system
    ##
    ##########################################################################
    def Shutdown( self ):
        FrameWindowBase.Shutdown( self )

        for window in [ self.credits,
                        self.options,
                        self.singlePlayer,
                        self.configPlayer,
                        self.multiPlayer,
                        self.portal,
                        self.terminalMenu,
                        self.m_dlgVoteOrdinary,
                        self.m_dlgDressBot,
                        self.m_dlgConfigureSquad,
                        self.m_dlgConfigureScenario ]:
            window.Shutdown()

        gui.ShutdownConfigureScenarioDialog()
        gui.ShutdownControllerOptionsPane()

    ##########################################################################
    ##
    ## Buffer currently visible window status and hide them
    ##
    ##########################################################################
    def bufferAndDisableWindows( self, windowNames, exclude="" ):
        try:
            cachedStates = dict( [ ( x, ( o2ds.I2DWindow( x ).Visible(), o2ds.I2DWindow( x ).Enabled() ) ) for x in windowNames if x != exclude ] )
            for name in windowNames:
                ui.HideDisable( o2ds.I2DWindow( name ) )

            return cachedStates
        except:
            pass
    
    ##########################################################################
    ##
    ## Reenable the windows we modified in bufferAndDisableWindows
    ##
    ##########################################################################
    def reenableWindows( self, windowStates ):
        try:
            for name, state in windowStates.items():
                if state[ 0 ]:  o2ds.I2DWindow( name ).Show()
                if state[ 1 ]:  o2ds.I2DWindow( name ).Enable()
        except:
            pass

    ##########################################################################
    ##
    ## Setup menu camera, mouse, keyboard
    ##
    ##########################################################################
    def GrabKeyboardAndMouse(self ) :
        if not self.keyboard_mouse_grabbed :
            self.keyboard_mouse_grabbed = True
            #default.WindowsMessage("grab kb")
            self.window.KeyboardExclusive( 1 )
            self.oldCameraMode = gui.SetupMenuCamera()
            print "MainMenu.GrabKeyboardAndMouse() oldCameraMode = %s" % str( self.oldCameraMode ) 

    ##########################################################################
    ##
    ## Restore camera, mouse, keyboard
    ##
    ##########################################################################
    def ReleaseKeyboardAndMouse(self) :
        if self.keyboard_mouse_grabbed :
            self.keyboard_mouse_grabbed = False
            #default.WindowsMessage("release kb")
            self.window.KeyboardExclusive( 0 )
            print "MainMenu.ReleaseKeyboardAndMouse() gui.RestoreCameraMode( %s )" % str( self.oldCameraMode )

            # HACK (ST): if death cam is active, do not return to last-game-relevant mode; stick to current camera mode
            # (ST) same with teamtracking camera mode (2)
            m = Camera.Mode()
            if m in (2, 8, 9) :
                self.oldCameraMode = m, self.oldCameraMode[1], self.oldCameraMode[2], m

            gui.RestoreCameraMode( self.oldCameraMode )

    ##########################################################################
    ##
    ## Hide all subpandes
    ##
    ##########################################################################
    def HideAll( self ):
        for window in ( self.singlePlayer, self.multiPlayer, self.portal, self.credits, self.options, self.main ):
            ui.HideDisable( window )

    ##########################################################################
    ##
    ## OnShow handler
    ##
    ##########################################################################
    def OnShow( self, wnd ):      
        if wnd != self.window.ID:   return

        # Remember current map mode for later restoration.
        #self.map_mode_to_restore = GamePlay.GetMapMode()
        #LOG( "### main.py::MainMenu::OnShow(): remembering map mode %d." % self.map_mode_to_restore )

        # Hide map if necessary.
        #if self.map_mode_to_restore > 0 :
        #    LOG( "### main.py::MainMenu::OnShow(): setting map mode 0." )
        #    GamePlay.SetMapMode( 0, "Py::MainMenu::OnShow" )
        #else :
        #    LOG( "### main.py::MainMenu::OnShow(): leaving map mode untouched." )

        #LOG( "###" )

        # GamePlay.HideMap()

        # Safety check
        if self.scoreTable.Visible():
            self.scoreTable.Hide()

        # Cache the old window states...        
        self.cachedStates = self.bufferAndDisableWindows( self.overrideWindows )
        self.main.Hide()
        ui.ShowEnable( self.main )

        self.mpoverview_open = False
        if self.mpoverview.window.Visible() :

            if self.invokedMpoverview:
                self.invokedMpoverview = False
                self.mpoverview_open = False
            else:
                self.mpoverview_open = True
            
            ui.HideDisable(self.mpoverview)
            return

        self.GrabKeyboardAndMouse()

    ##########################################################################
    ##
    ## OnHide handler
    ##
    ##########################################################################
    def OnHide( self, wnd ):

        #if wnd == self.window.ID :
        #    if self.map_mode_to_restore != -1 :
        #        LOG( "### main.py::MainMenu::OnHide(): restoring map mode %d." % self.map_mode_to_restore )
        #        GamePlay.SetMapMode( self.map_mode_to_restore )
        #    else :
        #        LOG( "### main.py::MainMenu::OnHide(): no map mode is to be restored." )
        #    self.map_mode_to_restore = -1

        #    LOG( "###" )
        #    GamePlay.ShowMap()

        if wnd == self.mpoverview.window.ID and not self.mpoverview.Visible() and not self.Visible() :

            # HACK!! (ST) camera goes to last game-relevant game mode after team screen closes (only if soldier present)
            gm = Property.CAccess(shared.gamemain)
            if gm :
                #LOG("closing teamscreen: %d %d %d %d" % (self.oldCameraMode[0], self.oldCameraMode[1], self.oldCameraMode[2], self.oldCameraMode[3]))
                if gm.soldierunit :
                    # a) open teamscreen and hit "Spectate"; old soldier dies, spec spawns (cmode 1) => enforce spec mode
                    # b) connection successful, got spec (cmode 1), removing spec, getting soldier, closing screen => switch to last-relevant mode
                    h = GameUnitSoldier.GetHealth(gm.soldierunit)
                    if Camera.Mode() != 1 or h >= 0 :
                        LOG("have soldier, enforcing last game-relevant mode (h %d)" % h)
                        self.oldCameraMode = (-1, 1, 1, -1)
                    else :
                        self.oldCameraMode = (1, 1, 0, -1)
                elif Camera.Mode() == 1 :
                    # enforce spectator freeflight camera
                    #LOG("no soldier present, enforcing spectator mode")
                    self.oldCameraMode = (1, 1, 0, -1)

            self.ReleaseKeyboardAndMouse()
            return

        if wnd != self.window.ID: return

        # Unregister ticker
        shared.UnregisterTickerWindow( self.main )

        self.reenableWindows( self.cachedStates )
        self.cachedStates = {}

        if self.mpoverview_open :
            ui.ShowEnable(self.mpoverview)
            return

        self.ReleaseKeyboardAndMouse()

    ##########################################################################
    ##
    ## The following functions are called for various events (mainly MP)
    ##
    ##########################################################################

    def OnRoundFinished(self) :
        # 28 Apr 2004 [pd] : Close chat console
        if self.chatConsole.Visible():
            self.chatConsole.Hide()

        self.terminalMenu.closeTerminal()
        if self.mpoverview.Visible() :
            self.mpoverview.Close()
        self.Hide()

    def OnMapRestart(self) :
        # hide UCS menu if open
        if self.sck.Visible() :
            self.sck.Hide()
            self.Hide() # close main menu which is opened when UCS menu is closed

    def SinglePlayerMode( self, gmpid ):
        print "MainMenu.SinglePlayerMode()"
        self.clickedSinglePlayer = False
        self.invokedMpoverview = False
        # Notify portal window, so we leave the server room
        try:    self.portal.SinglePlayerMode( gmpid )
        except: pass

    def OnDisconnect(self, code, reason) :
        #
        # 22.04 \pat
        # Hide these windows in all disconnect cases
        # Why was this happening only when dropped? 
        #
        if True : # code == Net.drDropped :
            
            # 28 Apr 2004 [pd] : Close chat console
            if self.chatConsole.Visible():
                self.chatConsole.Hide()
                
            # hide UCS menu if open
            if self.sck.Visible() :
                self.sck.Hide()
            # hide vote menu
            if self.m_dlgVoteOrdinary.Visible():
                self.m_dlgVoteOrdinary.Hide()
            # hide mp overview
            if self.mpoverview.Visible() :
                ui.HideDisable(self.mpoverview.window)
                # when main menu is shown, mouse focus is not correctly stored..
                #self.mpoverview_open = False
                #self.Display()
                
            if self.terminalMenu.Visible() :
                self.terminalMenu.closeTerminal()

        #
        # Only show message box if there isn'a a connection status handler,
        # otherwise this fucks up the portal join menu!
        #
        if not self.ConnectionStatusHandler:
            self.Display() # parent frame of messagebox must be open
            self.main.messageBoxHandler = self.DisconnectedPopupFinished
            self.main.messageBox.Display( shared.DisconnectReasons.get( code, reason ) , MessageBox.OK )

        if code == Net.drKickedForTK :
            # "teamkiller" sample
            Sound.Play2D(Sound.GetLocalizedSoundName("339"))
        else :
            # "disconnected" sample
            Sound.Play2D(Sound.GetLocalizedSoundName("338"))

        self.mpoverview_open = False

    def DisconnectedPopupFinished(self) :
        if self.game_prepared :
            # disconnect + full restart of singleplayer mode
            Net.ClientDisconnect()
        else :
            # disconnect but not restart singleplayer mode, is already running
            Net.Disconnect()
            default.FinishGameStart()
            # show LAN browser again
            ui.ShowEnable(self.multiPlayer)
        self.game_prepared = False

    def OnGameStart( self ):
        self.terminalMenu.closeTerminal()
        gs = Property.CAccess(Common.gamestatepid)
        if gs and gs.gamestate == GamePlay.gamestateRunning :
            self.ShowTeamScreen(True)

    def OnPlayerDeath(self) :
        # called when own player is dead

        if not Net.IsOnline():
            # 28 Apr 2004 [pd] : Close chat console
            # If we're online, this happens elsewhere
            if self.chatConsole.Visible():
                self.chatConsole.Hide()

        # hide UCS menu if open
        if self.sck.Visible() :
            self.sck.Hide()

        # disable respawn until server allows us to
        self.mpoverview.EnableRespawn(False)

    def ShowTeamScreen(self, fromserver) :
        # 28 Apr 2004 [pd] : Close chat console
        #if self.chatConsole.Visible():
        #    self.chatConsole.Hide()
        
        if self.Visible():
            # Menu is currently visible, so we just want to set things up
            # so escaping leads to team screen
            self.mpoverview_open = True

            ## 22 Apr 2004 (PD)
            ## This seem to fix buttons not working when main menu is 
            ## opened during/after player death, but before teamscreen appears
            ##
            ## @ST : Please verify at some point
            ##
            self.mpoverview.EnableRespawn( fromserver )
           
        else:
            # Otherwise proceed as normal
            if self.mpoverview.Visible() :
                ui.HideDisable(self.mpoverview.window)
            if self.main.Visible() :
                ui.HideDisable(self.main)
            ui.ShowEnable(self.mpoverview.window)
            if fromserver :
                self.mpoverview.EnableRespawn(True)
            self.GrabKeyboardAndMouse()

    def HideTeamScreen(self):
        # If team screen visible, hide it...
        if self.mpoverview.Visible():
            self.mpoverview.Close()
            Common.StopMusic()
