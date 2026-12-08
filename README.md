<p align="center"><img src="ui/logo.png" width="96" alt="Coverfold logo"></p>

<h1 align="center">Coverfold</h1>
<p align="center"><b>Give your anime, series and film folders their official covers, as real Windows folder icons that go wherever the folder goes.</b></p>

<p align="center">
  <a href="../../releases/latest"><img alt="Download" src="https://img.shields.io/badge/download-Windows%20x64-e0352b?style=for-the-badge"></a>
  <img alt="Windows 10/11" src="https://img.shields.io/badge/Windows-10%20%7C%2011-1b1714?style=for-the-badge">
  <img alt="MIT" src="https://img.shields.io/badge/license-MIT-1b1714?style=for-the-badge">
</p>

<p align="center"><img src="docs/screenshot.png" width="900" alt="Coverfold finding covers for a folder named 'Frieren - Season 2 [1080p]'"></p>

You download a new anime, series or film and move it to your drive. Coverfold turns that folder's plain yellow icon
into the title's official poster, so File Explorer looks like a streaming shelf. There's no account, no API key and
nothing to install.

## Features

- **Fills the search for you.** Pick a folder and Coverfold cleans the name before searching:
  - `Breach (2026) [720p] [WEBRip] [YTS]` becomes **Breach**, year 2026.
  - `Frieren - Season 2 [1080p] [SubsPlease]` becomes **Frieren**, season 2.
- **Searches the right places.** It searches **AniList** for anime and **IMDb** for films and series at the same time.
  It shows the best matches first, using the year and season from the folder name, as poster cards with a link to each source page.
- **Covers that follow the folder.** The icon is saved **inside the folder** as a hidden multi-size `folder.ico`
  (16 to 256 px), with a `desktop.ini` that points to it by a relative path. Move the folder to an external drive,
  plug the drive into another PC or let it get a different drive letter, and the cover still shows.
- **Backup copies.** It also keeps the original poster, a spare icon and a CSV log of where every cover came from.
  It picks a sensible place automatically:
  - an existing `_LibraryTools` or `_Coverfold` folder on the same drive, if you have one;
  - `<drive>:\_Coverfold` for external drives, so the backups travel with the drive;
  - `Pictures\Coverfold` for folders on your PC's own drive.

  You can choose your own place or turn backups off.
- **Safe for your files.** Your videos are never opened, moved, renamed or deleted. If a folder already had a custom
  icon, the old one is backed up before it's replaced, and **Remove this folder's cover** takes a cover off again.
- **A modern window.** Frosted glass panels, the chosen poster glowing softly behind them, rounded corners, and it
  follows your Windows display scaling. If Windows animations are off, the app turns its own animations off too.

## How to use it

1. Download `Coverfold-<version>-windows-x64.zip` from [Releases](../../releases/latest), unzip it and run `Coverfold.exe`.
2. Click **Choose folder…** and pick the anime, series or film folder.
3. Click the cover you like. The best match is already selected.
4. Click **Apply cover to folder**. Done. Use **Large icons** view in Explorer to enjoy it.

You can also start it with a folder: `Coverfold.exe "D:\Anime\Some Show"`.

## Is it safe? Check your download

Each release comes with a `SHA-256` file: the fingerprint of the exact zip and exe that were built. In PowerShell:

```powershell
Get-FileHash .\Coverfold.exe -Algorithm SHA256
```

The value must match the one in the release exactly. If it doesn't, the file was changed (for example by a virus on a
USB drive), and you shouldn't run it. Delete it and download a fresh copy.

Windows SmartScreen may say *"Windows protected your PC"* because the app isn't code-signed. Choose
**More info → Run anyway** only if the checksum matches. The whole source code is in this repository.

## Good to know

- Details and List views show tiny 16 px icons. Use **Large** or **Extra large icons** to see the posters.
- If Explorer keeps showing an old icon, press F5. Coverfold already tells Explorer to refresh the folder.
- Moving a folder always keeps the cover. Some copy tools, cloud sync apps or zip programs drop the folder's read-only
  flag, which tells Windows to use the custom icon. If a copied folder looks plain again, apply the cover again in a few seconds.
- Some work or school PCs turn off custom folder icons through Group Policy. No tool can change that.

## How it works

| Piece | What it does |
|---|---|
| `coverfold_core.py` | Name cleaning, AniList GraphQL and IMDb suggestion search, ranking, icon rendering (Pillow), applying `folder.ico` + `desktop.ini` with the right attributes, backups and log |
| `app.py` | The desktop window ([pywebview](https://pywebview.flowrl.com/) on Microsoft Edge WebView2) and the bridge between the interface and the engine |
| `ui/index.html` | The interface: plain HTML, CSS and JavaScript, with no framework |
| `assets/make_logo.py` | Draws the pixel-art logo on a 16×16 grid |
| `build.ps1` | Builds the one-file `Coverfold.exe` (PyInstaller), the release zip and the SHA-256 file |

## Run from source

```powershell
pip install pywebview pillow
python app.py
```

Build it yourself with `pip install pyinstaller`, then `powershell -File build.ps1`. The output goes to `release\`.

## Credits

Cover art belongs to its owners. Coverfold shows and downloads official artwork from the public
[AniList](https://anilist.co) API and IMDb's public search suggestions for personal library use. It isn't affiliated with
AniList or IMDb.

Made by **HOVERCODE**. MIT License.
