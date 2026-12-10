#!/usr/bin/env python3
"""Add Weather Decorations to a VCMI map based on its terrain."""

import argparse
import json
import re
from collections import Counter
from pathlib import Path
from zipfile import ZIP_DEFLATED, BadZipFile, ZipFile


MOD_ID = "weather-decorations"
GENERATED_PREFIX = "weather_decorations_auto_"
WEATHER = {"sn": "snowArea", "sw": "rainArea"}
PATCH_WIDTH = 12
PATCH_HEIGHT = 10


def patch_starts(size, span, stride):
	last = size - span
	if last <= 0:
		# The anchor must remain on the map even if the sprite extends off it.
		return (last,)
	intervals = (last + stride - 1) // stride
	return tuple(round(i * last / intervals) for i in range(intervals + 1))


def terrain_level(name):
	if name == "surface":
		return 0
	if name == "underground":
		return 1
	match = re.fullmatch(r"level-([1-9][0-9]*)", name)
	if match and int(match[1]) >= 3:
		return int(match[1]) - 1
	raise ValueError(f"Invalid map level name: {name}")


def make_decorations(terrain, level, width, height):
	for top in patch_starts(height, PATCH_HEIGHT, 6):
		for left in patch_starts(width, PATCH_WIDTH, 8):
			tiles = [
				[terrain[y][x][:2] if x >= 0 and y >= 0 else ""
				 for x in range(left, left + PATCH_WIDTH)]
				for y in range(top, top + PATCH_HEIGHT)
			]
			for terrain_code, animation in WEATHER.items():
				mask = ["".join("V" if tile == terrain_code else "0" for tile in row) for row in tiles]
				if not any("V" in row for row in mask):
					continue
				x, y = left + PATCH_WIDTH - 1, top + PATCH_HEIGHT - 1
				yield {
					"type": f"{MOD_ID}:{animation}",
					"subtype": "object",
					"x": x, "y": y, "l": level,
					"instanceName": f"{GENERATED_PREFIX}{animation}_{level}_{x}_{y}",
					"template": {"animation": animation, "mask": mask, "zIndex": -1},
				}


def is_generated(name, obj):
	return isinstance(name, str) and name.startswith(GENERATED_PREFIX) and obj.get("type") in {
		f"{MOD_ID}:snowArea", f"{MOD_ID}:rainArea",
	}


def add_mod_requirement(header):
	mods = header.get("mods")
	if isinstance(mods, dict):
		required = mods.setdefault("allOf", [])
		if MOD_ID not in required:
			required.append(MOD_ID)
	else:
		if mods is None:
			mods = header["mods"] = []
		if not any(mod.get("modId", mod.get("name")) == MOD_ID for mod in mods):
			mods.append({"modId": MOD_ID, "name": "Weather Decorations", "version": "1.0.0"})


def update_map(source, output):
	with ZipFile(source) as original:
		header = json.loads(original.read("header.json"))
		objects = json.loads(original.read("objects.json"))
		version = header.get("versionMajor", 0)
		if version not in (1, 2, 3):
			raise ValueError(f"Unsupported .vmap version: {version}")
		levels = header["mapLevels"]
		if "surface" not in levels:
			raise ValueError("Map has no surface level")
		width, height = levels["surface"]["width"], levels["surface"]["height"]
		if not isinstance(width, int) or not isinstance(height, int) or min(width, height) < 1:
			raise ValueError("Invalid map dimensions")

		decorations = []
		for name in levels:
			terrain = json.loads(original.read(f"{name}_terrain.json"))
			if len(terrain) != height or any(
				len(row) != width or any(not isinstance(tile, str) or len(tile) < 2 for tile in row)
				for row in terrain
			):
				raise ValueError(f"Invalid terrain grid for level {name}")
			decorations.extend(make_decorations(terrain, terrain_level(name), width, height))

		counts = Counter(obj["template"]["animation"] for obj in decorations)
		generated_names = {obj["instanceName"] for obj in decorations}
		if version <= 2:
			objects = {name: obj for name, obj in objects.items() if not is_generated(name, obj)}
			existing_names = objects.keys()
		else:
			objects = [obj for obj in objects if not is_generated(obj.get("instanceName", ""), obj)]
			existing_names = {obj.get("instanceName") for obj in objects}
		collisions = generated_names.intersection(existing_names)
		if collisions:
			raise ValueError(f"Weather instance name is already in use: {min(collisions)}")
		if version <= 2:
			for obj in decorations:
				objects[obj.pop("instanceName")] = obj
		else:
			objects.extend(decorations)
		if decorations:
			add_mod_requirement(header)

		updated = {"header.json": header, "objects.json": objects}
		with output.open("xb") as file:
			try:
				with ZipFile(file, "w", compression=ZIP_DEFLATED) as archive:
					archive.comment = original.comment
					for entry in original.infolist():
						if entry.filename in updated:
							data = json.dumps(updated[entry.filename], ensure_ascii=False).encode()
						else:
							data = original.read(entry)
						archive.writestr(entry.filename, data)
			except BaseException:
				file.close()
				output.unlink()
				raise
		return counts


def main():
	parser = argparse.ArgumentParser(description=__doc__)
	parser.add_argument("map", type=Path, help="input .vmap")
	parser.add_argument("-o", "--output", type=Path, help="output .vmap (default: MAP-weather.vmap)")
	args = parser.parse_args()
	output = args.output or args.map.with_name(f"{args.map.stem}-weather.vmap")
	if args.map.suffix.lower() != ".vmap" or output.suffix.lower() != ".vmap":
		parser.error("input and output must both use the .vmap extension")
	try:
		counts = update_map(args.map, output)
	except (BadZipFile, OSError, KeyError, TypeError, ValueError) as error:
		parser.exit(1, f"Could not add weather: {error}\n")
	print(f"{output}: {counts['snowArea']} snow patches, {counts['rainArea']} rain patches")


if __name__ == "__main__":
	main()
