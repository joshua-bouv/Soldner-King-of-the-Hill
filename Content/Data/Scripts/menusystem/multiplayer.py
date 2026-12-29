##############################################################################
##
## Multiplayer (portal) menu handling, online browser
##
## \author \pat
##
##############################################################################

# System imports
import sys, os, ConfigParser, string

# globals for our module
import shared, mpglobals

# game imports
import Net, ODB, default, console, GamePlay
import portal
import KingOfTheHillVersion
from rsc    import GetString as _
from default import LOG, LOG_WARN

# Window stuff
import o2ds,  ui
from ui     import FrameWindowBase, MessageBox, SortedListHelper
from serverinfo     import PortalServerInfo, ServerInfoPane
from serverjoin     import PortalServerJoinPane
#from clanmanagement import ClanManagementDialog
from filters        import ServerListFilterDialog

from mpglobals  import SELF_PACKAGE, SELF_VERSION, SELF_CERTIFIED
from mpglobals  import SORT_ASCENDING_CHAR, SORT_DESCENDING_CHAR
from mpglobals  import SERVER_FAVORITE_FALSE, SERVER_FAVORITE_TRUE
from mpglobals  import GetErrorStringHelp
from mpglobals  import PortalQueueHandler

from serverfavorites import FavoritesManager

##############################################################################
##  Notes to self:
##  - Need to make sure all Advise/Unadvise are matched, else COM object isn't released properly
##  - What happends when we are kicked from the server room?
##  - Some kind of notification on portal disconnect?
##############################################################################

#CLAN_ENABLED = False
#CLAN_ENABLED = True
      
FAVORITES_PATH  = ""
USERDATA_PATH   = ""

def Check( s ):
    validated = [ x for x in s if x in string.hexdigits ]
    return 40 == len( validated )


##############################################################################
##
## Make a valid username (remove color characters, etc.
##
##############################################################################
def MakeValidUsername( username ):
    if len(username) > 22 :
        username = username[:22]
    return username.replace( "^", "" ).replace( "|", "" )

##############################################################################
##
## Generate favorites path
##
##############################################################################
def GenerateFavoritesPath():
    global FAVORITES_PATH

    FAVORITES_PATH = default.CreatePathName( "$0\\Bin\\Config\\favorites.xml" )

    path = GamePlay.GetUserDir()
    if path:
        FAVORITES_PATH = os.path.join( path, "favorites.xml" )

    print "GenerateFavoritesPath : %s" % FAVORITES_PATH        

##############################################################################
##
## Generate user data path (used to store login + filters)
##
##############################################################################
def GenerateUserPath():
    global USERDATA_PATH

    if not USERDATA_PATH:
        path = GamePlay.GetUserDir()
        if path:
            USERDATA_PATH = os.path.join( path, "login.ini" )
        else:
            USERDATA_PATH = default.CreatePathName( "$0\\Bin\\Config\\login.ini" )

    return USERDATA_PATH            

##############################################################################
##
## Get stored filter
##
##############################################################################
def LoadFilterString():
    try:
        ini = ConfigParser.RawConfigParser()
        ini.read( GenerateUserPath() )

        if ini.has_section( "filters" ):
            return ini.get( "filters", "active" )
            
    except: pass
    return ""

##############################################################################
##
## Save filter string
##
##############################################################################
def SaveFilterString( filterString ):
    try:
        ini = ConfigParser.RawConfigParser()
        try:
            ini.read( GenerateUserPath() )
        except:            
            pass

        if not ini.has_section( "filters" ):
            ini.add_section( "filters" )
        ini.set( "filters", "active", filterString )

        ini.write( open( GenerateUserPath(), "w" ) )
           
    except: pass

##############################################################################
##
## Get last username and password for user's directory
##
##############################################################################
def LoadUsernameAndPassword():
    username = ""
    password = ""

    try:
        print "Loading username and password from '%s'" % GenerateUserPath()

        ini = ConfigParser.RawConfigParser()
        ini.read( GenerateUserPath() )

        if ini.has_section( "login" ):
            username = MakeValidUsername( ini.get( "login", "username" ) )
            password = ini.get( "login", "password"  )
            
    except: pass

    return ( username, password )       

##############################################################################
##
## Save username and password for user's directory
##
##############################################################################
def SaveUsernameAndPassword( username, password ):
    # print "SaveUsernameAndPassword( %s, %s )" % ( username, password )
    try:
        ini = ConfigParser.RawConfigParser()
        try:
            ini.read( GenerateUserPath() )
        except:            
            pass

        if not ini.has_section( "login" ):
            ini.add_section( "login" )
        ini.set( "login", "username", username )
        ini.set( "login", "password", password )

        ini.write( open( GenerateUserPath(), "w" ) )
           
    except: pass
    

##############################################################################
##
## Map portal status to strings
##
##############################################################################

StatusStringMap = { portal.CS_DISCONNECTED : _( "portal.status.Disconnected" ),
                    portal.CS_CONNECTING : _("portal.status.Connecting"),
                    portal.CS_CONNECTED : _("portal.status.Connected"),
                    portal.CS_LOGIN : _("portal.status.Login"),
                    portal.CS_LOGGEDIN : _("portal.status.loggedIn"),
                    portal.CS_DISCONNECTING : _("portal.status.Disconnecting") }

StateStrings = { portal.BS_EMPTY : _("portal.BS_EMPTY"),
                 portal.BS_BROWSED : _("portal.BS_BROWSED"),
                 portal.BS_REQUESTED : _("portal.BS_REQUESTED"),
                 portal.BS_UNBROWSED : _("portal.BS_UNBROWSED"),
                 portal.BS_REMOVED : _("portal.BS_REMOVED"),
                 portal.BS_ERROR : _("portal.BS_ERROR") }

##############################################################################
##
## Create an instance of the portal object (if possible)
##
##############################################################################
def CreatePortalInstance():
    try:
        if shared.ALLOW_PORTAL:
            print "Creating portal connection object..."
            pc = portal.IPortalConnectionPtr()
            hr = pc.CreateInstance()

            print "CreatePortalInstance returned hr: 0x%08X" % hr
           
            return pc
    except AttributeError, description:
        print "CreatePortalInstance() : AttributeError: " + description
        return None
    else:
        print "CreatePortalInstance() : FAILED!"
        return None

