# Chargecraft assets

Artwork catalog for the Chargecraft Android app. The app reads `index.json`, then each pack's `pack.json` under `releases/{release}/{kind}/{packId}/`.

## Battery artwork

The battery layout in `index.json` points to `{itemId}/themed/{stateFile}`. The original frame paths still serve styles saved before the redesign. Each design has 11 transparent PNG frames and its pack cover shows representative designs.

To regenerate the themed frames and covers with Pillow installed, run:

```
python scripts/render_batteries.py releases/v001/batteries
```

The app uses `appConfig/assetCatalog.version` in Firestore to refresh cached catalog metadata. Advance it after the updated catalog becomes available on GitHub. Users can reselect a battery design to update an existing saved style.

## Pre-built themes (`themes.json`)

`index.json` points to `themes.json` through `themesFile`. Each theme names artwork by `packId/itemId`, so the app resolves the image paths through the catalog. Nothing in a theme is a raw file path.

| Field | Meaning |
| --- | --- |
| `id` | Unique, lowercase with dashes. Don't change it after release. |
| `name`, `description` | Shown on the Themes screen. |
| `character` | `characters` pack and item, e.g. `pets/cat`. |
| `battery` | `batteries` pack and item, e.g. `emoji-faces/happy`. |
| `background` | `backgrounds` pack and item, e.g. `night-sky/indigo-stars`. |
| `statusIconStyle` | Item id used in every status icon pack, e.g. `halo`, `pixel`, `soft`. |
| `statusIcons` | Optional. Categories to show. Defaults to `defaults.statusIcons`. |
| `clockFont` | Optional. `System`, `Grotesk`, `Condensed`, `Serif` or `Mono`. |
| `textColor` | Optional. `auto` (follow the background) or `#RRGGBB`. |

To add a theme, copy an entry, change the ids, bump `revision` in `themes.json`, then run:

```
python scripts/validate_themes.py
```

It checks that every referenced pack, item, icon style and font exists.
