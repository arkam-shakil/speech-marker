"""Apply the active preferences only to newly appended Speech Viewer text."""

import wx

from .configuration import BACKGROUND, OUTLINE
from .outline import Outline, OutlineRenderer, paragraphStyle
from .preferences import color, settings


class TextHighlighter:
    def __init__(self, text):
        self.text = text
        self._initialEnd = self._end = text.GetLastPosition()
        self._normal = wx.TextAttr(text.GetForegroundColour(), text.GetBackgroundColour())
        self._hasBackground = False
        self._hasOutlineLayout = False
        self._renderer = OutlineRenderer(text)
        text.Bind(wx.EVT_TEXT, self._onSpeechText)

    def detach(self, restore):
        self.text.Unbind(wx.EVT_TEXT, handler=self._onSpeechText)
        self._renderer.detach()
        if restore and self._initialEnd < self._end:
            if self._hasBackground:
                self.text.SetStyle(self._initialEnd, self._end, self._normal)
            if self._hasOutlineLayout:
                self.text.SetStyle(self._initialEnd, self._end, paragraphStyle(0, 0))
            self.text.Refresh()

    def _onSpeechText(self, event):
        event.Skip()
        start, end = self._end, self.text.GetLastPosition()
        self._end = end
        if end <= start:
            # SetStyle can fire EVT_TEXT without changing the length. A shorter
            # transcript means NVDA cleared the native viewer, e.g. at lock.
            if end < start:
                self._initialEnd = end
                self._renderer.clear()
            return

        prefs = settings()
        activeStyle = prefs["style"] if prefs["enabled"] else None
        if activeStyle == BACKGROUND:
            attr = wx.TextAttr(color(prefs, "textColor"), color(prefs, "backgroundColor"))
            self.text.SetStyle(start, end, attr)
            self._hasBackground = True
        elif self._hasBackground:
            # Rich Edit can inherit the colors of the preceding text when appending.
            self.text.SetStyle(start, end, self._normal)

        if activeStyle == OUTLINE:
            added = self.text.GetRange(start, end)
            # Trailing whitespace occupies one UTF-16 unit per character. All
            # other offsets come directly from the native control.
            contentEnd = end - (len(added) - len(added.rstrip()))
            if contentEnd > start and self._renderer.append(Outline(
                start, contentEnd, color(prefs, "outlineColor"), prefs["outlineThickness"],
                prefs["horizontalPadding"], prefs["verticalPadding"],
            )):
                self._hasOutlineLayout = True
                return
        if self._hasOutlineLayout:
            # The empty paragraph at the insertion point can inherit paragraph formatting.
            self.text.SetStyle(start, max(start, end - 1), paragraphStyle(0, 0))