##############################################################################
##
## Define a class to handle the login dialog
##
##############################################################################
class PortalLoginPane( FrameWindowBase, PortalQueueHandler ):

    ##########################################################################
    ##
    ## Constructor
    ##
    ##########################################################################
    def __init__( self, windowName, parent ):
        FrameWindowBase.__init__( self, windowName, parent, True )
        PortalQueueHandler.__init__( self )

        # Get some control handles/listen to buttons
        self.connectButton      = self.listenTo( "main.portal.connect" )
        self.createnewButton    = self.listenTo( "main.portal.newaccount" )
        self.loginExit          = self.listenTo( "main.portal.login.exit" )
        self.username   = o2ds.I2DWindow( "main.portal.username" )
        self.password   = o2ds.I2DWindow( "main.portal.password" )
        self.password2  = o2ds.I2DWindow( "main.portal.password2" )
        self.status     = o2ds.I2DWindow( "main.portal.status" )
        self.info       = o2ds.I2DWindow( "main.portal.info" )

        self.saveLogin  = o2ds.C2DRadioButton( "main.portal.saveLogin" )

        self.dispatchers = { self.connectButton.ID      : self.onConnect,
                             self.createnewButton.ID    : self.onCreateNew,
                             self.loginExit.ID          : self.onExit
                             }

        self.pc = CreatePortalInstance()
        self.events = portal.CConnectionEventsPy( self )

        self.createNew = False
        self.setupControls( True )
        
        #self.postCDKeyAction = None

    ##########################################################################
    ##
    ## Shutdown: Assert all interfaces are released
    ##
    ##########################################################################
    def Shutdown( self ):
        try:
            FrameWindowBase.Shutdown( self )
            PortalQueueHandler.Shutdown( self )
            if self.pc:
                self.pc.Unadvise( self.events )
                self.pc = None
        except:
            print "LoginPane:Shutdown() : Exception " + str( sys.exc_info()[0] )

    ##########################################################################
    ##
    ## Setup controls for current state
    ##
    ##########################################################################
    def setupControls( self, firstTime = False ):
        if not firstTime :
            if not Check( shared.PackageInfo.PrivateKey  ) :
                self.username.Hide()
                self.username.Disable()
                self.password.Hide()
                self.password.Disable()
                self.password2.Hide()
                self.password2.Disable()
                o2ds.I2DWindow( "main.portal.password2Label" ).Hide()
                o2ds.I2DWindow( "main.portal.lblerrortext" ).Show()
                o2ds.I2DWindow( "main.portal.lblpassword" ).Hide()
                o2ds.I2DWindow( "main.portal.lblusername" ).Hide()
                o2ds.I2DWindow( "main.portal.lblsavelogin" ).Hide()
                self.saveLogin.Hide()
                self.connectButton.SetUniText( "Enter Backup Key" )
                self.createnewButton.Hide()
                self.info.SetUniText( "~portal.ErrHardwareID" )
                self.status.SetUniText( "~portal.ErrHardwareIDhelp" )
                return
        if self.createNew:
            self.username.Show()
            self.username.Enable()
            self.password.Show()
            self.password.Enable()            
            self.password2.Show()
            self.password2.Enable()
            o2ds.I2DWindow( "main.portal.password2Label" ).Show()
            o2ds.I2DWindow( "main.portal.lblerrortext" ).Hide()
            o2ds.I2DWindow( "main.portal.lblpassword" ).Show()
            o2ds.I2DWindow( "main.portal.lblusername" ).Show()
            o2ds.I2DWindow( "main.portal.lblsavelogin" ).Show()
            self.saveLogin.Show()
            self.connectButton.SetUniText( "~portal.NewAccount" )
            self.createnewButton.Show()
            self.createnewButton.SetUniText( "~portal.BackToLogin" )
            self.info.SetUniText( " " )
            self.info.SetUniText( "~portal.NewAccountPaneDefaultHelp" )
        else:
            self.username.Show()
            self.username.Enable()
            self.password.Show()
            self.password.Enable()            
            self.password2.Hide()
            self.password2.Disable()
            o2ds.I2DWindow( "main.portal.password2Label" ).Hide()
            o2ds.I2DWindow( "main.portal.lblerrortext" ).Hide()
            o2ds.I2DWindow( "main.portal.lblpassword" ).Show()
            o2ds.I2DWindow( "main.portal.lblusername" ).Show()
            o2ds.I2DWindow( "main.portal.lblsavelogin" ).Show()            
            self.saveLogin.Show()
            self.connectButton.SetUniText( "~Connect" )
            self.createnewButton.Show()
            self.createnewButton.SetUniText( "~portal.NewAccount" )
            self.info.SetUniText( " " )            
            self.info.SetUniText( "~portal.LoginDefaultHelp" )

            if firstTime:
                username, password = LoadUsernameAndPassword()
                self.defaultUsername = username
                self.username.SetUniText( username )
                self.password.SetUniText( password )
                self.password2.SetUniText( "" )

                if username:
                    self.saveLogin.Check()
                else:
                    self.saveLogin.UnCheck()

        # Re-show to ensure layout?
        self.connectButton.Show()
        

    def CDKeyHandler( self, validKeyEntered ):
        if self.postCDKeyAction and validKeyEntered:
            apply( self.postCDKeyAction )

    def RefreshLoginPane( self ):
        self.createNew = True
        self.onCreateNew()

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnShow()
    ##
    ##########################################################################
    def OnShow( self, wnd ):
        if wnd == self.ID:           
            self.hideParent = False
            self.setupControls()

            # No name set initially, so use console
            if not self.defaultUsername:
                currentConsoleName = MakeValidUsername( console.GetUserName() )
                self.username.SetUniText( currentConsoleName )
                self.password.SetUniText( "" )
                self.password2.SetUniText( "" )

            if self.pc:
                try:
                    self.pc.Advise( self.events )
                    self.handle_OnStatusChange( self.pc.Status )
                except:
                    print "LoginPan:OnShow() : Excepted accessing portal object"
                
        FrameWindowBase.OnShow( self, wnd )

    ##########################################################################
    ##
    ## Override FrameWindowBase.OnHide()
    ##
    ##########################################################################
    def OnHide( self, wnd ):
        if wnd == self.ID:
            self.hideParent = True
            if self.pc:
                try:
                    self.pc.Unadvise( self.events )
                    self.hideParent = portal.CS_LOGGEDIN != self.pc.Status
                except:
                    print "LoginPan:OnHide() : Excepted accessing portal object"

        FrameWindowBase.OnHide( self, wnd )

    ##########################################################################
    ##
    ## Handle window signal
    ##
    ##########################################################################
    def OnSignal( self, wnd, signal, p1, p2 ):
        if wnd == self.ID and o2ds.NOTIFY_ENTER == signal:
            # pressed enter, simulate click on connect button
            self.onConnect()

    ##########################################################################
    ##
    ## Handle "Back to menu" button
    ##
    ##########################################################################
    def onExit( self ):
        self.hideParent = True
        ui.HideDisable( self )

    ##########################################################################
    ##
    ## Handle "Login" button
    ##
    ##########################################################################
    def onConnect( self ):

        self.username.Disable()
        
        if not Check( shared.PackageInfo.PrivateKey  ) :
            self.postCDKeyAction = self.RefreshLoginPane
            shared.TheMenu.main.cdkeyPane.parent = self     # Gah!
            ui.ShowEnable( shared.TheMenu.main.cdkeyPane )
            return
        
        if self.pc:
            try:    status = self.pc.Status
            except: status = portal.CS_DISCONNECTED
            
            if portal.CS_DISCONNECTED == status:
                username = unicode( self.username.GetUniText(), 'utf-8' )
                password = unicode( self.password.GetUniText(), 'utf-8' )
                verify = unicode( self.password2.GetUniText(), 'utf-8' )

                if not username:
                    self.status.SetUniText( "~portal.ErrEnterUsername" )
                    return

                if not password:
                    self.status.SetUniText( "~portal.ErrEnterPassword" )
                    return

                if self.createNew:
                    if password != verify:
                        self.status.SetUniText( "~portal.ErrPasswordsDiffer" )
                        return
                    if len(username) < 3 :
                        self.status.SetUniText( "~portal.ErrInvalidNick" )
                        return
                    ContainsLetter = False
                    for x in username :
                        if x in string.ascii_letters :
                            ContainsLetter = True
                            break
                    if not ContainsLetter :
                        self.status.SetUniText( "~portal.ErrInvalidNick" )
                        return

                self.status.SetUniText( "" )   # reset any error code...
                # do it
                try:
                    if self.createNew:
                        self.pc.CreateNewAccount( username, password, SELF_PACKAGE, unicode( shared.PackageInfo.PrivateKey ) )
                    else:
                        console.AllowNameChanges( True )
                        console.SetUserName( username )
                        console.AllowNameChanges( False )                        
                        self.pc.Connect( username, u"", password )
                except:
                    print "LoginPane:onConnect() : Excepted trying to connect!" + str( sys.exc_info()[0] )
            else:
                try:    self.pc.Disconnect()
                except: print "LoginPane:OnConnect()( : Excepted trying to disconnect!" + str( sys.exc_info()[0] )
                    
        else:
            self.status.SetUniText( "~portal.ErrNotInitiliased" )
    
    ##########################################################################
    ##
    ## Handle "Create new account" button
    ##
    ##########################################################################
    def onCreateNew( self ):
        self.createNew = not self.createNew
        self.status.SetUniText( "" )
        self.setupControls()

    ##########################################################################
    ##
    ## Update based on portal status 
    ##
    ##########################################################################
    def displayPortalStatus( self, status = None ):
        console.AllowNameChanges( False )
        try:
            if portal.CS_DISCONNECTED == status:
                console.AllowNameChanges( True )
                self.setupControls()
                for ctrl in ( self.username, self.password, self.createnewButton, self.saveLogin ):
                    ctrl.Enable()
                if self.createNew:
                    self.password2.Enable()
            else:
                for ctrl in ( self.username, self.password, self.password2, self.createnewButton, self.saveLogin ):
                    ctrl.Disable()
                self.connectButton.SetUniText( "~portal.AbortConnection" )

                if portal.CS_LOGGEDIN == status:
                    self.createNew = False
                    self.setupControls()

                    username = self.username.GetUniText()
                    self.defaultUsername = username
                    
