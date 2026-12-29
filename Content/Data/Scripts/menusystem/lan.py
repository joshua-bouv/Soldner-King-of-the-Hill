# LAN game browser handling
#
# \author \pat
#
import o2ds
import ui
from ui import FrameWindowBase, MessageBox
from serverjoin import PasswordEntryDialog

# Import stringtable lookup functions as easy wrappers
from rsc import GetString as _
from rsc import GetStringXML as __

# game imports
import Net
import default, console
import KingOfTheHillVersion

import shared   # globals for our module
import sys

Servers = {}

class LANBrowseMenu( FrameWindowBase ):
    """ Define a class to handle the multiplayer menu """
    def __init__( self, overlay, parent ):
        o2ds.LoadOverlayFromXML( overlay )
        FrameWindowBase.__init__( self, "main.multi.top", parent, True )

        self.text = o2ds.I2DWindow( "main.multi.text" )
        self.serverList = o2ds.CXMLGridView( "main.multi.serverlist" )
        self.exitButton = self.listenTo( "main.multi.exit" )
        self.refreshButton = self.listenTo( "main.multi.refresh" )
        self.joinButton = self.listenTo( "main.multi.join" )

        self.passwordEntryDialog = None

        self.listen( self.serverList )
   
        self.dispatchers = {
            self.exitButton.ID : self.onExit,
            self.refreshButton.ID : self.onRefresh,
            self.joinButton.ID : self.onJoin,
            self.serverList.ID : self.onClickServer
            }       

        self.serverList.SetColumnState( 0, 12, 1, o2ds.TEXT_CENTERX | o2ds.TEXT_CENTERY )
        self.serverList.SetColumnState( 1, 88, 1, o2ds.TEXT_LEFT | o2ds.TEXT_CENTERY )

        self.UpdateServerList()
        o2ds.I2DWindow( "main.multi.text2" ).SetUniText( _( "LanLocalVersion" ) % Net.ProtoVersion() )

    def UpdateServerList( self ):
        global Servers
        if not hasattr( self, "serverList" ): return    # prolly not initialized yet
        
        try:
            global Servers

            if len( Servers ) > 1:
                self.text.SetUniText( _( "LanNServersFound" ) % len( Servers ) )
            elif len( Servers ) > 0:
                self.text.SetUniText( _( "Lan1ServerFound" ) )

            for ip, info in Servers.items():
                userdata = abs ( hash( ip ) )
                if o2ds.INVALIDINDEX == self.serverList.FindItemByUserData( userdata ):
                    self.serverList.AddRow( userdata )

                for index, item in enumerate( self.formatServerInfo( info ) ):
                    self.serverList.SetItemText( userdata, index, item )

            self.onClickServer()

        except:
            default.LOG( "lan.UpdateServerList : EXCEPTION : " + str( sys.exc_info()[0] ) )

    def formatServerInfo( self, info ):
        try:

            print "formatServerInfo - map *%s* gametype *%s*" % ( info[ "map" ], info[ "gametype" ] )

            if info[ "maxplayers" ] > 0:
                players = "|pal1|^1%(players)d/%(maxplayers)d" % info
            else:
                players = "|pal1|^1%(players)d/???" % info

            formatparams = dict( [ ( x, info[ x ] ) for x in ( "name", "version", "map", "gametype", "ip" ) ] )

            formatparams[ "name" ] = KingOfTheHillVersion.MarkTitle( info[ "name" ] )

            if Net.ProtoVersion() == info[ "version" ]:
                formatparams[ "versioncolor" ] = 3
            else:
                formatparams[ "versioncolor" ] = 2

            formatparams[ "prefix" ] = ""
            if info["protected"] :
                formatparams[ "prefix" ] = "%14%"

            name = _( "LanEntry" ) % formatparams

            return ( players, name.encode( 'utf-8' ) )
        except:
            default.LOG( "lan.formatServerInfo : EXCEPTION : " + str( sys.exc_info()[0] ) )
            return ()

    def OnShow( self, wnd ):
        FrameWindowBase.OnShow( self, wnd )
        if wnd != self.ID: return
        self.onRefresh()
            
    def onExit( self ):
        ui.HideDisable( self )

    def onRefresh( self ):
        global Servers
        Servers = {}
        self.serverList.Clear()
        self.text.SetUniText( "~LanScanNetwork" )
        self.joinButton.Disable()
        Net.ScanLAN()

    def OnDoubleClick( self, wnd, btns ):
        if wnd == self.serverList.ID:
            self.onJoin()

    def getSelectedServer( self ):
        # Hack!
        try:
            global Servers
            index = self.serverList.GetIndexOfSelectedItem()
            if o2ds.INVALIDINDEX == index:  return
            userdata = self.serverList.GetUserData( index )
            selected = [ x for x in Servers.values() if abs( hash( x[ "ip" ] ) ) == userdata ]
            if len( selected ):
                return selected[ 0 ]
            return None
        except:
            return None

    def onJoin( self ):
        selected = self.getSelectedServer()
        if selected and selected[ "version" ] == Net.ProtoVersion():
            if selected["protected"] :
                if not self.passwordEntryDialog :
                    self.passwordEntryDialog = PasswordEntryDialog( "portal.join.password", self )
                self.passwordEntryDialog.Display( _( "portal.JoinServerPrivate" ), MessageBox.OKCANCEL )
            else :
                self.Join(selected)

    def Join(self, serverinfo) :
        Net.SetLanGame(1)
        self.Hide()
        shared.TheMenu.Hide()
        pw = ""
        if serverinfo["protected"] and self.passwordEntryDialog :
            pw = unicode(self.passwordEntryDialog.password.GetUniText())
        shared.TheMenu.game_prepared = False
        Net.Connect( serverinfo[ "ip" ], 0, pw )

    def OnMessageBoxResult( self, result ):
        self.passwordEntryDialog.Hide()
        if MessageBox.Ok == result :
            selected = self.getSelectedServer()
            if selected :
                self.Join(selected)

    def onClickServer( self ):      
        self.joinButton.Disable()
        selected = self.getSelectedServer()
        if selected and selected[ "version" ] == Net.ProtoVersion():
            self.joinButton.Enable()

    def sortItems( self, lhs, rhs ):
        return lhs < rhs
