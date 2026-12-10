# Weather Decorations

Animated snow and rain scenery for VCMI 1.8.0 and later.

## Screenshots

From **Weather on Two Levels**. Click either animation for a still frame.

[![Snowfall along a mountain range](screenshots/snow.gif)](screenshots/snow.png)

[![Rain around a Rampart town](screenshots/rain.gif)](screenshots/rain.png)

## Install

Extract the archive into the VCMI user data directory's `Mods` folder. The resulting path should be `Mods/weather-decorations/mod.json`. Enable **Weather Decorations** in the VCMI Launcher and keep adventure map object animation enabled.

## Included maps

- **Weather Comparison** places light, steady, and heavy precipitation side by side. Snow is on the upper row and rain is on the lower row. Intensity increases from left to right.
- **Weather on Two Levels** covers both levels of a full adventure map with overlapping weather decorations. Start under rain at the Rampart or select the Tower to see snow.

## Map editor

The mod adds eight passable decoration types. Use the six light, steady, and heavy objects for local weather. Use **Snow Cover** and **Rain Cover** to cover larger areas. These objects have soft edges and 12-frame loops. Their footprint is 12 by 10 tiles. Place their anchors about 8 tiles apart horizontally and 6 tiles apart vertically for continuous coverage.

## Add weather to an existing map

Save or generate a `.vmap` in the VCMI map editor. Run the [map utility](tools/add_weather.py) with Python 3.

```sh
python3 tools/add_weather.py "My Map.vmap"
```

Open the resulting `My Map-weather.vmap` with Weather Decorations 1.0.0 or later enabled. The utility adds snowfall to snow tiles and rain to swamp tiles on every map level. It keeps existing decorations and replaces weather from earlier runs of the utility. Use `--output "Other Name.vmap"` to choose a different destination. The input and any existing output are preserved.

## License

The original Weather Decorations mod content by dankinsoid is licensed under [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See [LICENSE](LICENSE).