#                    console.AllowNameChanges( True )
#                    console.SetUserName( username )
#                    console.AllowNameChanges( False )

                    ui.HideDisable( self )

                    if self.saveLogin.IsChecked():                    
                        SaveUsernameAndPassword( username, self.password.GetUniText() )
                    else:
                        SaveUsernameAndPassword( "", "" )
        except:
            pass

    ##########################################################################
    ##
    ## Worker functions called by ticked event queue
    ##
    ##########################################################################
    def handle_OnStatusChange( self, status ):
        self.displayPortalStatus( status )

    def handle_OnSocketError( self, error, code ):
        try:
            if self.pc: host = str( self.pc.Hostname )
        except:
            host = "???"
        self.status.SetUniText( _("portal.ErrSocketError") % ( error, host ) )

    def handle_OnAuthenticationError( self, code ):
        self.status.SetUniText( _("portal.ErrAuthentication") % GetErrorStringHelp( code ) )


    ##########################################################################
    ##
    ## Implement IConnectionEvents by queueing the vents
    ##
    ##########################################################################
    def OnStatusChange( self, status ):         self.queuePortalEvent( self.handle_OnStatusChange, ( status, ) )
    def OnSocketError( self, error, code ):     self.queuePortalEvent( self.handle_OnSocketError, ( error, code ) )
    def OnAuthenticationError( self, code ):    self.queuePortalEvent( self.handle_OnAuthenticationError, ( code, ) )


