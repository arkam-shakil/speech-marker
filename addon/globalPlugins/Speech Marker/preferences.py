"""Settings for highlighting new Speech Viewer text."""

import re

import config
from gui import guiHelper
from gui.settingsDialogs import SettingsPanel
import wx

from .configuration import (
    COLORS, DEFAULT_ENABLED, DEFAULT_FEEDBACK, DEFAULT_STYLE, FEEDBACK, HEX_COLOR_PATTERN,
    OUTLINE_SIZES, SECTION, SETTINGS_TEXT, STYLES, TITLE,
)


def _option(choices, default):
    return f"option({', '.join(map(repr, choices))}, default={default!r})"


CONFIG_SPEC = {
    "enabled": f"boolean(default={DEFAULT_ENABLED})",
    "style": _option(STYLES, DEFAULT_STYLE),
    "feedback": _option(FEEDBACK, DEFAULT_FEEDBACK),
    **{key: f"string(default={value!r})" for key, (_, value) in COLORS.items()},
    **{
        key: f"integer(min={minimum}, max={maximum}, default={default})"
        for key, (_, minimum, maximum, default) in OUTLINE_SIZES.items()
    },
}


def settings():
    return config.conf[SECTION]


def validColor(value):
    return re.fullmatch(HEX_COLOR_PATTERN, value) is not None


def color(preferences, key):
    value = preferences[key]
    return wx.Colour(value if validColor(value) else COLORS[key][1])


class HighlighterSettingsPanel(SettingsPanel):
    title = TITLE

    def makeSettings(self, settingsSizer):
        prefs = settings()
        helper = guiHelper.BoxSizerHelper(self, sizer=settingsSizer)
        self.style = helper.addLabeledControl(SETTINGS_TEXT["style"], wx.Choice, choices=list(STYLES.values()))
        self.style.SetSelection(list(STYLES).index(prefs["style"]))
        self.colors = {}
        for key, (label, _) in COLORS.items():
            default = color(prefs, key).GetAsString(wx.C2S_HTML_SYNTAX)
            self.colors[key] = helper.addLabeledControl(label, wx.TextCtrl, value=default)
        self.sizes = {
            key: helper.addLabeledControl(label, wx.SpinCtrl, min=minimum, max=maximum, initial=prefs[key])
            for key, (label, minimum, maximum, _) in OUTLINE_SIZES.items()
        }
        self.feedback = helper.addLabeledControl(
            SETTINGS_TEXT["feedback"], wx.Choice, choices=list(FEEDBACK.values()),
        )
        self.feedback.SetSelection(list(FEEDBACK).index(prefs["feedback"]))

    def isValid(self):
        for key, control in self.colors.items():
            if not validColor(control.GetValue().strip()):
                self._validationErrorMessageBox(
                    SETTINGS_TEXT["invalidColor"].format(example=COLORS[key][1]), COLORS[key][0],
                )
                return False
        return True

    def onSave(self):
        prefs = settings()
        prefs["style"] = list(STYLES)[self.style.GetSelection()]
        for key, control in self.colors.items():
            prefs[key] = control.GetValue().strip().upper()
        for key, control in self.sizes.items():
            prefs[key] = control.GetValue()
        prefs["feedback"] = list(FEEDBACK)[self.feedback.GetSelection()]
