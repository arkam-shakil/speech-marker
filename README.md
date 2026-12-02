# Speech Marker

**An NVDA add-on to complement [AxLens](https://ax-lens.web.app)**

Speech Marker enhances NVDA's built-in Speech Viewer with visual highlighting, positioning controls, and transcript management.

It is designed to make screen reader output easier to identify, review, and work with, particularly during accessibility testing and documentation.

[![NVDA](https://img.shields.io/badge/Platform-NVDA-blue)](https://www.nvaccess.org/)
[![License](https://img.shields.io/badge/License-MIT-green.svg)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-informational)](https://github.com/arkam-shakil/speech-marker/releases)

**Repository:** [github.com/arkam-shakil/speech-marker](https://github.com/arkam-shakil/speech-marker)

---

## The idea behind Speech Marker

Accessibility testing is not just about identifying barriers. It is also about documenting them, presenting evidence, and communicating findings in a way that developers, designers, and other stakeholders can understand.

For screen reader and keyboard accessibility testers, this process can sometimes introduce an unnecessary dependency.

A tester may independently identify an accessibility issue using a screen reader, but documenting that issue can involve additional steps. Someone may need to capture a screenshot, highlight the affected webpage element, and present the corresponding screen reader output in a way that clearly demonstrates the problem.

This creates a gap between being able to test independently and being able to document findings independently.

**Independence shouldn't end at testing. It should extend to documentation and reporting.**

That is one of the ideas behind [AxLens](https://ax-lens.web.app), an accessibility testing companion developed to help testers capture screenshots and highlight webpage elements without relying on someone else to prepare the visual evidence.

Speech Marker extends this idea to another part of the process: the screen reader output itself.

It enhances NVDA's Speech Viewer, making newly spoken content easier to distinguish and giving testers more control over how that output is presented and managed.

The intention is straightforward: make it easier to work with the evidence generated during accessibility testing, without introducing another complicated workflow.

## Why Speech Marker?

NVDA already includes a built-in Speech Viewer. It displays the text NVDA sends to speech, which makes it particularly useful for testing, debugging, and reviewing screen reader output.

However, when a transcript grows, identifying the latest announcement or locating a particular piece of output can become less convenient.

Speech Marker builds on the existing Speech Viewer rather than introducing a separate speech log or replacing an NVDA feature.

It adds a set of practical controls around the viewer:

- Highlight newly appended speech.
- Choose between background and outline highlighting.
- Customise colours, outline thickness, and spacing.
- Position the viewer along the edges of the screen.
- Copy the complete transcript, including content outside the visible area.
- Clear the transcript without closing the viewer.

The focus is not on adding as many features as possible. It is on making the existing Speech Viewer more useful in the workflows where its output matters.

## Features

### 1. Highlight newly spoken content

Speech Marker can visually highlight new speech as it is added to the Speech Viewer.

This helps distinguish the latest announcement from previously displayed content, particularly when the viewer contains a long transcript.

Highlighting can be enabled or disabled at any time.

Importantly, Speech Marker applies highlighting to newly appended speech. It does not attempt to reformat the entire existing transcript whenever the setting changes.

There are two available highlighting styles.

**Text background**

Applies configurable foreground and background colours to newly added speech.

**Text outline**

Draws an outline around each new announcement. The outline provides additional visual separation without relying on a filled background.

It supports wrapped announcements and includes configurable horizontal and vertical padding, outline thickness, and colour.

The outline renderer is designed to keep the announcement visually grouped, including when it spans multiple lines.

### 2. Configurable appearance

Speech Marker provides a dedicated settings panel within NVDA.

You can customise:

| Setting | Description |
| --- | --- |
| Highlight style | Choose between text background and text outline. |
| Highlighted text colour | Set the foreground colour used by background highlighting. |
| Background colour | Set the background colour used by background highlighting. |
| Outline colour | Choose the colour of the outline. |
| Outline thickness | Adjust the thickness of the outline. |
| Horizontal padding | Control the horizontal spacing around outlined text. |
| Vertical padding | Control the vertical spacing around outlined text. |
| Toggle feedback | Choose how highlighting changes are confirmed. |

Colours use six-digit hexadecimal notation, such as `#E10E29`.

The available feedback options are:

- Tone
- Speech
- Speech and tone
- None

The settings are stored through NVDA's configuration system, so preferences can persist across NVDA sessions.

### 3. Speech Viewer positioning

Speech Marker provides keyboard commands to move the Speech Viewer towards the edges of the monitor.

You can move it to the:

- Left edge
- Right edge
- Top edge
- Bottom edge

The positioning logic also accounts for corners. NVDA announces the resulting position, such as the top-left corner or bottom-right corner.

If the viewer is already at the requested position, NVDA announces that as well.

This is particularly useful when arranging the Speech Viewer alongside a browser, testing tool, or other application.

### 4. Transcript management

Speech Marker includes two commands for working with the Speech Viewer transcript.

**Copy transcript**

Copies the complete transcript to the Windows clipboard, including text that is currently outside the visible portion of the viewer.

**Clear transcript**

Clears the existing transcript without closing the Speech Viewer.

The clear command uses a tone and braille message for confirmation rather than a spoken announcement. This is intentional: a spoken confirmation would itself be captured by the Speech Viewer and become the first entry in the newly cleared transcript.

### 5. Integrated workflow

Speech Marker can be used independently or alongside [AxLens](https://ax-lens.web.app).

[AxLens](https://ax-lens.web.app) helps capture and highlight affected webpage elements. Speech Marker helps identify and manage the corresponding screen reader output.

Together, they bring two perspectives of an accessibility finding into the same documentation workflow:

- The visual perspective: the affected webpage element.
- The screen reader perspective: the corresponding speech output.

Neither add-on requires the other to function. They simply complement each other.

---

## Keyboard shortcuts

The following are the default keyboard shortcuts.

| Shortcut | Action |
| --- | --- |
| `Windows + Alt + J` | Start or end a Speech Marker session. |
| `Windows + Alt + H` | Toggle highlighting of new speech. |
| `Windows + Alt + S` | Switch between background and outline highlighting. |
| `Windows + Alt + C` | Copy the complete Speech Viewer transcript. |
| `Windows + Alt + Delete` | Clear the transcript without closing the viewer. |
| `Windows + Alt + Left` | Move the viewer towards the left edge. |
| `Windows + Alt + Right` | Move the viewer towards the right edge. |
| `Windows + Alt + Up` | Move the viewer towards the top edge. |
| `Windows + Alt + Down` | Move the viewer towards the bottom edge. |

Shortcuts can be changed through:

**NVDA menu → Preferences → Input Gestures → Speech Marker**

## Getting started

### Installation

1. Download the latest `.nvda-addon` package from the [GitHub Releases page](https://github.com/arkam-shakil/speech-marker/releases).
2. Open the downloaded file while NVDA is running.
3. Confirm the installation.
4. Restart NVDA if prompted.
5. Press `Windows + Alt + J` to start a Speech Marker session.

You can also start or end a session through the NVDA Tools menu by selecting **Speech Marker**.

A session starts in the inactive state after an NVDA restart.

If Speech Marker opens the Speech Viewer, ending the session also closes that viewer. If the Speech Viewer was already open before the session started, it remains open when the session ends.

### Settings

Open:

**NVDA menu → Preferences → Settings → Speech Marker**

The settings panel contains the available appearance, highlighting, and feedback options.

---

## How it works

Speech Marker is implemented as an NVDA global plugin.

Rather than creating an entirely separate window or transcript viewer, it works with NVDA's existing Speech Viewer and its underlying text control.

The add-on manages a session around the active Speech Viewer, attaches a text-change handler, and applies the selected formatting to newly appended content.

The implementation is divided into focused modules, with each module responsible for a particular part of the functionality.

### Source structure

```text
speech-marker/
│
├── README.md
├── LICENSE
│
└── addon/
    │
    ├── manifest.ini
    │
    ├── globalPlugins/
    │   ├── __init__.py
    │   ├── configuration.py
    │   ├── highlight.py
    │   ├── outline.py
    │   └── preferences.py
    │
    └── doc/
        └── en/
            └── readme.html
```

### Module responsibilities

| File | Responsibility |
| --- | --- |
| `manifest.ini` | Defines the add-on's metadata, version, compatibility information, and documentation filename. |
| `globalPlugins/__init__.py` | Contains the `GlobalPlugin` class, session lifecycle, keyboard commands, Tools menu integration, and Speech Viewer interaction. |
| `configuration.py` | Centralises product constants, keyboard commands, messages, default preferences, colours, and other configuration values. |
| `highlight.py` | Tracks newly appended Speech Viewer text and applies the selected highlighting style. |
| `outline.py` | Implements the custom outline renderer using the native Windows Rich Edit control. |
| `preferences.py` | Defines the NVDA configuration schema, colour validation, and the Speech Marker settings panel. |
| `doc/en/readme.html` | Contains the user-facing documentation included with the add-on. |

### Session management

The main plugin manages the lifecycle of a Speech Marker session.

When a session starts, it checks whether NVDA's Speech Viewer is already active. If it is not, Speech Marker opens it. It then attaches the text highlighter to the viewer's text control.

When the session ends, the add-on detaches its event handlers and renderer, restores formatting where appropriate, and closes the viewer only if Speech Marker originally opened it.

The plugin also handles viewer destruction and cleans up its menu and settings integrations when the plugin terminates.

### Text highlighting

`highlight.py` contains the `TextHighlighter` class.

It tracks the end position of the transcript and uses the text control's change events to identify newly appended content.

This is important because highlighting is intended for new announcements, not for arbitrary existing text.

Depending on the selected style, the highlighter either applies text attributes or delegates outline rendering to `OutlineRenderer`.

It also handles transcript resets and restores formatting when detaching from a viewer that was already open.

### Native outline rendering

The outline style requires more than applying ordinary text formatting.

`outline.py` implements a custom renderer for NVDA's Windows Rich Edit text control. It uses Python's `ctypes` interface to interact with Windows APIs and install a window subclass procedure.

The renderer uses native Rich Edit messages to determine text positions, visible lines, and scrolling information. It then draws rounded rectangles around the relevant announcements.

It also accounts for wrapped lines, paragraph spacing, display scaling, and changes caused by scrolling or keyboard navigation.

This approach allows the outline to follow the text inside the existing Speech Viewer instead of creating a separate overlay window.

### Preferences and configuration

`preferences.py` defines the add-on's configuration schema and settings interface.

The settings are stored under the internal configuration section:

```python
SECTION = "speechViewerHighlighter"
```

The user-facing title is maintained separately.

Keeping the internal configuration section stable is important when changing the public product name, because existing users may already have preferences stored under that section.

---

## Building from source

Speech Marker is an NVDA add-on, and its source is packaged into an installable `.nvda-addon` archive.

The repository keeps the package contents inside the `addon` directory. The contents of this directory, rather than the directory itself, must be placed at the root of the final archive.

### Requirements

- Windows
- Python environment compatible with the target NVDA release
- PowerShell
- NVDA for installation and testing

### Build using PowerShell

Open PowerShell in the project root, where the `addon` directory is located.

Run:

```powershell
$version = "1.0.0"

$dist = ".\dist"
$zip = "$dist\SpeechMarker-$version.zip"
$addon = "$dist\SpeechMarker-$version.nvda-addon"

New-Item -ItemType Directory -Path $dist -Force | Out-Null

Compress-Archive -Path ".\addon\*" -DestinationPath $zip -Force

Move-Item -LiteralPath $zip -Destination $addon -Force

Get-Item -LiteralPath $addon
```

The resulting package will be:

```text
dist/
└── SpeechMarker-1.0.0.nvda-addon
```

The `.nvda-addon` file is a ZIP archive with an NVDA-specific extension.

### Verify the package

Before distributing the package, verify that its contents have the expected structure.

The archive should contain:

```text
manifest.ini
globalPlugins/
    __init__.py
    configuration.py
    highlight.py
    outline.py
    preferences.py
doc/
    en/
        readme.html
```

The archive should not contain an additional outer `addon` directory.

### Test the package

Install the generated package in a test NVDA configuration or a separate portable copy.

At a minimum, check:

- Speech Marker can be installed and loaded.
- The session toggle opens and ends the session correctly.
- Both highlighting styles work with short and wrapped announcements.
- Colour and outline settings are applied correctly.
- Viewer positioning works across the available screen edges and corners.
- Copying includes the complete transcript.
- Clearing removes the transcript without closing the viewer.
- The settings panel and keyboard gestures are available.
- The add-on cleans up correctly when disabled or removed.

Also check the NVDA log for errors during startup and while using the add-on.

For development, avoid having a Scratchpad copy and an installed copy active simultaneously. Having two copies of the same plugin loaded can make testing confusing.

---

## Compatibility

**Current release:** 1.0.0

**Target NVDA API series:** 2026.3

Speech Marker is developed for NVDA on Windows.

The outline implementation relies on Windows Rich Edit and native Windows APIs. It also interacts with NVDA's internal Speech Viewer frame, which currently does not expose a dedicated public API for the window and its displayed text.

As a result, changes to NVDA's internal Speech Viewer implementation may require corresponding updates to Speech Marker.

Compatibility claims should be based on testing against the relevant NVDA versions.

---

## Project and releases

The project is open source, and its source code is available on GitHub.

- **Source code:** [GitHub repository](https://github.com/arkam-shakil/speech-marker)
- **Downloads:** [GitHub Releases](https://github.com/arkam-shakil/speech-marker/releases)
- **NVDA Add-on Store:** [Browse add-ons](https://addonstore.nvaccess.org/)

For bugs, suggestions, or feature requests, please use the repository's [Issues](https://github.com/arkam-shakil/speech-marker/issues) section.

Contributions and feedback are welcome.

---

## License

Speech Marker is distributed under the [MIT License](LICENSE).

See the `LICENSE` file for the complete terms.

---

## About

**Speech Marker** is developed by **[Arkam Shakil](https://linkedin.com/in/arkam-shakil/)** and is associated with **[AxLens](https://ax-lens.web.app)**, an accessibility testing companion.

The intention behind these tools is simple: accessibility testers should have the means to identify, capture, and communicate accessibility barriers with as much independence as possible.

Speech Marker is one small part of that effort.

**Developer:** [Arkam Shakil](https://linkedin.com/in/arkam-shakil)  
**Email:** [arkamshakil@gmail.com](mailto:arkamshakil@gmail.com)  
**LinkedIn:** [linkedin.com/in/arkam-shakil](https://www.linkedin.com/in/arkam-shakil/)  
**AxLens:** [AxLens](https://ax-lens.web.app)