##############################################################################
##
## Define a class to handle the portal menu, which is basically the
## server list window. Login + new account creation go in a pop-up,
## as does the actual join server output
##
##############################################################################
class PortalMenu( FrameWindowBase, PortalQueueHandler ):

    ##########################################################################
    ##
    ## Constructor
    ##
    ##########################################################################
    def __init__( self, overlay, parent ):
        ## List headers for server list
        columns = ( ( -40, "Favorite", o2ds.TEXT_CENTERX | o2ds.TEXT_CENTERY, None ),   # Sort func = None, no sort!
                    ( 75, "Name", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortName ),                       
                    ( -50, "Ping", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortPing ),
# Huffel 2010-09-30: removed ranking column from serverlist
#                    ( -30, "Ranked", o2ds.TEXT_CENTERX | o2ds.TEXT_CENTERY, self.sortRanked ),
                    ( -80, "Players", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortPlayers ),
                    ( 25, "Map", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortMap ),
                    ( -50, "GameType", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortType ),
                    ( -75, "VersionIP", o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY, self.sortVersion ),
                    ( -30, "Certified", o2ds.TEXT_CENTERX | o2ds.TEXT_CENTERY, self.sortCertified )
                     )

        self.PING_COLUMN = 2

        try:
            o2ds.LoadOverlayFromXML( overlay )
            FrameWindowBase.__init__( self, "main.portal.top", parent, True )
            PortalQueueHandler.__init__( self )
            #self.maxEventsPerFrame = 3

            # Basic controls
            self.exitButton         = self.listenTo( "main.portal.exit" )
            self.disconnect         = self.listenTo( "main.portal.disconnect" )
            self.refresh            = self.listenTo( "main.portal.refresh" )
            self.join               = self.listenTo( "main.portal.join" )
            self.refreshServer      = self.listenTo( "main.portal.refreshServer" )
            self.serverInfo         = self.listenTo( "main.portal.ServerInfo" )
            self.portalInfo         = self.listenTo( "main.portal.Infos" )
#            self.clanButton         = self.listenTo( "main.portal.Clan" )
            self.filterButton       = self.listenTo( "main.portal.Filters" )
            self.tooltip            = o2ds.I2DWindow( "main.portal.tooltip" )
            self.infoPane           = o2ds.I2DWindow( "main.portal.infopane" )
            self.serverlist         = o2ds.CXMLGridView( "main.portal.serverlist" )
            self.servers_scroll     = o2ds.C2DScrollView( "main.portal.scroll" )

            # Panes
            self.joinPane       = PortalServerJoinPane( "portal.join.popup", self )
            self.loginPane      = PortalLoginPane( "main.portal.popup", self )
            self.serverInfoPane = ServerInfoPane( "portal.serverinfo.popup", self )
