# Speech Marker - A speech highlighting tool for NVDA.
# Copyright (C) 2026 Arkam Shakil
#
# Author: Arkam Shakil
# Email: arkamshakil@gmail.com
# LinkedIn: https://linkedin.com/in/arkam-shakil
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published
# by the Free Software Foundation, either version 3 of the License,
# or (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.
# See the GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program. If not, see https://www.gnu.org/licenses/.
#
# SPDX-License-Identifier: GPL-3.0-or-later

import api
import braille
import config
import globalPluginHandler
import globalVars
import gui
from gui.settingsDialogs import NVDASettingsDialog
from logHandler import log
from scriptHandler import script
import speechViewer
import tones
import ui
from winAPI.sessionTracking import isLockScreenModeActive
import wx

from .highlight import TextHighlighter
from .configuration import (
    BACKGROUND, BOTH, CLEAR_TONE, COMMANDS, DIAGNOSTICS, GESTURE_PREFIX, LOCATIONS, MESSAGES,
    OFF_TONE, OFF_TONE_DELAY_MS, OFF_TONE_END, ON_TONE, OUTLINE, SECTION, SPEAK_ON_DEMAND,
    SPEECH, TITLE, TONE,
)
from .preferences import CONFIG_SPEC, HighlighterSettingsPanel, settings


def _command(name):
    key, description = COMMANDS[name]
    return script(
        description=description.format(name=TITLE), category=TITLE,
        gesture=GESTURE_PREFIX + key, speakOnDemand=SPEAK_ON_DEMAND,
    )


def _viewerFrame():
    """Return the live built-in viewer, if NVDA's internal frame is available."""
    # Speech Viewer has no public API for its window or the text it displays.
    frame = getattr(speechViewer, "_guiFrame", None)
    if speechViewer.isActive and frame and not frame.IsBeingDeleted():
        return frame
    return None


