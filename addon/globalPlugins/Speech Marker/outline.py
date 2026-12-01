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

from bisect import bisect_right
import ctypes
from ctypes import wintypes
from dataclasses import dataclass

from logHandler import log
import wx

from .configuration import DIAGNOSTICS, OUTLINE_CLEARANCE, OUTLINE_CORNER_RADIUS

EM_GETLINECOUNT = 0x00BA
EM_LINEINDEX = 0x00BB
EM_GETFIRSTVISIBLELINE = 0x00CE
EM_LINESCROLL = 0x00B6
EM_SCROLL = 0x00B5
EM_EXLINEFROMCHAR = 0x0436  # Richedit.h defines this as WM_USER + 54.
WM_PAINT = 0x000F
WM_NCDESTROY = 0x0082
WM_KEYDOWN = 0x0100
WM_HSCROLL = 0x0114
WM_VSCROLL = 0x0115
WM_MOUSEWHEEL = 0x020A
WM_MOUSEHWHEEL = 0x020E
SCROLL_MESSAGES = {EM_LINESCROLL, EM_SCROLL, WM_HSCROLL, WM_VSCROLL, WM_MOUSEWHEEL, WM_MOUSEHWHEEL}
NAVIGATION_KEYS = range(0x21, 0x29)  # Page Up, Page Down, End, Home and arrows.
TENTHS_MM_PER_DIP = 254 / 96  # wx.TextAttr paragraph measurements use tenths of a millimeter.

# Keep pointer-sized parameters on both 32-bit and 64-bit NVDA.
UINT_PTR = ctypes.c_size_t
WND_ARGS = (wintypes.HWND, wintypes.UINT, wintypes.WPARAM, wintypes.LPARAM)
SUBCLASS_PROC = ctypes.WINFUNCTYPE(wintypes.LPARAM, *WND_ARGS, UINT_PTR, UINT_PTR)
_send = ctypes.WinDLL("user32").SendMessageW
_send.argtypes = WND_ARGS
_send.restype = wintypes.LPARAM
_common = ctypes.WinDLL("comctl32")
_common.SetWindowSubclass.argtypes = (wintypes.HWND, SUBCLASS_PROC, UINT_PTR, UINT_PTR)
_common.SetWindowSubclass.restype = wintypes.BOOL
_common.RemoveWindowSubclass.argtypes = (wintypes.HWND, SUBCLASS_PROC, UINT_PTR)
_common.RemoveWindowSubclass.restype = wintypes.BOOL
_common.DefSubclassProc.argtypes = WND_ARGS
_common.DefSubclassProc.restype = wintypes.LPARAM


@dataclass(frozen=True)
class Outline:
    start: int
    end: int
    colour: wx.Colour
    stroke: int
    horizontalPadding: int
    verticalPadding: int

    @property
    def paragraphSpacing(self):
        return self.verticalPadding + self.stroke + OUTLINE_CLEARANCE

    def paragraphStyle(self):
        inset = self.horizontalPadding + self.stroke + OUTLINE_CLEARANCE
        return paragraphStyle(inset, self.paragraphSpacing)


def paragraphStyle(inset, spacing):
    attr = wx.TextAttr()
    attr.SetLeftIndent(round(inset * TENTHS_MM_PER_DIP))
    attr.SetRightIndent(round(inset * TENTHS_MM_PER_DIP))
    attr.SetParagraphSpacingBefore(round(spacing * TENTHS_MM_PER_DIP))
    attr.SetParagraphSpacingAfter(round(spacing * TENTHS_MM_PER_DIP))
    return attr


