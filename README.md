# Build Speech Viewer Highlighter 1.1.0 for NVDA

This folder contains the source for an installable NVDA add-on. The `addon` directory is the staging area from which you build the installer. NVDA loads the Python source at startup, so building this add-on consists of arranging and archiving the files. You can follow the PowerShell steps with the tools included in Windows.

## 1. Understand the folder structure

```text
speechViewerHighlighter-1.1.0-source/
  README.md
  addon/
    manifest.ini
    globalPlugins/
      speechViewerHighlighter/
        __init__.py
        configuration.py
        highlight.py
        outline.py
        preferences.py
    doc/
      en/
        readme.html
```

| File or folder | What it does |
| --- | --- |
| `README.md` | This walkthrough for the person building the installer. |
| `addon/manifest.ini` | Gives NVDA the add-on’s internal ID, display name, version, author credit, compatibility, and help filename. |
| `addon/globalPlugins/speechViewerHighlighter/` | Contains the complete Python package. NVDA discovers it through the `globalPlugins` directory. Keep the modules together so their relative imports resolve. |
| `__init__.py` | Exposes the `GlobalPlugin` class that NVDA loads. It handles the plugin lifecycle, menu entry, and shortcuts. |
| `configuration.py` | Holds the product name, English messages, default gestures, tone patterns, and default appearance values. |
| `highlight.py` | Applies the selected style to new Speech Viewer text. |
| `outline.py` | Handles native Windows Rich Edit layout and draws the padded outlines. |
| `preferences.py` | Defines the configuration schema and the Speech Viewer Highlighter category in NVDA Settings. |
| `addon/doc/en/readme.html` | Gives users English instructions. NVDA finds this file using `docFileName = "readme.html"` in the manifest. |

The minimum for this add-on is the manifest and the Python package. The HTML guide is included so users can look up the commands. NVDA handles installation and removal of these files directly, so this package needs no `installTasks.py`. [NVDA Developer Guide](https://github.com/nvaccess/nvda/blob/master/projectDocs/dev/developerGuide/developerGuide.md#add-ons)

## 2. Review the manifest before building

Open `addon/manifest.ini` in a text editor and save it as UTF-8. Each field is a quoted value assigned to a key.

- **`name`** is the internal ID. Keep `speechViewerHighlighter` for future updates to this same add-on.
- **`summary` and `description`** are the name and short description users see in NVDA.
- **`version`** is the add-on’s release version. This folder uses `1.1.0`. When you prepare another release, increase the version and use the same number in the output filename.
- **`author`** is the published credit. This source uses the earlier generic contributor credit. Set your preferred credit before distribution.
- **`minimumNVDAVersion` and `lastTestedNVDAVersion`** describe NVDA compatibility. Both currently use the `2026.3` API series. Test on any series you intend to claim support for.
- **`docFileName`** points to `readme.html` inside the language-specific documentation folder. **`changelog`** gives users a short summary of the release changes.

The add-on version and NVDA’s API version are independent. Building version `1.1.0` of this package does not change which version of NVDA it requires. [NVDA manifest fields](https://github.com/nvaccess/nvda/blob/master/projectDocs/dev/developerGuide/developerGuide.md#manifest-files)

## 3. Build the installer in PowerShell

1. In File Explorer, open `speechViewerHighlighter-1.1.0-source`, the folder containing this README and `addon`.
2. Press **Alt+D**, type `powershell`, and press **Enter**. The resulting PowerShell session should start in that folder. Run `Get-Location` to confirm if needed.
3. Run the commands below. Set `$releaseVersion` to the same value as `version` in the manifest. Rebuilding with the same value replaces that local build in `dist`.

```powershell
$releaseVersion = '1.1.0'
$zipPath = ".\dist\speechViewerHighlighter-$releaseVersion.zip"
$installerPath = ".\dist\speechViewerHighlighter-$releaseVersion.nvda-addon"

New-Item -ItemType Directory -Path .\dist -Force | Out-Null
Compress-Archive -Path .\addon\* -DestinationPath $zipPath -Force
Move-Item -LiteralPath $zipPath -Destination $installerPath -Force
Get-Item -LiteralPath $installerPath
```

The resulting file is `dist\speechViewerHighlighter-1.1.0.nvda-addon`. It is a ZIP archive with NVDA’s installer extension. The `*` in `addon\*` puts the **contents** of `addon` at the archive root. The outer source folder and this README stay beside the archive. [NVDA package format](https://github.com/nvaccess/nvda/blob/master/projectDocs/dev/developerGuide/developerGuide.md#add-ons)

### Inspect the result before installing

Run this in the same PowerShell session to read the archive’s entry names.

```powershell
Add-Type -AssemblyName System.IO.Compression.FileSystem
$archive = [IO.Compression.ZipFile]::OpenRead((Resolve-Path -LiteralPath $installerPath).Path)
try {
    $archive.Entries | Select-Object -ExpandProperty FullName
} finally {
    $archive.Dispose()
}
```

Look for `manifest.ini`, `globalPlugins/speechViewerHighlighter/__init__.py`, the other four Python modules, and `doc/en/readme.html`. Your listing may also show directory entries. If the entries begin with `addon/`, repeat the build with `addon\*`. Windows PowerShell may display backslashes in the listing. If File Explorer shows only part of the filename, enable file name extensions and check that it ends in `.nvda-addon`.

## 4. Test the installer in NVDA

Use a separate NVDA configuration or portable copy for this check. Keep the Scratchpad edition out of that test configuration so only the installed add-on can provide the gestures.

1. Open the `.nvda-addon` file with the test copy of NVDA running, confirm installation, and restart that copy. In **NVDA → Tools → Add-on Store**, check that **Speech Viewer Highlighter 1.1.0** is installed and enabled.
2. Press **Win+Alt+J**. The viewer should open. Press **Win+Alt+S** to select outline mode if needed, then generate both a short and a wrapped announcement. Check that the red border leaves space around the last row of text.
3. Press **Win+Alt+C** and paste into a text editor to check the full transcript. Then press **Win+Alt+Delete** and check that the transcript clears while the same viewer window stays open.
4. Open **NVDA → Preferences → Settings → Speech Viewer Highlighter**. Change the outline padding or feedback, apply it, and check the result with new speech. Check that the installed add-on’s help opens the included user guide.
5. Remove the add-on from the Add-on Store and restart. Check that its Settings category and gestures disappear. If you are distributing this as an update, also try installing it over `1.0.0` in the test configuration and verify the resulting version.

If the add-on appears installed but gestures do nothing, check that NVDA restarted with add-ons enabled and that the add-on is enabled. If it still fails, review **NVDA → Tools → View log** for startup errors mentioning `speechViewerHighlighter`.

## 5. Prepare a public release if needed

Before publishing, decide on the author credit and add an HTTPS project URL. Include the applicable license and publish the corresponding source release. For recurring releases, the NV Access template provides a reproducible build structure and translation tooling. If you add translations later, initialize the installed add-on’s translations in `configuration.py` and package the compiled catalogs as `locale/<language>/LC_MESSAGES/nvda.mo`. This English-only source is ready to package with the layout above. [NV Access add-on template](https://github.com/nvaccess/addonTemplate) · [Add-on Store submission guide](https://github.com/nvaccess/addon-datastore/blob/master/docs/submitters/submissionGuide.md)
