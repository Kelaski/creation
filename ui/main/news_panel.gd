class_name NewsPanel
extends PanelContainer
## The main menu's news window, top right (docs/decisions/2026-12-11-training-lobby-news.md): Patch notes
## (the latest releases) and Coming next, one at a time in a scroll box. The text comes from NewsFeed
## and is shown as plain labels.

const WIDTH: float = 400.0
const MARGIN: float = 32.0
const SCREEN_SHARE: float = 0.5  ## of the window's height
const NO_NOTES: String = "No patch notes yet."
const NO_NEXT: String = "Nothing announced yet. Check back soon."

## Where the text comes from (tests set their own before adding the panel).
var feed: NewsFeed

var _notes_tab: Button
var _next_tab: Button
var _scroll: ScrollContainer
var _list: VBoxContainer


func _init() -> void:
	name = &"NewsPanel"
	set_anchors_preset(Control.PRESET_TOP_RIGHT)
	anchor_bottom = SCREEN_SHARE
	offset_left = -MARGIN - WIDTH
	offset_right = -MARGIN
	offset_top = MARGIN
	var box := VBoxContainer.new()
	box.add_theme_constant_override(&"separation", 10)
	add_child(box)
	var title := Label.new()
	title.text = "NEWS"
	title.theme_type_variation = &"HeaderLabel"
	box.add_child(title)
	var tabs := HBoxContainer.new()
	tabs.add_theme_constant_override(&"separation", 6)
	box.add_child(tabs)
	var group := ButtonGroup.new()
	_notes_tab = _tab("Patch notes", group, tabs)
	_next_tab = _tab("Coming next", group, tabs)
	_notes_tab.set_pressed_no_signal(true)
	_scroll = ScrollContainer.new()
	_scroll.horizontal_scroll_mode = ScrollContainer.SCROLL_MODE_DISABLED
	_scroll.size_flags_vertical = Control.SIZE_EXPAND_FILL
	box.add_child(_scroll)
	_list = VBoxContainer.new()
	_list.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_list.add_theme_constant_override(&"separation", 6)
	_scroll.add_child(_list)


func _ready() -> void:
	if feed == null:
		feed = NewsFeed.new()
	if feed.get_parent() == null:
		add_child(feed)
	feed.changed.connect(refresh)
	refresh()


func notes_tab() -> Button:
	return _notes_tab


func next_tab() -> Button:
	return _next_tab


## Every line shown, top to bottom.
func texts() -> PackedStringArray:
	var out: PackedStringArray = PackedStringArray()
	for c: Node in _list.get_children():
		out.append((c as Label).text)
	return out


func refresh() -> void:
	for c: Node in _list.get_children():
		_list.remove_child(c)
		c.queue_free()
	if _next_tab.button_pressed:
		_add_notes(feed.next(), NO_NEXT)
		return
	var all: Array[Dictionary] = feed.notes()
	for n: Dictionary in all:
		var head: Label = _line(NewsFeed.date_of(n.tag), &"Label")
		head.add_theme_font_override(&"font", GameTheme.FONT_BOLD)
		head.add_theme_font_size_override(&"font_size", 20)
		_add_notes(n.body, NO_NOTES)
	if all.is_empty():
		_line(NO_NOTES, &"MutedLabel")


func _add_notes(body: String, empty: String) -> void:
	var rows: Array[Array] = NewsFeed.lines(body)
	for r: Array in rows:
		if r[0]:
			_line(str(r[1]).to_upper(), &"SectionLabel").add_theme_color_override(&"font_color", GameTheme.ACCENT)
		else:
			_line("• " + str(r[1]), &"Label").add_theme_font_size_override(&"font_size", 16)
	if rows.is_empty():
		_line(empty, &"MutedLabel")


func _line(text: String, variation: StringName) -> Label:
	var l := Label.new()
	l.text = text
	l.theme_type_variation = variation
	l.autowrap_mode = TextServer.AUTOWRAP_WORD_SMART
	_list.add_child(l)
	return l


func _tab(text: String, group: ButtonGroup, row: HBoxContainer) -> Button:
	var b := Button.new()
	b.text = text
	b.toggle_mode = true
	b.button_group = group
	b.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	b.pressed.connect(func() -> void:
		_scroll.scroll_vertical = 0
		refresh())
	row.add_child(b)
	return b
