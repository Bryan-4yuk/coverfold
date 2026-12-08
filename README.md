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

**Two modes:** one folder at a time, or a whole library in one go (seasons and OVAs included). Folders that aren't a
show or film get one of 20 built-in nature covers.

## Features

- **Fills the search for you.** Pick a folder and Coverfold cleans the name before searching:
  - `Breach (2026) [720p] [WEBRip] [YTS]` becomes **Breach**, year 2026.
  - `Frieren - Season 2 [1080p] [SubsPlease]` becomes **Frieren**, season 2.
- **Searches the right places, with no keys and no sign-in.** **AniList** (anime) and **IMDb** (films and series) are
  searched together. When neither has the exact title, Coverfold quietly asks free backup sources: **TVmaze** (series),
  **Kitsu** (anime) and **Wikipedia** (posters in film and series articles). The best matches come first, using the
  year and season from the folder name.
- **Knows its seasons.** Season 2 of an anime often has its own name (*SNAFU* → *SNAFU TOO!*). Coverfold follows the
  show's own sequel chain on AniList, so `S2` gets season 2's cover, not season 1's. OVAs and specials get their own cover too.
- **A whole library at once.** Point it at `D:\Anime` and it does every title folder, plus `S1`, `S2`, `Season 3`,
  `OVA`, `Specials` and `Movies` sub-folders inside them (see below).
- **Our own covers for everything else.** Folders like `Grandma 70th Birthday Videos` or `School Notes` get one of
  20 built-in nature covers, suggested from the folder name (see below).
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

## Whole library mode

<p align="center"><img src="docs/bulk.png" width="900" alt="Coverfold's Whole library mode listing anime folders, their season and OVA sub-folders and the cover found for each"></p>

1. Click **Whole library** at the top and choose the folder that **contains** your shows, for example `D:\Anime`.
2. Coverfold searches every title folder, and every season and OVA folder inside it, one after another. You can stop at any time.
3. Each row says how sure it is:
   - **Sure**: exact title and the right season or year. Ticked for you.
   - **Check**: probably right, but have a look. Click another poster on the row, or **Search…** to look it up yourself.
   - **Our cover?**: not a show or film, so one of our nature covers is suggested. Tick it if you like it.
   - **Title's cover**: `S1`, `Movies` and `Extras` folders simply get the same cover as the show.
4. Click **Apply**. Anything that still needs you is listed right after, so nothing is forgotten.

Folders that already have a cover are skipped (turn that off in **Options**, or press **Replace** on one row).

## Built-in covers

Some folders hold memories, not movies. For those, Coverfold comes with **20 nature and landscape covers**:
forests, flowers, mountains, skies, lakes, cropped to the same portrait shape as a poster. They are **inside
`Coverfold.exe`**: nothing to download, nothing to lose, and they work without internet.

Coverfold suggests them from the folder name (`birthday` → Birthdays & parties, `grandma` → Family, `trip` → Travel…).
You can also browse all of them with the **Our covers** tab.

| Cover | For folders like | | Cover | For folders like |
|---|---|---|---|---|
| <img src="ui/covers/family.jpg" width="44" alt=""> **Family** | family, grandma, grandmother, grandpa | <img src="ui/covers/documents.jpg" width="44" alt=""> **Documents** | documents, document, docs, papers |
| <img src="ui/covers/birthday.jpg" width="44" alt=""> **Birthdays & parties** | birthday, birthdays, bday, party | <img src="ui/covers/work.jpg" width="44" alt=""> **Work & projects** | work, projects, project, office |
| <img src="ui/covers/friends.jpg" width="44" alt=""> **Friends** | friends, friend, hangout, hangouts | <img src="ui/covers/school.jpg" width="44" alt=""> **School & study** | school, university, uni, college |
| <img src="ui/covers/kids.jpg" width="44" alt=""> **Kids & playground** | kids, kid, children, child | <img src="ui/covers/games.jpg" width="44" alt=""> **Games** | games, game, gaming, steam |
| <img src="ui/covers/photos.jpg" width="44" alt=""> **Photos** | photos, photo, pictures, picture | <img src="ui/covers/downloads.jpg" width="44" alt=""> **Downloads** | downloads, download, installers, installer |
| <img src="ui/covers/videos.jpg" width="44" alt=""> **Videos** | videos, video, clips, clip | <img src="ui/covers/holidays.jpg" width="44" alt=""> **Holidays** | holidays, holiday, christmas, xmas |
| <img src="ui/covers/travel.jpg" width="44" alt=""> **Travel** | travel, travels, trip, trips | <img src="ui/covers/sports.jpg" width="44" alt=""> **Sports** | sports, sport, football, soccer |
| <img src="ui/covers/wedding.jpg" width="44" alt=""> **Weddings** | wedding, weddings, marriage, married | <img src="ui/covers/nature.jpg" width="44" alt=""> **Nature & pets** | nature, pets, pet, dog |
| <img src="ui/covers/memories.jpg" width="44" alt=""> **Memories** | memories, memory, throwback, old days | <img src="ui/covers/archive.jpg" width="44" alt=""> **Archive & backup** | archive, archives, backup, backups |
| <img src="ui/covers/music.jpg" width="44" alt=""> **Music** | music, songs, song, audio | <img src="ui/covers/favourites.jpg" width="44" alt=""> **Favourites** | favourites, favorites, favourite, favorite |

