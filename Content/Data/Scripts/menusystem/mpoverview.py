import o2ds, default, GamePlay, MsgSys, Net, Terminal, console, GameUnitSoldier
import ui, shared, gui, Common, Property
from ui import FrameWindowBase, MessageBox
from default import LOG
from rsc import GetString as _
from voteordinarymenu import DlgVoteOrdinary
##import gui


statusmessages = "MsgTeamsUnbalanced", "MsgGameInProgress", "MsgTeamFull", "MsgCannotSpectateSpawnOnce", "MsgNotAllowed", \
	"MsgWaitForRoundEnd", "MsgCannotSpawn", "MsgCannotSpawnSpec"


class MPOverviewMenu( FrameWindowBase ) :

	def __init__(self):
		o2ds.LoadOverlayFromXML("mpselect")
		FrameWindowBase.__init__(self, "mp.main")

		self.messageBox = MessageBox( "mp.popup", self )

		self.team1button = o2ds.C2DRadioButton("mp.team1radio")
		self.team2button = o2ds.C2DRadioButton("mp.team2radio")
		self.team3button = o2ds.C2DRadioButton("mp.team3radio")
		self.listen(self.team1button)
		self.listen(self.team2button)
		self.listen(self.team3button)
		self.timelimit = o2ds.I2DWindow("mp.timelimit")
		self.original_timer = o2ds.I2DWindow("timer")
		self.team1text = o2ds.I2DWindow("mp.team1")
		self.team2text = o2ds.I2DWindow("mp.team2")
		self.team3text = o2ds.I2DWindow("mp.team3")
		self.team3row = o2ds.I2DWindow("mp.team3row") # only shown in 3-team game modes
		self.teambuttons = o2ds.I2DWindow("mp.teambuttons")
		#self.autoteambutton = self.listenTo("mp.autoteam")
		self.spectatebutton = self.listenTo("mp.spectate")
		self.playbutton = self.listenTo("mp.play")
		self.gamebuttons = o2ds.I2DWindow("mp.gamebuttons")
		self.disconnectbutton = self.listenTo("mp.disconnect")
		self.showscoresbutton = self.listenTo("mp.showscores")
		self.equipbutton = self.listenTo("mp.equip")
		self.scoresbuttonbar = o2ds.I2DWindow("clist.buttonbar")
		self.hidescoresbutton = self.listenTo("clist.exit")
		self.mapview = self.listenTo("mp.fullmapbutton")
		self.overview_text = o2ds.I2DWindow("mp.overview")
		self.missiontitle = o2ds.I2DWindow("mp.title")
		self.servername = o2ds.I2DWindow("mp.server")
		self.maptitle = o2ds.I2DWindow("mp.mapname")
		self.teamhint = o2ds.I2DWindow("mp.teamhint")
		self.mpmap = o2ds.I2DWindow( "mp.map" ) # this is the playermap on the right of team screen
		self.statusmessage = o2ds.I2DWindow("mp.statusmessage")
		self.respawntimer = o2ds.I2DWindow("mp.respawntimer")
		self.consoleInputTS = o2ds.I2DWindow("consoleInputTS");
		self.consoleOutputTS = o2ds.I2DWindow("consoleOutputTS");
		console.RegisterWindowListener("consoleInputTS");
		self.m_dlgVoteOrdinary = DlgVoteOrdinary( "OVL_vote_ordinary" )
		self.votebutton = self.listenTo("mp.votescreen")

		self.dispatchers = {
			self.team1button.ID : self.OnTeam1,
			self.team2button.ID : self.OnTeam2,
			self.team3button.ID : self.OnTeam3,
			#self.autoteambutton.ID : self.OnAutoteam,
			self.spectatebutton.ID : self.OnSpectate,
			self.playbutton.ID : self.OnPlay,
			self.mapview.ID : self.OnMapView,
			self.showscoresbutton.ID : self.ShowScores,
			self.hidescoresbutton.ID : self.HideScores,
			self.equipbutton.ID : self.EquipSoldier,
			self.disconnectbutton.ID : self.onDisconnect,
                        self.votebutton.ID : self.ShowVoteScreen }

		self.scoreboard = self.listenTo(Common.scoretablename) # ScoreTableWindow(self.window)

		self.terminalmenu = None

		self.fullscreenmap = self.listenTo("pmap") # this is the full screen playermap

		self.scoreboard_open = False
		self.playermap_open = False
		self.hiding_all = False
		self.statusmsg_displaytime = 0
		self.statusmsg_active = False
		self.statusmsg_timeout = 0
		self.playbuttons_disabletime = 0
		self.playbuttons_locked = False
		self.respawn_enabled = False

		self.map_mode_to_restore = -1


	def OnTeam1(self) :
		# Need to uncheck other button manually since they aren't in same parent
		# and automatic radiobutton toggling doesn't work
		self.team2button.UnCheck()
		self.team3button.UnCheck()
		GamePlay.SetPlayerMapTeamID(1)


	def OnTeam2(self) :
		# Need to uncheck other button manually since they aren't in same parent
		# and automatic radiobutton toggling doesn't work
		self.team1button.UnCheck()
		self.team3button.UnCheck()
		GamePlay.SetPlayerMapTeamID(2)


	def OnTeam3(self) :
		# Need to uncheck other button manually since they aren't in same parent
		# and automatic radiobutton toggling doesn't work
		self.team1button.UnCheck()
		self.team2button.UnCheck()
		GamePlay.SetPlayerMapTeamID(3)


	def OnAutoteam(self) :
		LOG("user pressed autoteam")
		GamePlay.JoinGame(0)
		self.SetPlayButtonsEnabled(False)
		self.playbuttons_locked = True


	def OnSpectate(self) :
		LOG("user pressed spectate")
		if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		GamePlay.JoinGame(-1)
		self.SetPlayButtonsEnabled(False)
		#self.playbuttons_locked = True


	def OnPlay(self) :
		gs = Property.CAccess(Common.gamestatepid)
                if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		goalpid = 0
		# Huffel 28-08-2010: Added mobile respawn support to capture game modes
		# King Of The Hill is Capture-type, so it gets this too
		if gs.gamemode_type == GamePlay.gmtConquest or gs.gamemode_type == GamePlay.gmtCapture :
			goalpid = GamePlay.GetSelectedGoal()

		LOG("user pressed play, goal %x" % goalpid)
		if self.team1button.IsChecked() :
			GamePlay.JoinGame(1, goalpid)
			self.SetPlayButtonsEnabled(False)
			self.playbuttons_locked = True
		elif self.team2button.IsChecked() :
			GamePlay.JoinGame(2, goalpid)
			self.SetPlayButtonsEnabled(False)
			self.playbuttons_locked = True
		elif self.team3button.IsChecked() and Common.FindTeam(3) :
			GamePlay.JoinGame(3, goalpid)
			self.SetPlayButtonsEnabled(False)
			self.playbuttons_locked = True
		else :
			self.OnAutoteam()


	def OnMessageBoxResult( self, result ):
