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

from gettext import gettext as _

SECTION = "speechViewerHighlighter"
TITLE = _("Speech Marker")
SPEAK_ON_DEMAND = True
ON_TONE = (440, 200)
OFF_TONE = (220, 100)
OFF_TONE_DELAY_MS = 200
OFF_TONE_END = (300, 200)
CLEAR_TONE = (520, 80)
OUTLINE_CLEARANCE = 2  # DIPs between the outside of the box and nearby content.
OUTLINE_CORNER_RADIUS = 3  # DIPs.

BACKGROUND, OUTLINE = "background", "outline"
TONE, SPEECH, BOTH, NONE = "tone", "speech", "both", "none"
STYLES = {BACKGROUND: _("Text background"), OUTLINE: _("Text outline")}
FEEDBACK = {TONE: _("Tone"), SPEECH: _("Speech"), BOTH: _("Speech and tone"), NONE: _("None")}
DEFAULT_STYLE = BACKGROUND
DEFAULT_FEEDBACK = TONE
DEFAULT_ENABLED = True
HEX_COLOR_PATTERN = r"#[0-9A-Fa-f]{6}"
HIGHLIGHT_RED = "#E10E29"
COLORS = {
    "textColor": (_("Highlighted text color (#RRGGBB)"), "#FFFFFF"),
    "backgroundColor": (_("Highlight background color (#RRGGBB)"), HIGHLIGHT_RED),
    "outlineColor": (_("Outline color (#RRGGBB)"), HIGHLIGHT_RED),
}
# Each size entry holds its label, minimum, maximum, and default in DIPs.
OUTLINE_SIZES = {
    "outlineThickness": (_("Outline thickness (pixels at 100% scaling)"), 1, 8, 3),
    "horizontalPadding": (_("Horizontal outline padding (pixels at 100% scaling)"), 2, 16, 6),
    "verticalPadding": (_("Vertical outline padding (pixels at 100% scaling)"), 2, 10, 3),
}
SETTINGS_TEXT = {
    "style": _("Highlight style"),
    "feedback": _("Feedback when turning highlighting on or off"),
    "invalidColor": _("Enter a color in #RRGGBB format, such as {example}."),
}

GESTURE_PREFIX = "kb:windows+alt+"
COMMANDS = {
    "viewer": ("j", _("Toggle {name}")),
    "highlight": ("h", _("Toggle the Speech Viewer highlight")),
    "style": ("s", _("Switch between background and outline highlight")),
    "copy": ("c", _("Copy all Speech Viewer text to the clipboard")),
    "clear": ("delete", _("Clear all Speech Viewer text")),
    "left": ("leftArrow", _("Move Speech Viewer to the left edge")),
    "right": ("rightArrow", _("Move Speech Viewer to the right edge")),
    "up": ("upArrow", _("Move Speech Viewer to the top edge")),
    "down": ("downArrow", _("Move Speech Viewer to the bottom edge")),
}
MESSAGES = {
    "viewerOn": _("{name} on"),
    "viewerOff": _("{name} off"),
    "viewerError": _("Could not start {name}"),
    "highlightOn": _("Speech Viewer highlight on"),
    "highlightOff": _("Speech Viewer highlight off"),
    "outline": _("Speech Viewer outline highlight"),
    "background": _("Speech Viewer background highlight"),
    "empty": _("Speech Viewer is empty"),
    "copied": _("Speech Viewer text copied"),
    "copyError": _("Could not copy Speech Viewer text"),
    "cleared": _("Speech Viewer cleared"),
    "already": _("Speech Viewer is already at the {location}"),
    "moved": _("Speech Viewer moved to the {location}"),
}
LOCATIONS = {
    (-1, -1): _("top-left corner"), (-1, 0): _("top edge"), (-1, 1): _("top-right corner"),
    (0, -1): _("left edge"), (0, 1): _("right edge"),
    (1, -1): _("bottom-left corner"), (1, 0): _("bottom edge"), (1, 1): _("bottom-right corner"),
}
DIAGNOSTICS = {
    "missingFrame": "Speech Viewer frame is unavailable",
    "activate": "Could not activate %s",
    "reset": "Could not reset %s",
    "attachOutline": "Could not attach the Speech Viewer outline renderer",
    "paintOutline": "Could not paint the Speech Viewer text outline",
}