class OutlineRenderer:
    def __init__(self, text):
        self.text = text
        self._hwnd = text.GetHandle()
        self._proc = None
        self._outlines: list[Outline] = []

    def append(self, outline):
        if not self._installPaintHook():
            return False
        self.text.SetStyle(outline.start, outline.end, outline.paragraphStyle())
        self._outlines.append(outline)
        self.text.Refresh()
        return True

    def clear(self):
        self._outlines.clear()
        self.text.Refresh()

    def detach(self):
        self._removePaintHook()

    def _installPaintHook(self):
        if self._proc is None:
            proc = SUBCLASS_PROC(self._windowProc)
            if not _common.SetWindowSubclass(self._hwnd, proc, id(self), 0):
                log.error(DIAGNOSTICS["attachOutline"])
                return False
            self._proc = proc
        return True

    def _removePaintHook(self):
        if self._proc is not None:
            _common.RemoveWindowSubclass(self._hwnd, self._proc, id(self))
            self._proc = None

    def _windowProc(self, hwnd, message, wParam, lParam, subclassId, refData):
        if message == WM_NCDESTROY:
            # Retain the callback until this invocation has returned to Windows.
            proc = self._proc
            _common.RemoveWindowSubclass(hwnd, proc, subclassId)
            self._proc = None
            return _common.DefSubclassProc(hwnd, message, wParam, lParam)
        result = _common.DefSubclassProc(hwnd, message, wParam, lParam)
        try:
            if self._outlines and message == WM_PAINT:
                self._paint(wx.ClientDC(self.text))
            elif self._outlines and (
                message in SCROLL_MESSAGES or (message == WM_KEYDOWN and wParam in NAVIGATION_KEYS)
            ):
                self.text.Refresh()
        except Exception:
            log.exception(DIAGNOSTICS["paintOutline"])
        return result

    def _paint(self, dc):
        dc.SetFont(self.text.GetFont())
        dc.SetBrush(wx.TRANSPARENT_BRUSH)
        size = self.text.GetClientSize()
        firstLine = _send(self._hwnd, EM_GETFIRSTVISIBLELINE, 0, 0)
        lineCount = _send(self._hwnd, EM_GETLINECOUNT, 0, 0)
        visibleStart = _send(self._hwnd, EM_LINEINDEX, firstLine, 0)
        visibleEnd = self.text.GetLastPosition()
        for line in range(firstLine, lineCount):
            start = _send(self._hwnd, EM_LINEINDEX, line, 0)
            if start < 0:
                break
            if self.text.PositionToCoords(start).y >= size.height:
                visibleEnd = start
                break
        first = bisect_right(self._outlines, visibleStart, key=lambda outline: outline.end)
        for index in range(first, len(self._outlines)):
            outline = self._outlines[index]
            if outline.start >= visibleEnd:
                break
            self._drawOutline(dc, outline, size.width)

    def _drawOutline(self, dc, outline, clientWidth):
        begin = self.text.PositionToCoords(outline.start)
        last = self.text.PositionToCoords(outline.end - 1)
        finish = self.text.PositionToCoords(outline.end)
        stroke = max(1, self.text.FromDIP(outline.stroke))
        halfStroke = (stroke + 1) // 2
        xPad = self.text.FromDIP(outline.horizontalPadding) + halfStroke
        yPad = self.text.FromDIP(outline.verticalPadding) + halfStroke
        if last.y != begin.y:
            # Keep a single rectangular box around a wrapped utterance. Its right
            # side uses the available text width, so it stays stable during scrolling.
            left = begin.x - xPad
            right = clientWidth - self.text.FromDIP(OUTLINE_CLEARANCE) - halfStroke
        else:
            if finish.y != last.y:
                tail = self.text.GetRange(outline.start, outline.end)[-1:]
                finish.x = last.x + dc.GetTextExtent(tail).width
            left = min(begin.x, finish.x) - xPad
            right = max(begin.x, finish.x) + xPad
        left = max(halfStroke, left)
        right = min(clientWidth - halfStroke, right)
        if right > left:
            top = self._glyphLineTop(outline.start, begin.y, outline) - yPad
            bottom = self._glyphLineTop(outline.end - 1, last.y, outline) + self.text.GetCharHeight() + yPad
            dc.SetPen(wx.Pen(outline.colour, stroke))
            dc.DrawRoundedRectangle(
                left, top, right - left, bottom - top, self.text.FromDIP(OUTLINE_CORNER_RADIUS),
            )

    def _glyphLineTop(self, position, nativeY, outline):
        # EM_POSFROMCHAR reports the start of the paragraph's layout area on
        # its first row. Rich Edit draws the glyphs after the paragraph's
        # space-before. Continuation rows already include it in their y values.
        line = _send(self._hwnd, EM_EXLINEFROMCHAR, 0, position)
        start = _send(self._hwnd, EM_LINEINDEX, line, 0)
        if start == 0 or (start > 0 and self.text.GetRange(start - 1, start) == "\n"):
            return nativeY + self.text.FromDIP(outline.paragraphSpacing)
        return nativeY