#            self.clanPane       = ClanManagementDialog( "OVL_main_clan" , self )
            self.filterDialog   = ServerListFilterDialog( "portal.filters", self )

            for wnd in ( self.loginPane, self.serverlist ):
                self.listen( wnd )

            self.dispatchers = { self.exitButton.ID     : self.onExit,              self.refresh.ID             : self.onRefresh,
                                 self.join.ID           : self.onJoin,              #self.clanButton.ID          : self.onClanButton,
                                 self.serverlist.ID     : self.onSelectServer,      self.disconnect.ID          : self.onDisconnect,
                                 self.refreshServer.ID  : self.onRefreshServer,     
                                 self.serverInfo.ID     : self.onServerInfo,        self.portalInfo.ID          : self.onPortalInfo,
                                 self.filterButton.ID   : self.onFilters
                                 }

            self.mb = MessageBox( "portal.popup", self )
            self.mbHandler = None

            # Favorites management
            GenerateFavoritesPath()
            self.FavoritesManager = FavoritesManager.Create( SELF_PACKAGE, SELF_VERSION )

            # Filters
            self.filterDialog.SetFilters( LoadFilterString() )
            self.updateFilterButton()
            
            # Create the portal connection object and do basic window init
            self.browser, self.root, self.currentServer, self.servers = None, None, None, {}

            # This gets set by the joinPane when successfully connected
            self.connectedToServer = None    

            self.pc = CreatePortalInstance()
            self.nodeEvents = portal.CNodeEventsPy( self )
            self.events = portal.CConnectionEventsPy( self )

            if self.pc:
                # If connected, disconnect
                if portal.CS_DISCONNECTED != self.pc.Status:
                    print "PortalMenu.__init__() : Portal object is already connected, disconnecting"
                    try:    self.pc.Disconnect()
                    except: print "PortalMenu.__init__() : Excepted disconnecting from portal"
                    
                # we want callbacks!
                self.pc.Advise( self.events )
                self.browser = self.pc.GetBrowserPtr()
            else:
                print "PortalMenu.__init__ : self.pc == None"

            # Get root node for our package
            self.getRoot()      

            # Setup list headers...
            self.serverListColumnOrder = []
            self.serverListSortHelper = SortedListHelper( self.serverlist, SORT_ASCENDING_CHAR, SORT_DESCENDING_CHAR )

            for column, headerInfo in enumerate( columns ):
                width, name, align, sortfunc = headerInfo
                
                self.serverListColumnOrder.append( _( "portal." + name + "Format" ) )
                headerText = _( "portal.ListHeader" + name )

                self.serverListSortHelper.SetColumn( column, width, headerText, align, sortfunc )

            # Huffel 2010-10-16: Changed default sort column to players
            self.serverListSortHelper.SetupInitialState( 3 )    # Default to sorting by players
            self.serverlist.SetColumnStateEx( 0, 1 )            # Allow selection in 1st column

            # display initial infos...
            self.updateInfoPane()

            self.scroll_to_row = None

        except AttributeError, description:
            print "PortalMenu.__init__() : AttributeError: ", description

    ##########################################################################
    ##
    ##   this window
    ##
    ##########################################################################
    def Shutdown( self ):
        try:
            print "PortalMenu.Shutdown()"

            FrameWindowBase.Shutdown( self )
            PortalQueueHandler.Shutdown( self )

            self.loginPane.Shutdown()
            self.joinPane.Shutdown()

            try:            
                self.clearRoot()
            except: print "PortalMenu.ShutDown: Exception in self.clearRoot() : %s" % str( sys.exc_info()[0] )

            if self.pc:
                try:
                    self.pc.Unadvise( self.events )
                    if portal.CS_LOGGEDIN == self.pc.Status:
                        try:
                            self.FavoritesManager.SaveFavorites( self.pc.username.encode( 'utf-8' ), FAVORITES_PATH )
                            self.FavoritesManager.Clear()
                        except:
                            print "PortalMenu.ShutDown() : Exception saving favorites"
                except:
                    pass

            self.browser, self.pc = None, None
        except:
            print "PortalMenu.Shutdown() : " + str( sys.exc_info()[0] )
    
    ##########################################################################
    ##
    ## Called when client goes into single player mode
    ## Assert we leave the server room, if any
    ##
    ##########################################################################
    def SinglePlayerMode( self, gmpid ):
        print "PortalMenu.SinglePlayerMode( %d )" % gmpid
        # Leave the room for a server we are connected to
        try:
            if self.connectedToServer:
                print "self.connectedToServer is true"
                # print "Currently connected to server '%s'" % self.connectedToServer.jid.encode( 'utf-8' )

            self.joinPane.Shutdown( False )
            self.connectedToServer = None
        except:
            pass

    ##########################################################################
    ##
    ## Handle "Enter cd-key" results
    ##
    ##########################################################################
    def CDKeyHandler( self, validKeyEntered ):
        if self.postCDKeyAction and validKeyEntered:
            apply( self.postCDKeyAction )


    ##########################################################################
    ##
    ## set up root node for this package
    ##
    ##########################################################################
    def getRoot( self ):
        if not self.browser:    return
        if self.root:
            self.clearRoot()
        self.root = self.browser.GetPackageRoot( SELF_PACKAGE )
        if self.root:
            print "Portal root is valid: %s" % self.root.jid.encode( 'utf-8' )
            self.root.Advise( self.nodeEvents )
            self.FavoritesManager.SetRootNode( self.root.jid.encode( 'utf-8' ) )
        else:
            print "Portal root is invalid"

    ##########################################################################
    ##
    ## Update the info pane (at top of window, shows root node state)
    ##
    ##########################################################################
    def updateInfoPane( self ):
        if self.root:
            state, errorCode = self.root.State, self.root.ErrorCode
            browserRootState = StateStrings.get( state, _("portal.BS_UnknownFmt") % state )
            if portal.BS_ERROR == state:
                browserRootState = browserRootState + _("portal.BS_ERROR_fmt") % errorCode
            elif portal.BS_BROWSED == state:
                self.displayServers()
        else:
            if self.pc:
                browserRootState = _("portal.BS_Unknown")
            else:
                browserRootState = _("portal.BS_Unknown") + " (no lobby specified for package '%s')" % str( SELF_PACKAGE )

        self.infoPane.SetUniText( _("portal.InfoPaneFormat") % browserRootState )

    ##########################################################################
    ##
    ## Update list view of server
    ##
    ##########################################################################
    def updateServerView( self, server, flags = 0, info = "", code = 0 ):
        if not server:
            print "UpdateServerView : server is None"
            return
        try:
            id, state = server.InternalID, server.State

            # deleted or error? If so, then remove cached copy + delete from list view
            if portal.BS_REMOVED == state or portal.BS_ERROR == state:
                if self.servers.has_key( id ):
                    self.servers.pop( id )
                self.serverlist.RemoveRow( id )
                return
                    
            # Use pre-cached copy if available, else create new
            if self.servers.has_key( id ):
                info = self.servers[ id ]
                info.Update( server )
            else:
                info = PortalServerInfo.Create( server )
                self.servers[ id ] = info

            info.SetFavorite( self.FavoritesManager.IsFavorite( info ) )
            self.updateServerRow( id, info )
        except:
            print "PortalMenu:updateServerView() : Excepted: %s" % str(sys.exc_info()[0])

    ##########################################################################
    ##
    ## Update list row containing server information
    ##
    ##########################################################################
    def updateServerRow( self, id, serverinfo ):
        # print "updateServerRow"
        # Check if this server is allowed
        if not self.filterDialog.Test( serverinfo ):
            # print "updateServerRow : server failed comparison (version %s)" % serverinfo[ "version" ]
            return
        
        # check if already in list, if not, insert
        if self.serverlist.FindItemByUserData( id ) == o2ds.INVALIDINDEX:
            # print "updateServerRow : Adding row"
            self.serverlist.AddRow( id )

        serverinfo = dict( serverinfo )
        serverinfo[ "name" ] = KingOfTheHillVersion.MarkTitle( serverinfo[ "name" ] )

        for column, format in enumerate( self.serverListColumnOrder ):
            # special case ping column...
            if self.PING_COLUMN == column:
                ping = serverinfo[ "ping" ]
                # serverinfo update should flag 0 ping (unknown) as 1000 to
                # ensure they appear last in list
                if 0 == ping or 1000 == ping:
                    format = format.replace( "%(pingcolor)d %(ping)3d", "^1 ? " )
                elif 999 == ping:
                # 999 means couldn't ping
                    format = format.replace( "%(pingcolor)d %(ping)3d", "^2xxx" )

            self.serverlist.SetItemText( id, column, format % serverinfo )

        # move scrollview so that the selected row is visible
        if self.scroll_to_row :
            # there may be multiple updates on a single row, so scroll on each of these updates
            if self.scroll_to_row == id :
                index = self.serverlist.FindItemByUserData(id)
                if index != o2ds.INVALIDINDEX :
                    count = self.serverlist.GetItemCount()
                    # "index" makes us scroll from 0-99%.
                    # But, we need to scroll from 0-100% to display the last row correctly, if selected.
                    if index >= count / 2 :
		        index += 1
                    self.servers_scroll.Scroll(index * 100 / count)

    ##########################################################################
    ##
    ## Display servers
    ##
    ##########################################################################
    def displayServers( self ):
        try:
            # print "displayServers"
            servers = self.root.GetChildrenOfType( portal.NT_GAMEROOM, 0, 0 )
            # print "Got %d servers" % len( servers )
            for server in servers:
                self.updateServerView( server )
            servers = None
        except:
            print "displayServers : Exception!"

    ##########################################################################
    ##
    ## Destroy current root node, and unsubscribe from updates
    ##
    ##########################################################################
    def clearRoot( self ):
        if not self.root:   return
        try:
            if self.root:   self.root.Unadvise( self.nodeEvents )
            self.root = None
        except:
            pass

    def OnDoubleClick( self, wnd, btns ):
        if wnd == self.serverlist.ID:
            self.onJoin()

    ##########################################################################
    ##
    ## handle "join server" button 
    ##
    ##########################################################################
    def onJoin( self ):
        index = self.serverlist.GetIndexOfSelectedItem()
        if o2ds.INVALIDINDEX != index:

            if not Check( shared.PackageInfo.PrivateKey  ):
                self.postCDKeyAction = self.onJoin
                shared.TheMenu.main.cdkeyPane.parent = self     # Gah!
                ui.ShowEnable( shared.TheMenu.main.cdkeyPane )
                return
            
            server = self.servers.get( self.serverlist.GetUserData( index ), None )
            if server:

                if int( server[ "IsCertified" ] ) == 1 and int(SELF_CERTIFIED) != 1 :
                    self.mb.Display( _( "portal.JoinTrustedUsersOnly" ), MessageBox.OK )
                    return

                if server[ "version" ] == SELF_VERSION:
                    if KingOfTheHillVersion.ServerVersion( server[ "name" ] ):
                        self.mbHandler = self.onJoinOtherVersion
                        self.mb.Display( KingOfTheHillVersion.JoinText( server[ "name" ] ), MessageBox.YESNO )
                    else:
                        self.joinSelected()
                else:
                    # Display message box, text depends on whether server version is newer or older
                    self.mbHandler = None

                    try:
                        localversion = int( SELF_VERSION )
                        serverversion = int( server.get( "version", "0" ) )

                        if not localversion or not serverversion:
                            self.mb.Display( _( "portal.JoinUnknownVersions" ), MessageBox.OK )
                        elif localversion < serverversion:
                            self.mb.Display( _( "portal.JoinLocalVersionOlder" ), MessageBox.OK )
                        else:
                            self.mb.Display( _( "portal.JoinLocalVersionNewer" ), MessageBox.OK )
                    except:
                        # Unable to parse versions?
                        print "Unable to retrieve integer version numbers from local: '%s' remote: '%s" % ( SELF_VERSION, server.get( "version", "0" ) )
                        self.mb.Display( _( "portal.JoinUnknownVersions" ), MessageBox.OK )


    def joinSelected( self ):
        # try to join...
        try:
            self.joinPane.SetServer( self.browser.GetNode( self.serverlist.GetUserData( self.serverlist.GetIndexOfSelectedItem() ) ) )
            ui.ShowEnable( self.joinPane )
        except:
            pass

    def onJoinOtherVersion( self, result ):
        # the answer to "Join anyway?" for a server with another version of the mod
        self.mb.Hide()
        if result == MessageBox.Yes:
            self.joinSelected()

    ##########################################################################
    ##
    ## handle "server info" button, show detailed information
    ##
    ##########################################################################
    def onServerInfo( self ):
        server = self.getSelectedServerInfo()
        if server:
            self.serverInfoPane.SetServer( server )
            ui.ShowEnable( self.serverInfoPane )

    ##########################################################################
    ##
    ## Handle "Back to menu" button
    ##
    ##########################################################################
    def onExit( self ):
        ui.HideDisable( self )

    ##########################################################################
    ##
    ## Handle "Refresh list" button
    ##
    ##########################################################################
    def onRefresh( self ):
        if self.root:
            # clear the list for more visible feedback when refreshing...
            self.scroll_to_row = None
            self.serverlist.Clear()
            self.root.Browse()
            self.updateInfoPane()  

    ##########################################################################
    ##
    ## Handle "Refresh server" button
    ##
    ##########################################################################
    def onRefreshServer( self ):
        server = self.getSelectedServer()
        # Retrigger a browse (this should zero the ping on newer COM objects)
        if server:
            self.scroll_to_row = server.InternalID
            server.Browse()

    ##########################################################################
    ##
    ## Handle "Portal info" button
    ##
    ##########################################################################
    def onPortalInfo( self ):
        if self.root:
            browserRoot = self.root.Name.encode( 'utf-8' )
            browserRootJID = self.root.jid.encode( 'utf-8' )
        else:
            browserRoot = "???"
            browserRootJID = "???"

        host = self.pc.Hostname
        if self.pc.IsUsingProxy:
            host = host + "\n[Proxy: %s]" % self.pc.Proxy

        packageVersionString = "%s-%s (%s)" % ( shared.PackageInfo.Package, shared.PackageInfo.Version, str( SELF_VERSION ) )

        self.mb.Display( _( "portal.InfoDisplay" ) % ( browserRoot, browserRootJID, packageVersionString, host.encode('utf-8') ), MessageBox.OK )

    ##########################################################################
    ##
    ## Handle "Filters" button
    ##
    ##########################################################################
    def onFilters( self ):
        ui.ShowEnable( self.filterDialog )

    ##########################################################################
    ##
    ## Handle "Disconnect" button
    ##
    ##########################################################################
    def onDisconnect( self ):
        self.clearRoot()

        self.servers = {}
        self.serverlist.Clear()
        if not self.pc: return

        try:
            if portal.CS_LOGGEDIN == self.pc.Status:
                self.FavoritesManager.SaveFavorites( self.pc.username.encode( 'utf-8' ), FAVORITES_PATH )
                self.FavoritesManager.Clear()
        except:
            print "PortalMenu.onDisconnect() _-> Failed to save favorites!"

        try:
            self.pc.Disconnect()
        except:
            print "PortalMenu.onDisconnect() -> Exception calling self.pc.Disconnect: %s" % str( sys.exc_info()[0] )
            

    ##########################################################################
    ##
    ## Handle "Clans" button
    ##
    ##########################################################################
