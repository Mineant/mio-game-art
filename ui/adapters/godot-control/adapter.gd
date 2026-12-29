extends SceneTree
## Run with --headless --path PROJECT --script /absolute/path/adapter.gd -- OP plan.json Name

const TYPES := {
	"group": "Control", "text": "Label", "image": "TextureRect", "progress": "TextureProgressBar"
}
var assets := {}
var rows := []
var fingerprint := ""
var design := Vector2.ZERO


func _initialize() -> void:
	call_deferred("run")


func fail(message: String) -> void:
	printerr(message)
	quit(1)


func valid_rect(value: Variant) -> bool:
	if not value is Array or value.size() != 4:
		return false
	for v in value:
		if not (v is float or v is int) or not is_finite(v):
			return false
	return value[2] > 0 and value[3] > 0


func prepare(src: String) -> String:
	if not FileAccess.file_exists(src):
		return "Missing source plan"
	var data = JSON.parse_string(FileAccess.get_file_as_string(src))
	if not data is Dictionary or not data.get("nodes") is Array or data.nodes.is_empty():
		return "Expected nonempty nodes"
	if not data.get("size") is Array or not valid_rect([0, 0] + data.size):
		return "Invalid design size"
	design = Vector2(data.size[0], data.size[1])
	var digest := FileAccess.get_sha256(src)
	var sheets := {}
	if not data.get("sprites", {}) is Dictionary:
		return "Expected sprites dictionary"
	for key in data.get("sprites", {}):
		var spec = data.sprites[key]
		if (
			not spec is Dictionary
			or not spec.get("sheet") is String
			or not spec.sheet.is_valid_identifier()
			or not valid_rect(spec.get("rect"))
		):
			return "Invalid sprite " + key
		var path := "res://SourceArt/%s.png" % spec.sheet
		if not sheets.has(path):
			if not ResourceLoader.exists(path):
				return "Import missing texture " + path
			sheets[path] = load(path)
			digest += FileAccess.get_sha256(path)
		var atlas := AtlasTexture.new()
		atlas.atlas = sheets[path]
		var r = spec.rect
		atlas.region = Rect2(r[0], r[1], r[2], r[3])
		if not Rect2(Vector2.ZERO, atlas.atlas.get_size()).encloses(atlas.region):
			return "Out-of-bounds sprite " + key
		atlas.filter_clip = true
		assets[key] = atlas
	var parents := {"": Vector2.ZERO}
	var seen := {}
	for item in data.nodes:
		if (
			not item is Dictionary
			or not item.get("id") is String
			or not item.get("parent") is String
		):
			return "Invalid node"
		var id: String = item.id
		var leaf := id.get_file()
		if (
			not parents.has(item.parent)
			or id != item.parent + "/" + leaf
			or leaf.is_empty()
			or leaf.validate_node_name() != leaf
			or leaf.strip_edges() != leaf
			or seen.has(id)
		):
			return "Missing parent or invalid/duplicate path " + id
		if not TYPES.has(item.get("kind")) or not valid_rect(item.get("box")):
			return "Unsupported type or box " + id
		if (
			item.get("asset", "") != ""
			and (item.kind not in ["image", "progress"] or not assets.has(item.asset))
		):
			return "Unknown texture " + id
		if (
			item.kind == "text"
			and (
				not item.get("value") is String
				or not (item.get("size") is float or item.get("size") is int)
				or int(item.size) < 1
			)
		):
			return "Invalid text " + id
		if (
			item.kind == "progress"
			and (
				not assets.has(item.get("asset"))
				or not (item.get("fraction") is float or item.get("fraction") is int)
				or float(item.fraction) < 0
				or float(item.fraction) > 1
			)
		):
			return "Invalid progress " + id
		var pos := Vector2(item.box[0], item.box[1])
		if item.kind == "group":
			parents[id] = pos
		seen[id] = true
		item.local = pos - parents[item.parent]
		rows.append(item)
	fingerprint = digest.sha256_text()
	return ""


func make_node(r: Dictionary) -> Control:
	var node: Control
	var tint := Color.from_string(r.get("color", "FFFFFF"), Color.WHITE)
	match r.kind:
		"group":
			node = Control.new()
		"text":
			var label := Label.new()
			label.text = r.value
			label.clip_text = true
			label.vertical_alignment = VERTICAL_ALIGNMENT_CENTER
			label.horizontal_alignment = (
				{"left": HORIZONTAL_ALIGNMENT_LEFT, "right": HORIZONTAL_ALIGNMENT_RIGHT}
				. get(r.get("align", ""), HORIZONTAL_ALIGNMENT_CENTER)
			)
			label.add_theme_font_size_override("font_size", maxi(1, roundi(r.size * 0.8)))
			label.add_theme_color_override("font_color", tint)
			node = label
		"progress":
			var bar := TextureProgressBar.new()
			bar.nine_patch_stretch = true
			bar.texture_progress = assets[r.asset]
			bar.step = 0
			bar.value = r.fraction * 100
			node = bar
		"image":
			var pic := TextureRect.new()
			pic.expand_mode = TextureRect.EXPAND_IGNORE_SIZE
			pic.texture = assets.get(r.get("asset", ""))
			if not pic.texture and r.has("color"):
				pic.texture = GradientTexture1D.new()
				var grad := Gradient.new()
				grad.colors = PackedColorArray([Color.WHITE, Color.WHITE])
				pic.texture.gradient = grad
			pic.self_modulate = tint
			node = pic
	node.name = r.id.get_file()
	node.visible = not r.get("hidden", false)
	node.mouse_filter = Control.MOUSE_FILTER_IGNORE
	return node


