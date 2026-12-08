<p align="center"><img src="ui/logo.png" width="96" alt="Coverfold logo"></p>

<h1 align="center">Coverfold</h1>
<p align="center"><b>Official covers for your anime, series and film folders, as real Windows folder icons that follow the drive to any PC.</b></p>

<p align="center"><img src="docs/screenshot.png" width="860" alt="Coverfold: search results for a folder"></p>

You download a new anime, series or film and drop it on your external drive. Coverfold gives that folder its
official poster as the folder icon, so your library looks like a streaming shelf in File Explorer.

## How it works

1. **Choose a folder.** Coverfold cleans the folder name (`Breach (2026) [720p] [WEBRip] [YTS]` → `Breach`, year 2026,
   `Frieren - Season 2` → Frieren, season 2) and searches straight away.
2. **Pick a cover.** It searches **AniList** (anime) and **IMDb** (films and series) at the same time and shows the best
   matches first, as poster cards with title, year, type and a link to the source page.
3. **Apply.** The folder gets a sharp multi-size `folder.ico` (16 to 256 px) and a `desktop.ini` that points to it by a
   **relative path**, so the cover keeps showing on another PC or under a different drive letter.
4. **Keep master copies (optional).** Choose a library folder and Coverfold keeps the original poster, the icon and a CSV
   log of where every cover came from. It suggests a place for you:
   - an existing `_LibraryTools` or `_Coverfold` folder on the same drive, if you have one
   - `<drive>:\_Coverfold` for external drives, so the copies travel with the drive
   - `Pictures\Coverfold` for folders on your PC's own drive

Coverfold never opens, moves, renames or deletes your videos. If a folder already had a custom icon, the old
`desktop.ini` and icon are backed up before anything is replaced, and **Remove this folder's cover** takes a cover off again.

## Download

Get `Coverfold-<version>-windows-x64.zip` from [Releases](../../releases), unzip it and run `Coverfold.exe`.
There's nothing to install. It needs Windows 10 or 11 with the Microsoft Edge WebView2 runtime, which Windows 11 already has.

**Check your download.** Every release has a `SHA-256` file. In PowerShell:

```powershell
Get-FileHash .\Coverfold.exe -Algorithm SHA256
```

The value must match the one in the release exactly. If it doesn't, the file was changed and you shouldn't run it.

> Windows SmartScreen may say "Windows protected your PC" because the app isn't code-signed. Choose
> **More info → Run anyway** only if the checksum matches.

## Tips

- Use **Large icons** or **Extra large icons** view in Explorer. Details and List views show 16 px icons.
- If Explorer keeps showing an old icon, press F5 in that window. Coverfold already updates the folder's timestamp and
  tells Explorer to refresh, which fixes most stale icon caches.
- Some work or school PCs turn off `desktop.ini` on removable drives through Group Policy. Coverfold can't change that.

## Run from source

```powershell
pip install pywebview pillow
python app.py            # or: python app.py "D:\Anime\Some Show"
```

Build the portable exe and release zip with `powershell -File build.ps1` (needs `pip install pyinstaller`).

## Credits and data

Cover art belongs to its owners. Coverfold shows and downloads the official artwork from the public AniList GraphQL API
and IMDb's public search suggestions, for personal library use. It isn't affiliated with AniList or IMDb.

MIT License · made by HOVERCODE