##		        gui.MsgBox( "1", "1", 0 )
		        try:
##		            gui.MsgBox( "2", "2", 0 )
		            if result == MessageBox.Yes:
##		                gui.MsgBox( "3", "3", 0 )
		                self.OnDisconnect()

		        except:
		            print "MPOverview::OnMessageBoxResult::ERROR"

	def onDisconnect( self ):
                if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		self.messageBox.Display( _("Main.ReallyDisconnectMP"), MessageBox.YESNO )

	def OnDisconnect(self) :
		if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		ui.HideDisable(self.window)
		Net.ClientDisconnect()


	def OnMapView(self) :
		if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		self.playermap_open = True
		ui.HideDisable(self.window)
		GamePlay.ShowPlayerMap( True, "Py::MPOverviewMenu::OnMapView(self)" )


	def ShowScores(self) :
		# scores buttonbar should be displayed only in this context.
		# If TAB is pressed, it should be hidden.
		print "teamscreen showscores"
		if self.m_dlgVoteOrdinary.Visible() :
                        self.m_dlgVoteOrdinary.Hide()
		ui.ShowEnable(self.scoreboard)
		self.scoresbuttonbar.Show()
		ui.HideDisable(self.window)
		self.scoreboard_open = True


	def HideScores(self) :
		# close-button from scoreboard is pressed
		ui.HideDisable(self.scoreboard)


	def Visible(self) :
		return self.window.Visible() or self.scoreboard.Visible() or self.playermap_open


	def SetPlayButtonsEnabled(self, enable) :
		if enable :
			# enable play-buttons
			if self.respawn_enabled :
				#if not self.autoteambutton.Enabled() :
				#	self.autoteambutton.Enable()
				if not self.spectatebutton.Enabled() :
					self.spectatebutton.Enable()
				if not self.playbutton.Enabled() :
					self.playbutton.Enable()

			# re-set button states if teamchange lock is active
			self.VerifyPlayButtonsForTeamChange()

		else :
			# disable play-buttons
			#if self.autoteambutton.Enabled() :
			#	self.autoteambutton.Disable()
			if self.spectatebutton.Enabled() :
				self.spectatebutton.Disable()
			if self.playbutton.Enabled() :
				self.playbutton.Disable()


	def VerifyPlayButtonsForTeamChange(self) :
		tid, seconds = self.GetTeamchangeTimer(default.CurrentTime())
		if tid >= 0 :
			# teamchange is locked

			# autoteam button is disabled; other buttons (play + spectate) remain in their current state
			#if self.autoteambutton.Enabled() :
			#	self.autoteambutton.Disable()

			if tid == 0 :
				# player is not in a team, both teams are locked; disable play button
				if self.playbutton.Enabled() :
					self.playbutton.Disable()
		else :
			# no team is locked, enable play buttons
			if self.respawn_enabled and not self.playbuttons_locked :
				#if not self.autoteambutton.Enabled() :
				#	self.autoteambutton.Enable()
				if not self.playbutton.Enabled() :
					self.playbutton.Enable()


	def OnShow(self, wnd) :

		if wnd == self.window.ID :

			self.playbuttons_locked = False
			now = default.CurrentTime()
			self.UpdateTeamButtons(now)

			#if self.teambuttons.Visible() :
			#	self.autoteambutton.Show()
			#else :
				# no teams available
			#	self.autoteambutton.Hide()

			self.no_respawn = False

			self.statusmessage.SetUniText("")
			self.respawntimer.SetUniText("")

			gs = Property.CAccess(Common.gamestatepid)
			serverconfig = Property.CAccess(gs.serverconfig)

			self.missiontitle.SetUniText(_(gs.gamemodename))
			self.maptitle.SetUniText(gs.gamemap_mapname + " / " + _(gs.gamemap_maptitle))
			self.servername.SetUniText(unicode(serverconfig.servername, "latin-1").encode("utf-8"))

			text = _(gs.gamemodedesc)
			if text : text += "\n***\n\n"
			text += Net.GetWelcomeText() # _(gs.gamemap_desc_strid)
			#text = text.replace("\t", "")	# remove tabs from localization xml
			self.overview_text.SetUniText(text)

			#reset playermap cache
			GamePlay.ResetPlayerMapCache()

			# Remember current map mode for later restoration.
			#self.map_mode_to_restore = GamePlay.GetMapMode()
			#LOG( "### mpoverview.py::MPOverviewMenu::OnShow(): remembering map mode %d." % self.map_mode_to_restore )

			# set team map mode
			#LOG( "### mpoverview.py::MPOverviewMenu::OnShow(): setting map mode 1." )
			#LOG( "###" )
			GamePlay.SetMapMode( 1, "Py::MPOverviewMenu::OnShow" )
			# workaround by MD
			self.mpmap.SetUniText("")
			self.mpmap.Hide()
			self.mpmap.Show()
			GamePlay.SetPlayerMapTeamID(0)
			GamePlay.ShowTeamMembers(0)

			# check team buttons appropriately and set initial playermap teamid
			gm = Property.CAccess(shared.gamemain)
			tm = None
			if gm :
				tm = Property.CAccess(gm.team)
			self.team1button.UnCheck()
			self.team2button.UnCheck()
			self.team3button.UnCheck()
			if tm :
				if tm.id == 1 :
					self.team1button.Check()
					GamePlay.SetPlayerMapTeamID(1)
				elif tm.id == 2 :
					self.team2button.Check()
					GamePlay.SetPlayerMapTeamID(2)
				elif tm.id == 3 :
					self.team3button.Check()
					GamePlay.SetPlayerMapTeamID(3)

                                if not self.votebutton.Visible() :
                                        self.votebutton.Enable()
                                        self.votebutton.Show()
			else :
                                if self.votebutton.Visible() :
                                        self.votebutton.Disable()
                                        self.votebutton.Hide()

			self.UpdateEquipButton()

			if not self.terminalmenu :
				self.terminalmenu = self.listenTo("terminallist")

			shared.RegisterTickerWindow(self)

			self.HandleRespawnTimer(now)
			self.SetPlayButtonsEnabled(self.respawn_enabled)

		elif wnd == self.fullscreenmap.ID :
			pass

		elif wnd == self.scoreboard.ID :
			pass

		elif self.terminalmenu and wnd == self.terminalmenu.ID :
			if self.Visible() :
				LOG("terminal show, teamscreen visible")
				self.Disable()
			else :
				LOG("terminal show, teamscreen invisible")



	def OnHide(self, wnd) :
		if wnd == self.window.ID :
			self.mpmap.Hide()

			#if self.playermap_open == False :
			#	GamePlay.SetMapMode(0)
			#	GamePlay.ShowTeamMembers(1)
			#else :
			#	GamePlay.SetMapMode(3)

			if self.terminalmenu and self.terminalmenu.Visible() :
				self.terminalmenu.Hide()

			#if self.map_mode_to_restore != -1 :
			#	LOG( "### mpoverview.py::MPOverviewMenu::OnHide(): restoring map mode %d." % self.map_mode_to_restore )
			#	GamePlay.SetMapMode( self.map_mode_to_restore )
			#else :
			#	LOG( "### mpoverview.py::MPOverviewMenu::OnHide(): no map mode to be restored." )

                        #LOG( "###" )

			self.map_mode_to_restore = -1

			shared.UnregisterTickerWindow( self )

		elif wnd == self.fullscreenmap.ID :
			if self.playermap_open : # and GamePlay.IsPlayerMapActive() :
				GamePlay.ShowPlayerMap( False, "Py::MPOverviewMenu::OnHide" )
				self.playermap_open = False
				if not self.hiding_all :
					ui.ShowEnable(self.window)
					shared.TheMenu.GrabKeyboardAndMouse()

		elif wnd == self.scoreboard.ID :
			if self.scoreboard_open :
				self.scoresbuttonbar.Hide()
				if not self.hiding_all :
					ui.ShowEnable(self.window)
				self.scoreboard_open = False

		elif self.terminalmenu and wnd == self.terminalmenu.ID :
			if self.Visible() :
				LOG("terminal hide, teamscreen visible")
				self.Enable()
			else :
				LOG("terminal hide, teamscreen invisible")

		elif wnd == self.m_dlgVoteOrdinary.ID :
                        if self.playbutton.Enabled() :
                                self.spectatebutton.Enable()
                        self.equipbutton.Enable()
                        self.showscoresbutton.Enable()
                        self.mapview.Enable()
                        self.votebutton.Enable()
                        shared.TheMenu.GrabKeyboardAndMouse()


	def SetStatusMessage(self, msg, timeout = 3000) :
		self.statusmsg_displaytime = default.CurrentTime()
		self.statusmsg_timeout = timeout
		self.statusmsg_active = True
		self.statusmessage.SetUniText(msg)


	def Tick(self, gametime) :
		if self.statusmsg_active and self.statusmsg_timeout and gametime - self.statusmsg_displaytime > self.statusmsg_timeout :
			self.statusmessage.SetUniText("")
			self.statusmsg_active = False

		self.HandleRespawnTimer(gametime)
		self.UpdateTeamButtons(gametime)


	def HandleRespawnTimer(self, gametime) :
		gm = Property.CAccess(shared.gamemain)
		if gm :
			if gm.respawntimer_active :

				gs = Property.CAccess(Common.gamestatepid)
				serverconfig = Property.CAccess(gs.serverconfig)

				elapsed = (gametime - gm.respawntimer_starttime) / 1000
				togo = serverconfig.respawntimer_start + gm.respawntimer_seconds
				if serverconfig.respawntimer_start >= 0 and elapsed < togo :
					if not self.respawntimer.Visible() :
						self.gamebuttons.Hide()
						self.respawntimer.Show()
					seconds = togo - max(0, elapsed)
					self.respawntimer.SetUniText(_("SecondsToRespawn") + " " + str(seconds))
				else :
					if not self.gamebuttons.Visible() :
						self.respawntimer.Hide()
						self.gamebuttons.Show()
						self.SetPlayButtonsEnabled(self.respawn_enabled)
			else :
				if not self.gamebuttons.Visible() :
					self.respawntimer.Hide()
					self.gamebuttons.Show()
					self.SetPlayButtonsEnabled(self.respawn_enabled)


	def EnableRespawn(self, enable) :
		self.respawn_enabled = enable
		LOG("EnableRespawn: %d" % enable)
		if self.window.Visible() :
			LOG("EnableRespawn: setting buttons %d" % enable)
			self.SetPlayButtonsEnabled(self.respawn_enabled)


	def HandleEscape(self) :
		# special escape handling function, called by MainMenu()
		if self.scoreboard_open :
			self.HideScores()
			return True
		return False


	def Close(self) :
		self.hiding_all = True
		if self.scoreboard.Visible() :
			self.HideScores()
		if self.playermap_open :
			self.fullscreenmap.Hide()
		ui.HideDisable(self)
		self.hiding_all = False


	def OnSignal(self, wnd, signal, parm1, parm2) :
		if wnd == self.window.ID :
			if signal == 0 :
				# update team member numbers
				self.UpdateTeamButtons()
			elif signal == 1 :
				# display status message
				if parm1 < len(statusmessages) :
					msg = _(statusmessages[parm1])
					if parm1 == 5 :
						# wait for this round to end
						self.SetStatusMessage(msg, 0)
						# disable play buttons, this is either a rescue or a destroy game mode
						self.EnableRespawn(False)
					else :
						self.SetStatusMessage(msg)
						# enable play buttons again
						self.SetPlayButtonsEnabled(True)


	def UpdateEquipButton(self) :
		# update equip-button state
		enable = False
		gm = Property.CAccess(shared.gamemain)
		if gm :
			if not gm.soldierunit : #or GameUnitSoldier.IsDead(gm.soldierunit) :
				enable = True
		if enable :
			self.equipbutton.Show()
		else :
			self.equipbutton.Hide()


	def UpdateTeamButtons(self, gametime) :
		#
		# update team button texts
		#
		t1pid = Common.FindTeam(1)
		t2pid = Common.FindTeam(2)
		t3pid = Common.FindTeam(3) # only in 3-team game modes (King Of The Hill)
		if not t1pid or not t2pid :
			# no teams available
			if self.teambuttons.Visible() :
				self.teambuttons.Hide()
				self.teamhint.Hide()
		else :
			# a team-based game mode is running, show team selection buttons
			if not self.teambuttons.Visible() :
				self.teambuttons.Show()
				self.teamhint.Show()

			# third team row
			if t3pid and not self.team3row.Visible() :
				self.team3row.Show()
			elif not t3pid and self.team3row.Visible() :
				self.team3row.Hide()
				self.team3button.UnCheck()

			t1name = MsgSys.GetPropertyName(t1pid)
			t2name = MsgSys.GetPropertyName(t2pid)
			if not t1name : t1name = "Team Blue"
			if not t2name : t2name = "Team Red"

			teamstring = _("TeamPlayers")
			t1text = teamstring % { "teamname" : t1name, "teamsize" : GamePlay.TeamSize(t1pid) }
			t2text = teamstring % { "teamname" : t2name, "teamsize" : GamePlay.TeamSize(t2pid) }
			t3text = ""
			if t3pid :
				t3name = MsgSys.GetPropertyName(t3pid)
				if not t3name : t3name = "Team White"
				t3text = teamstring % { "teamname" : t3name, "teamsize" : GamePlay.TeamSize(t3pid) }
			t1enabled = True
			t2enabled = True
			t3enabled = True

			gm = Property.CAccess(shared.gamemain)

			tid, seconds = self.GetTeamchangeTimer(gametime)
			if tid == 1 :
				# player is in team 1, hide team 2 (and team 3) radio button
				t2text += " (%d)" % seconds
				t2enabled = False
				t3text += " (%d)" % seconds
				t3enabled = False
			elif tid == 2 :
				# player is in team 2, hide team 1 (and team 3) radio button
				t1text += " (%d)" % seconds
				t1enabled = False
				t3text += " (%d)" % seconds
				t3enabled = False
			elif tid == 3 :
				# player is in team 3, hide team 1 and team 2 radio buttons
				t1text += " (%d)" % seconds
				t2text += " (%d)" % seconds
				t1enabled = False
				t2enabled = False
			elif tid == 0 :
				# player is not in a team, hide all radio buttons (should be dead code)
				t1text += " (%d)" % seconds
				t2text += " (%d)" % seconds
				t3text += " (%d)" % seconds
				t1enabled = False
				t2enabled = False
				t3enabled = False
			else :
				# no teamchange timer is running

				#
				# autoteam checking
				#

				if gm :
					#
					# compute teamsizes
					#

					t1size = GamePlay.TeamSize(t1pid)
					t2size = GamePlay.TeamSize(t2pid)
					# exclude self
					if gm.team == t1pid : t1size -= 1
					elif gm.team == t2pid : t2size -= 1

					#
					# disable teams which are not allowed to change to
					#

					gs = Property.CAccess(Common.gamestatepid)
					serverconfig = Property.CAccess(gs.serverconfig)

					if serverconfig.autoteam == 0 :
						# autoteam is disabled, enable both radio buttons
						# (do nothing because t1enabled + t2enabled are already set to enable)
						pass
					else :
						# autoteam is enabled (set to 1 or 2)
						if not gm.team or gm.soldierunit :
							# we have just joined the server, or, we are still alive and playing.
							# check for too big difference, and prevent joining the larger team.
                                                        # Huffel: added SetPlayerMapTeamID so players can choose spawn flag when forced in a team by teambalance
							if t1size - t2size >= serverconfig.autoteam :
								t1enabled = False
                                                		GamePlay.SetPlayerMapTeamID(2) 
							elif t2size - t1size >= serverconfig.autoteam :
								t2enabled = False
								GamePlay.SetPlayerMapTeamID(1)

					#
					# check death-autoteam only if player is dead
					#
					if serverconfig.force_autoteam_on_death_diff and (gm.team and not gm.soldierunit) :
						# we are dead: enforce autoteam if team size difference is too big
						diff = abs(t1size - t2size)
						if diff > serverconfig.force_autoteam_on_death_diff :
							if t1size > t2size :
								t1enabled = False
							else :
								t2enabled = False

			#
			# set/unset team buttons
			#
			buttons = [ (self.team1button, t1enabled), (self.team2button, t2enabled) ]
			if t3pid :
				buttons.append( (self.team3button, t3enabled) )

			for button, enabled in buttons :
				if enabled :
					button.EnableRendering()
				else :
					button.DisableRendering()

			# a hidden team button must not stay checked; if only one team button is shown, enforce it to be checked
			shown = [ button for button, enabled in buttons if enabled ]
			if shown :
				for button, enabled in buttons :
					if not enabled :
						button.UnCheck()
				if len(shown) == 1 :
					shown[0].Check()

			self.team1text.SetUniText(t1text)
			self.team2text.SetUniText(t2text)
			if t3pid :
				self.team3text.SetUniText(t3text)

			# reflect autoteam button state
			self.VerifyPlayButtonsForTeamChange()

		#
		# update timelimit display
		#
		if self.original_timer.Visible() and not self.timelimit.Visible() :
			self.timelimit.Show()
		elif not self.original_timer.Visible() and self.timelimit.Visible() :
			self.timelimit.Hide()
		if self.timelimit.Visible() :
			self.timelimit.SetUniText(self.original_timer.GetUniText())


	def GetTeamchangeTimer(self, gametime) :
		# returns:
		# tid: the tid of the team to be locked for joining, or -1 if team is not locked
		# seconds: number of seconds to remain locked

		seconds = 0
		tid = -1

		gm = Property.CAccess(shared.gamemain)
		if gm and gm.teamchange_locked :

			gs = Property.CAccess(Common.gamestatepid)
			serverconfig = Property.CAccess(gs.serverconfig)

			elapsed = (gametime - gm.teamchange_time) / 1000
			togo = serverconfig.teamchange_disable_time
			if elapsed < togo :
				seconds = togo - max(0, elapsed)
				tid = 0
				tm = Property.CAccess(gm.team)
				if tm :
					tid = tm.id

		return tid, seconds


	def EquipSoldier(self) :
		terminalpid = MsgSys.GetPropertyID(Common.folders.Items, "Startup Terminal")
		Terminal.VirtualTerminalLogin(terminalpid, shared.gamemain)

	def ShowVoteScreen(self) :
                gm = Property.CAccess(shared.gamemain)
                if gm :
                        tm = Property.CAccess(gm.team)
			# only players with teams can vote (e.g. commander vote)
                        if tm :
                                self.m_dlgVoteOrdinary.Show()
                                self.m_dlgVoteOrdinary.SetCallbackMenu( self )
                                self.spectatebutton.Disable()
                                self.equipbutton.Disable()
                                self.showscoresbutton.Disable()
                                self.mapview.Disable()
                                self.votebutton.Disable()