func create(path: String, title: String) -> Error:
	var canvas := Control.new()
	canvas.name = title
	canvas.size = design
	canvas.set_meta("mio_source", fingerprint)
	var tree := {"": canvas}
	for r in rows:
		var node := make_node(r)
		tree[r.parent].add_child(node)
		node.owner = canvas
		node.position = r.local
		node.size = Vector2(r.box[2], r.box[3])
		tree[r.id] = node
	var packed := PackedScene.new()
	var err := packed.pack(canvas)
	canvas.free()
	if err != OK:
		return err
	if FileAccess.file_exists(path):
		return ERR_ALREADY_EXISTS
	return ResourceSaver.save(packed, path)


func run() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() == 1 and args[0] == "probe":
		print(
			JSON.stringify(
				{
					"project": ProjectSettings.globalize_path("res://"),
					"version": Engine.get_version_info().string,
					"ui": "Control",
					"packed": ClassDB.class_exists("PackedScene")
				}
			)
		)
		quit()
		return
	if (
		args.size() != 3
		or args[0] not in ["plan", "apply", "inspect", "verify"]
		or args[1].get_file() != args[1]
		or not args[1].ends_with(".json")
		or not args[2].is_valid_identifier()
	):
		return fail("Expected plan|apply|inspect|verify plan.json SceneName")
	var op := args[0]
	var path := "res://" + args[2] + ".tscn"
	var check := prepare("res://" + args[1])
	if check != "":
		return fail(check)
	var previous := FileAccess.get_sha256(path) if FileAccess.file_exists(path) else ""
	var snapshot := (ProjectSettings.globalize_path(path) + fingerprint + previous).sha256_text()
	var ticket := "user://mio_" + args[2] + ".json"
	var exists := FileAccess.file_exists(path)
	if op == "plan":
		var file := FileAccess.open(ticket, FileAccess.WRITE)
		if not file:
			return fail("Cannot save preview")
		file.store_string(
			JSON.stringify(
				{"snapshot": snapshot, "target": path, "create": not exists, "nodes": rows}, "  "
			)
		)
		file.close()
		print("PLAN ", rows.size(), " nodes, ", ProjectSettings.globalize_path(ticket))
		quit()
		return
	if op == "apply":
		var stored = (
			JSON.parse_string(FileAccess.get_file_as_string(ticket))
			if FileAccess.file_exists(ticket)
			else null
		)
		if not stored is Dictionary or stored.get("snapshot") != snapshot:
			return fail("Missing or stale plan")
		if not exists and create(path, args[2]) != OK:
			return fail("Scene creation failed")
	if not FileAccess.file_exists(path):
		return fail("Missing scene")
	var packed := (
		ResourceLoader.load(path, "PackedScene", ResourceLoader.CACHE_MODE_IGNORE) as PackedScene
	)
	if not packed or not packed.can_instantiate():
		return fail("Cannot reopen scene")
	var canvas := packed.instantiate(PackedScene.GEN_EDIT_STATE_DISABLED)
	if (
		not canvas is Control
		or canvas.size != design
		or canvas.get_meta("mio_source", "") != fingerprint
	):
		canvas.free()
		return fail("Different input. Choose a fresh target.")
	var report := []
	var worst := 0.0
	for r in rows:
		var node := canvas.get_node_or_null(r.id.substr(1)) as Control
		if not node or node.owner != canvas or node.get_class() != TYPES[r.kind]:
			canvas.free()
			return fail("Unexpected hierarchy " + r.id)
		if op == "verify":
			if node.visible == r.get("hidden", false) or (node is Label and node.text != r.value):
				canvas.free()
				return fail("Unexpected visibility or text " + r.id)
			if r.get("asset", "") != "":
				var texture = node.texture_progress if node is TextureProgressBar else node.texture
				var expected = assets[r.asset]
				if (
					not texture is AtlasTexture
					or texture.region != expected.region
					or texture.atlas != expected.atlas
				):
					canvas.free()
					return fail("Unexpected texture " + r.id)
		var rect := node.get_global_rect()
		var b = r.box
		worst = maxf(
			worst,
			maxf(
				rect.position.distance_to(Vector2(b[0], b[1])),
				rect.size.distance_to(Vector2(b[2], b[3]))
			)
		)
		report.append(
			{
				"id": r.id,
				"type": node.get_class(),
				"box": [rect.position.x, rect.position.y, rect.size.x, rect.size.y],
				"visible": node.visible
			}
		)
	if op == "verify":
		var first := canvas.get_child(0) as Control
		var before := first.get_rect()
		first.position += Vector2(11, 7)
		first.size += Vector2(8, 4)
		var moved := first.get_rect()
		first.position = before.position
		first.size = before.size
		if (
			moved.position == before.position
			or moved.size == before.size
			or first.get_rect() != before
		):
			canvas.free()
			return fail("Edit and restore failed")
	canvas.free()
	if op == "inspect":
		print(JSON.stringify(report))
	print("READBACK ", path, " ", report.size(), " nodes, max error ", worst)
	quit(0 if worst <= 0.1 else 1)