Every photo is a real photograph in the **public domain or CC0**, from Wikimedia Commons. See [Photo credits](#photo-credits).

## How to use it

1. Download `Coverfold-<version>-windows-x64.zip` from [Releases](../../releases/latest), unzip it and run `Coverfold.exe`.
2. In **One folder** mode, click **Choose folder…** and pick the anime, series or film folder.
3. Click the cover you like. The best match is already selected.
4. Click **Apply cover to folder**. Done. Use **Large icons** view in Explorer to enjoy it.

You can also start it with a folder: `Coverfold.exe "D:\Anime\Some Show"`, or with a whole library:
`Coverfold.exe --library "D:\Anime"`.

## How Coverfold compares

There are good free tools for this already. Here is an honest look, so you can pick the right one.

| | **Coverfold** | [FoliCon](https://github.com/DineshSolanki/FoliCon) | [anicon](https://github.com/notdedsec/anicon) | [Aikino](https://github.com/omegas82128/Aikino) |
|---|---|---|---|---|
| Price | Free (MIT) | Free (GPL-3.0) | Free (MIT) | Free (Apache-2.0) |
| Keys or accounts needed | **None** | Your own TMDB key; a Twitch developer app for games; a DeviantArt login for its Professional mode | None | TMDB |
| What it covers | Anime, series, films, plus personal folders | Films, series, anime, **games**, **music** | Anime only | Films, series, anime |
| Messy download names (`[1080p] [SubsPlease]`) | Cleaned automatically | Works best with tidy names | Cleans names | Expects tidy names |
| Different cover per season and OVA | **Yes**, via each show's sequel chain | Season-aware for series | No: one cover for every season | Season tags |
| Whole library at once | Yes, with a sure / check review list | Yes | Yes (script) | Yes |
| Covers for non-media folders | **20 built-in nature covers** | No | No | No |
| Overlays, frames and rating badges | No, the poster stays clean | **Yes**, many styles and an overlay designer | No | Some |
| Backups and undo | Old icon backed up; one-click remove | Yes | No | No |
| Form | One portable `.exe` | Installer or portable | Python script | Desktop app (archived, no longer updated) |

**Pick FoliCon** if you want game or music folders, or poster frames and IMDb rating badges on your icons. It is the
most complete tool, and the frames you may have seen on its covers are those optional overlays. **Pick Coverfold** if
you want it to just work with no keys or sign-ups, with messy download names, a separate cover for each season, and
your family folders too.

Coverfold's limits, honestly: Windows only, no games or music yet, no frames or badges, and it isn't code-signed (see below).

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
| `coverfold_core.py` | Name cleaning; AniList, IMDb, TVmaze, Kitsu and Wikipedia search; season and OVA ranking; built-in cover matching; icon rendering (Pillow); applying `folder.ico` + `desktop.ini` with the right attributes; backups and log |
| `ui/covers/` | The 20 built-in covers and `covers.json` (names, keywords, credits). Packed inside the `.exe` |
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
[AniList](https://anilist.co), [TVmaze](https://www.tvmaze.com/api), [Kitsu](https://kitsu.app) and
[Wikipedia](https://en.wikipedia.org) APIs and IMDb's public search suggestions, for personal library use. It isn't
affiliated with any of them.

### Photo credits

The built-in covers are cropped from these public-domain and CC0 photos on Wikimedia Commons. Thank you to the photographers.

- **Family**: [Big Sunflower waiting for a Visitor.jpg](https://commons.wikimedia.org/wiki/File:Big_Sunflower_waiting_for_a_Visitor.jpg) by HLI-Photography, CC0
- **Birthdays & parties**: [Tulip Field Tulips Red Holland Nature Flowers.jpg](https://commons.wikimedia.org/wiki/File:Tulip_Field_Tulips_Red_Holland_Nature_Flowers.jpg) by Filio, CC0
- **Friends**: [Juan Griego Sunset.jpg](https://commons.wikimedia.org/wiki/File:Juan_Griego_Sunset.jpg) by Wilfredo Rodríguez (Wilfredor), CC0
- **Kids & playground**: [Elk Meadow off Squaw Pass Rd.JPG](https://commons.wikimedia.org/wiki/File:Elk_Meadow_off_Squaw_Pass_Rd.JPG) by Ace2209 (talk), Public domain
- **Photos**: [Moraine Lake 17092005.jpg](https://commons.wikimedia.org/wiki/File:Moraine_Lake_17092005.jpg) by Gorgo, Public domain
- **Videos**: [Waterfall on edge of afrotemperate forest westerncape southafrica.JPG](https://commons.wikimedia.org/wiki/File:Waterfall_on_edge_of_afrotemperate_forest_westerncape_southafrica.JPG) by Abu Shawka, Public domain
- **Travel**: [Grand Canyon South Rim at Sunset.jpg](https://commons.wikimedia.org/wiki/File:Grand_Canyon_South_Rim_at_Sunset.jpg) by Mgimelfarb, CC0
- **Weddings**: [Cherry blossom in Yoyogi 2.jpg](https://commons.wikimedia.org/wiki/File:Cherry_blossom_in_Yoyogi_2.jpg) by Syced, CC0
- **Memories**: [Colorful autumn forest.jpg](https://commons.wikimedia.org/wiki/File:Colorful_autumn_forest.jpg) by AdvaitaMakaranda, CC0
- **Music**: [Lofoten, Norway (Unsplash).jpg](https://commons.wikimedia.org/wiki/File:Lofoten,_Norway_(Unsplash).jpg) by Johannes Groll followhansi, CC0
- **Documents**: [Misty Morning Sunrise Lake Andes National Wildlife Refuge South Dakota (54118849131).jpg](https://commons.wikimedia.org/wiki/File:Misty_Morning_Sunrise_Lake_Andes_National_Wildlife_Refuge_South_Dakota_(54118849131).jpg) by USFWS Mountain Prairie, Public domain
- **Work & projects**: [View to the mountain peak Kobilica with ice cliffs, Shar Mountain, North Macedonia.jpg](https://commons.wikimedia.org/wiki/File:View_to_the_mountain_peak_Kobilica_with_ice_cliffs,_Shar_Mountain,_North_Macedonia.jpg) by Делфина, CC0
- **School & study**: [Shoshone National Forest, Sunlight Creek Trail- hiking out of the trees (51443156827).jpg](https://commons.wikimedia.org/wiki/File:Shoshone_National_Forest,_Sunlight_Creek_Trail-_hiking_out_of_the_trees_(51443156827).jpg) by YellowstoneNPS, Public domain
- **Games**: [Milky Way and starry night sky (26972689115).jpg](https://commons.wikimedia.org/wiki/File:Milky_Way_and_starry_night_sky_(26972689115).jpg) by NPS/Jacob W. Frank, Public domain
- **Downloads**: [Jacques-Cartier River rapids below the Montagne de la Sautauriski.jpg](https://commons.wikimedia.org/wiki/File:Jacques-Cartier_River_rapids_below_the_Montagne_de_la_Sautauriski.jpg) by Wilfredo Rodríguez (Wilfredor), CC0
- **Holidays**: [Snowy forest in Austria.jpg](https://commons.wikimedia.org/wiki/File:Snowy_forest_in_Austria.jpg) by www.Pixel.la Free Stock Photos, CC0
- **Sports**: [Utah Dunes Landscape - West Desert District.jpg](https://commons.wikimedia.org/wiki/File:Utah_Dunes_Landscape_-_West_Desert_District.jpg) by Bureau of Land Management - Utah/Bob Wick, Public domain
- **Nature & pets**: [Blanket flowers, Cathleen Kuehl Memorial Wildflower Meadow 2026-08-01.jpg](https://commons.wikimedia.org/wiki/File:Blanket_flowers,_Cathleen_Kuehl_Memorial_Wildflower_Meadow_2026-08-01.jpg) by Peter Cooper Jr., CC0
- **Archive & backup**: [Giant ocean wave.jpg](https://commons.wikimedia.org/wiki/File:Giant_ocean_wave.jpg) by Unknown author, CC0
- **Favourites**: [Lavender field in bloom.jpg](https://commons.wikimedia.org/wiki/File:Lavender_field_in_bloom.jpg) by Robert Brink, CC0

Made by **HOVERCODE**. MIT License.