class GlobalPlugin(globalPluginHandler.GlobalPlugin):
    def __init__(self):
        super().__init__()
        self._frame = None
        self._highlighter = None
        self._openedViewer = False
        self._tray = None
        self._menuItem = None
        self._offTone = None
        if not globalVars.appArgs.secure:
            config.conf.spec[SECTION] = CONFIG_SPEC
            NVDASettingsDialog.categoryClasses.append(HighlighterSettingsPanel)
            self._tray = gui.mainFrame.sysTrayIcon
            self._menuItem = self._tray.toolsMenu.AppendCheckItem(wx.ID_ANY, TITLE)
            self._tray.Bind(wx.EVT_MENU, self._onMenu, self._menuItem)

    def terminate(self):
        try:
            self._deactivate()
        finally:
            if self._menuItem is not None:
                NVDASettingsDialog.categoryClasses.remove(HighlighterSettingsPanel)
                self._tray.Unbind(wx.EVT_MENU, handler=self._onMenu, source=self._menuItem)
                self._tray.toolsMenu.DestroyItem(self._menuItem)
                self._menuItem = None
            super().terminate()

    def _isActive(self):
        return (
            self._frame is not None
            and self._frame is _viewerFrame()
            and not isLockScreenModeActive()
        )

    def getScript(self, gesture):
        if globalVars.appArgs.secure or isLockScreenModeActive():
            return None
        handler = super().getScript(gesture)
        if handler == self.script_toggleViewer or self._isActive():
            return handler
        return None

    def _onMenu(self, event):
        self.script_toggleViewer(None)

    @_command("viewer")
    def script_toggleViewer(self, gesture):
        if globalVars.appArgs.secure or isLockScreenModeActive():
            return
        if self._frame is not None:
            self._deactivate()
            ui.message(MESSAGES["viewerOff"].format(name=TITLE))
            return

        frame = None
        openedViewer = not speechViewer.isActive
        try:
            if openedViewer:
                speechViewer.activate()
            frame = _viewerFrame()
            if frame is None:
                raise RuntimeError(DIAGNOSTICS["missingFrame"])
            self._frame = frame
            self._openedViewer = openedViewer
            self._highlighter = TextHighlighter(frame.textCtrl)
            frame.Bind(wx.EVT_WINDOW_DESTROY, self._onViewerDestroyed, id=frame.GetId())
        except Exception:
            log.exception(DIAGNOSTICS["activate"], TITLE)
            try:
                if self._frame is not None:
                    self._deactivate()
                elif openedViewer and speechViewer.isActive:
                    speechViewer.deactivate()
            except Exception:
                log.exception(DIAGNOSTICS["reset"], TITLE)
            ui.message(MESSAGES["viewerError"].format(name=TITLE))
            return
        self._menuItem.Check(True)
        ui.message(MESSAGES["viewerOn"].format(name=TITLE))

    def _clearActivation(self):
        if self._offTone is not None:
            self._offTone.Stop()
            self._offTone = None
        self._frame = None
        self._highlighter = None
        self._openedViewer = False
        if self._menuItem is not None:
            self._menuItem.Check(False)

    def _onViewerDestroyed(self, event):
        self._clearActivation()
        event.Skip()

    def _deactivate(self):
        frame = self._frame
        highlighter = self._highlighter
        openedViewer = self._openedViewer
        self._clearActivation()
        if frame is None or frame is not _viewerFrame():
            return
        frame.Unbind(wx.EVT_WINDOW_DESTROY, handler=self._onViewerDestroyed, id=frame.GetId())
        if highlighter is not None:
            highlighter.detach(restore=not openedViewer)
        if openedViewer:
            speechViewer.deactivate()

    @_command("highlight")
    def script_toggleHighlight(self, gesture):
        if not self._isActive():
            return
        prefs = settings()
        enabled = prefs["enabled"] = not prefs["enabled"]
        feedback = prefs["feedback"]
        if self._offTone is not None:
            self._offTone.Stop()
            self._offTone = None
        if feedback in (TONE, BOTH):
            if enabled:
                tones.beep(*ON_TONE)
            else:
                tones.beep(*OFF_TONE)
                self._offTone = wx.CallLater(OFF_TONE_DELAY_MS, self._playOffTone)
        if feedback in (SPEECH, BOTH):
            ui.message(MESSAGES["highlightOn" if enabled else "highlightOff"])

    def _playOffTone(self):
        self._offTone = None
        if self._isActive():
            tones.beep(*OFF_TONE_END)

    @_command("style")
    def script_switchStyle(self, gesture):
        if not self._isActive():
            return
        prefs = settings()
        prefs["style"] = OUTLINE if prefs["style"] == BACKGROUND else BACKGROUND
        ui.message(MESSAGES[prefs["style"]])

    @_command("copy")
    def script_copyTranscript(self, gesture):
        if not self._isActive():
            return
        transcript = self._frame.textCtrl.GetValue()
        if not transcript:
            ui.message(MESSAGES["empty"])
        elif api.copyToClip(transcript):
            ui.message(MESSAGES["copied"])
        else:
            ui.message(MESSAGES["copyError"])

    @_command("clear")
    def script_clearTranscript(self, gesture):
        if not self._isActive():
            return
        self._frame.textCtrl.Clear()
        # A spoken confirmation would be captured as the first line of the new transcript.
        tones.beep(*CLEAR_TONE)
        braille.handler.message(MESSAGES["cleared"])

    def _move(self, horizontal, vertical):
        if not self._isActive():
            return
        frame = self._frame
        display = wx.Display.GetFromWindow(frame)
        work = wx.Display(0 if display == wx.NOT_FOUND else display).GetClientArea()
        start = frame.GetPosition()
        x, y = start
        width, height = frame.GetSize()
        right = work.x + max(0, work.width - width)
        bottom = work.y + max(0, work.height - height)
        if horizontal:
            x = work.x if horizontal < 0 else right
            y = min(max(y, work.y), bottom)
        else:
            y = work.y if vertical < 0 else bottom
            x = min(max(x, work.x), right)
        position = wx.Point(x, y)
        if position != start:
            frame.SetPosition(position)
        row = vertical
        if not row and work.y != bottom:
            row = -1 if y == work.y else 1 if y == bottom else 0
        col = horizontal
        if not col and work.x != right:
            col = -1 if x == work.x else 1 if x == right else 0
        location = LOCATIONS[row, col]
        message = MESSAGES["already" if position == start else "moved"]
        ui.message(message.format(location=location))

    @_command("left")
    def script_moveLeft(self, gesture):
        self._move(-1, 0)

    @_command("right")
    def script_moveRight(self, gesture):
        self._move(1, 0)

    @_command("up")
    def script_moveTop(self, gesture):
        self._move(0, -1)

    @_command("down")
    def script_moveBottom(self, gesture):
        self._move(0, 1)