#    def onClanButton( self ):
#        ui.ShowEnable( self.clanPane )

    ##########################################################################
    ##
    ## Filter dialog changed filters
    ##
    ##########################################################################
    def onFilterChange( self ):
        try:
            for id, serverinfo in self.servers.items():
                if not self.filterDialog.Test( serverinfo ):
                    self.serverlist.RemoveRow( id )
                else:
                    self.updateServerRow( id, serverinfo )

            # Re-sort the list
            self.serverListSortHelper.SortByCurrentColumn()

            # Make sure buttons are synced, selection may have changed
            self.syncButtons()

            # Save filters
            SaveFilterString( self.filterDialog.GetFilters() )

            # Update button
            self.updateFilterButton()

        except:
            default.LOG( "self.onCheckFavorites() Exception: " + str( sys.exc_info()[0] ) ) 

    ##########################################################################
    ##
    ## Ensure the "Filters" button shows when filters are active
    ##
    ##########################################################################
    def updateFilterButton( self ):
        if self.filterDialog.NumActiveFilters():
            self.filterButton.SetUniText( _("portal.Filters") + " (X)" )
        else:
            self.filterButton.SetUniText( _("portal.Filters") )
    
    ##########################################################################
    ##
    ## selected a server in list - update anything in the view that needs it
    ##
    ##########################################################################
    def onSelectServer( self ):
        self.syncButtons()
        try:
            # Also check if we selected the favorites checkbox, and toggle as necessary
            index = self.serverlist.GetIndexOfSelectedItem()
            column = self.serverlist.GetSelectedColumn()
            
            if o2ds.INVALIDINDEX != index and 0 == column:
                info = self.getSelectedServerInfo()
                info.ToggleFavorite()
                if info.isFavorite:
                    self.FavoritesManager.Add( info )
                else:
                    self.FavoritesManager.Remove( info )

                id = self.serverlist.GetUserData( index )
                self.servers[ id ] = info

                # After toggling state, either remove from list or update
                if not self.filterDialog.Test( info ):
                    self.serverlist.RemoveRow( self.serverlist.GetUserData( index ) )                    
                else:
                    self.serverlist.SetItemText( id, 0, self.serverListColumnOrder[ 0 ] % info )               
        except:
            default.LOG( "self.onSelectServer() Exception: " + str( sys.exc_info()[0] ) ) 

    ##########################################################################
    ##
    ## Get our information structure for currently selected server
    ##
    ##########################################################################
    def getSelectedServerInfo( self ):
        index = self.serverlist.GetIndexOfSelectedItem()
        if o2ds.INVALIDINDEX != index:
            return self.servers.get( self.serverlist.GetUserData( index ), {} )
        return {}

    ##########################################################################
    ##
    ## Get the currently selected server (portal node)
    ##
    ##########################################################################
    def getSelectedServer( self ):
        index = self.serverlist.GetIndexOfSelectedItem()
        if o2ds.INVALIDINDEX != index and self.browser:
            return self.browser.GetNode( self.serverlist.GetUserData( index ) )
        return None

    ##########################################################################
    ##
    ## Handle message box result
    ##
    ##########################################################################
    def OnMessageBoxResult( self, result ):
        if not self.mbHandler:  return
        handler = self.mbHandler
        self.mbHandler = None
        handler( result )

    ##########################################################################
    ##
    ## Show portal status (in top-left tooltip), perform updates as necessary
    ##
    ##########################################################################
    def displayPortalStatus( self, status = None ):
        # print "displayPortalStatus"
        if not shared.ALLOW_PORTAL or not self.pc:
            self.tooltip.SetUniText( _( "portal.status.NotInitiliased" ) )
            console.AllowNameChanges( True )
        else:
            if ( status is None ) or -1 == status:
                status = self.pc.Status

            statusString = StatusStringMap.get( status, _("portal.status.Unknown") )
            if portal.CS_LOGGEDIN == status:
                # logged in, so update username stuff
                
                name = self.pc.username.encode( 'utf-8' )
                print "portal username: '%s" % name

                statusString = statusString % name
                console.AllowNameChanges( True )
                console.SetUserName( name )
                console.AllowNameChanges( False )

                try:            
                    self.FavoritesManager.Clear()
                    self.FavoritesManager.LoadFavorites( name, FAVORITES_PATH, self.browser )

                    # Make sure all servers know...
                    for id in self.servers.keys():
                        serverinfo = self.servers[ id ]
                        serverinfo.SetFavorite( self.FavoritesManager.IsFavorite( serverinfo ) )
                        self.updateServerRow( id, serverinfo )

                    self.serverListSortHelper.SortByCurrentColumn() # resort...

                except:
                    print "PortalMenu.displayPortalStatus() : Exception loading favorites"

                self.getRoot()
                if self.root and portal.BS_BROWSED != self.root.State:    self.root.Browse()

            else:
                # print "displayPortalStatus : disconnected"
                # Not logged in, so display login dialog to cover progress...
                if self.Visible() and not self.loginPane.Visible():
                    print "displayPortalStatus: Showing login pane"
                    ui.ShowEnable( self.loginPane )

                if portal.CS_DISCONNECTED == status:
                    console.AllowNameChanges( True )
                else:
                    console.AllowNameChanges( False )

            self.tooltip.SetUniText( statusString )

    ##########################################################################
    ##
    ## Ensure buttons acurately reflect current state
    ##
    ##########################################################################
    def syncButtons( self ):
        try:
            for btn in ( self.disconnect, self.join, self.refreshServer, self.refresh, self.serverInfo ):
                btn.Disable()

            if not self.pc: return

            # Refresh server button
            if self.root:   self.refresh.Enable()

            # Disconnect button
            if self.pc and portal.CS_DISCONNECTED != self.pc.Status:
                self.disconnect.Enable()
                
            # Join and other server related buttons
            index = self.serverlist.GetIndexOfSelectedItem()
            if o2ds.INVALIDINDEX != index:
                for btn in ( self.join, self.refreshServer, self.serverInfo ):
                    btn.Enable()
        except:
            default.LOG( "self.syncButtons() Exception: " + str( sys.exc_info()[0] ) ) 
           
    ##########################################################################
    ##
    ## I2DWindow event handlers
    ##
    ##########################################################################
    def OnShow( self, wnd ):
        FrameWindowBase.OnShow( self, wnd )
        # showing self
        if wnd == self.ID:
            # print "portal menu OnShow"
            # general status stuff
            self.displayPortalStatus()
            self.syncButtons()

            # Adjust list to buttons
            # print "Adjust list dimensions"
            try:
                sl, st, sw, sh = self.servers_scroll.GetScreenDimension()
                cl, ct, cw, ch = self.servers_scroll.GetClientRect()
                l, t, w, h = self.join.GetScreenDimension()
                self.servers_scroll.SetScreenDimension( sl, st, cw, t - st - 5 )
            except:
                default.LOG( "Except: %s" % str( sys.exc_info()[0] ) )

#            if CLAN_ENABLED:    self.clanButton.Enable()                
#            else:               self.clanButton.Disable()

    def OnHide( self, wnd ):
        # print "portal menu OnHide"
        FrameWindowBase.OnHide( self, wnd )
        if wnd == self.loginPane.ID:
            print "HIDE LOGIN PANE..."
            try:
                if not self.pc or portal.CS_LOGGEDIN != self.pc.Status:
                    ui.HideDisable( self )
            except:
                print "portal menu OnHide : Except"
                if self.loginPane.Visible():
                    ui.HideDisable( self )

    def OnSignal( self, wnd, signal, param1, param2 ):
        self.serverListSortHelper.OnSignal( wnd, signal, param1, param2 )
            
    ##########################################################################
    ##
    ## Sorting functions...
    ##
    ##########################################################################
    def sortName    ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "sortname" )
    def sortPing    ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "ping" )
# Huffel 2010-09-30: removed ranking column from serverlist
#    def sortRanked  ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "ranked" )
    def sortPlayers ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "players" )
    def sortMap     ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "map" )
    def sortType    ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "gametype" )
    def sortVersion ( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "version" )
    def sortCertified( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "certified" )
    def sortFavorite( self, lhs, rhs ): return self.sortCompare( lhs, rhs, "favorite" )

    def sortCompare( self, lhs, rhs, key ):
        try:
            slhs = self.servers.get( lhs )
            srhs = self.servers.get( rhs )
            if not slhs or not srhs:    return False

            if self.serverListSortHelper.sortDirection < 0:
                return slhs[ key ] > srhs[ key ]
            else:
                return slhs[ key ] < srhs[ key ]
        except:
            return False


    ##########################################################################
    ##
    ## Called before the event queue gets processed
    ##
    ##########################################################################
    def preProcessQueue( self ):    pass
        
    ##########################################################################
    ##
    ## Called after the queue gets processed
    ##
    ##########################################################################
    def postProcessQueue( self ):
        # Ensure the list is sorted
        self.serverListSortHelper.SortByCurrentColumn()

    ##########################################################################
    ##
    ## Worker function for OnStatusChange
    ##
    ##########################################################################
    def handle_OnStatusChange( self, status ):
        try:
            print "PortalMenu:handle_OnStatusChange( %d )" % status
            if -1 != status:
                if portal.CS_DISCONNECTED == status:
                    try:
                        print "Portal is disconnected"
                        self.servers = {}
                        self.serverlist.Clear()
                        self.clearRoot()
                        self.connectedToServer = None

                        # sprint "Cleared stuff, closing open windows"
                           
                        # Close open windows
                        if self.filterDialog.Visible():     self.filterDialog.Hide()
                        if self.serverInfoPane.Visible():   self.serverInfoPane.Hide()
                        if self.joinPane.Visible():         self.joinPane.onAbort()
                        if self.mb.Visible():               self.mb.Hide()
                        
                    except:
                        pass

            self.displayPortalStatus( status )
            self.updateInfoPane()
            self.syncButtons()
        except:
            print "Portalmenu.OnStatusChange() -> Exception!"

    ##########################################################################
    ##
    ## Worker function for OnReceive
    ##
    ##########################################################################
    def handle_OnReceive( self, status ):
        # print "handle_OnReceive (%d events left)" % len( self.portalEventQueue )
        try:
            self.updateInfoPane()
        except:
            print "handle_OnReceive : Exception"

    ##########################################################################
    ##
    ## Worker function for OnUpdate
    ##
    ##########################################################################
    def handle_OnUpdate( self, flags, info, code ):
        # print "handle_OnUpdate"
        try:
            self.updateInfoPane()
        except:
            print "handle_OnUpdate : Exception"

    ##########################################################################
    ##
    ## Worker function for OnUpdate
    ##
    ##########################################################################
    def handle_OnUpdateChild( self, child, flags, info, code ):
        try:
            node = self.browser.GetNode( child )
            if node and node.Type == portal.NT_GAMEROOM:
                self.updateServerView( node, flags, info, code )
            node = None
        except: pass

    ##########################################################################
    ##   
    ## Implement the CConnectionEventsPy callbacks
    ##
    ##########################################################################
    def OnStatusChange( self, status ):         self.queuePortalEvent( self.handle_OnStatusChange, ( status, ) )
    def OnSocketError( self, error, code ):     pass    # login pane (should) take care of this!
    def OnAuthenticationError( self, code ):    pass    # login pane (should) take care of this!

    ##########################################################################
    ##  
    ## Implement the CNodeEventPy callbacks
    ##
    ##########################################################################
    def OnReceive( self, code ):
        self.queuePortalEvent( self.handle_OnReceive, ( code, ) )

    def OnUpdate( self, flags, info, code ):
        self.queuePortalEvent( self.handle_OnUpdate, ( flags, info, code ) )

    def OnUpdateChild( self, child, flags, info, code ):
        self.queuePortalEvent( self.handle_OnUpdateChild, ( child, flags, info, code ) )
