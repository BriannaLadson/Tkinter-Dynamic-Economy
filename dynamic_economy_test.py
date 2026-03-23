#Imports
from tkinter import *
from tkinter import ttk
import random
from cqcalendar import CQCalendar


#UI
class Root(Tk):
	def __init__(self):
		super().__init__()
		self.state("zoomed")
		
		self.game = game = Game(self)
		self.calendar = game.calendar
		
		self.running = False
				
		#Calendar
		calendar_fr = Frame(self)
		calendar_fr.pack()
		
		self.time_var = StringVar()
		self.time_lbl = Label(calendar_fr, textvariable=self.time_var)
		self.time_lbl.pack()
		
		self.date_var = StringVar()
		self.date_lbl = Label(calendar_fr, textvariable=self.date_var)
		self.date_lbl.pack()
		
		self.play_pause_btn = Button(calendar_fr, text="Play", command=self.toggle_play_pause)
		self.play_pause_btn.pack()
		
		#Bottom Frame
		bottom_fr = Frame(self)
		bottom_fr.pack(fill=BOTH, expand=1)
		
		#Notebook Frame
		notebook_fr = Frame(bottom_fr)
		notebook_fr.pack(side=LEFT, fill=Y)
		
		#Notebook Town
		self.town_var = StringVar()
		notebook_lbl = Label(notebook_fr, textvariable=self.town_var)
		notebook_lbl.pack()
		
		#Info Notebook
		self.info_notebook = InfoNotebook(notebook_fr)
		self.info_notebook.pack(fill=BOTH, expand=1)
		
		#Tile Map
		self.tile_map = TileMap(bottom_fr, game)
		self.tile_map.pack(side=LEFT, fill=BOTH, expand=1)
		
		self.update_calendar()
		
	def update_town(self):
		selected_town = self.tile_map.selected_town
		
		if selected_town == None:
			self.town_var.set("")
			
		else:
			self.town_var.set(selected_town.name)
			
		self.info_notebook.town = selected_town
			
		for tab in self.info_notebook.tabs:
			tab.bind_town(selected_town)
		
	def update_calendar(self):
		calendar = self.calendar
		
		self.time_var.set(f"Time: {calendar.time_string()}")
		
		self.date_var.set(f"Date: {calendar.date_string()}")
		
	def toggle_play_pause(self):
		self.running = not self.running
		
		if self.running:
			self.play_pause_btn.config(text="Pause")
			self.inc_time()
			
		else:
			self.play_pause_btn.config(text="Play")
			
			
	def inc_time(self):
		if not self.running:
			return
			
		self.calendar.update(ticks=5)
		
		self.update_calendar()
		
		self.after(63, self.inc_time)
			
		
class TileMap(Canvas):
	def __init__(self, parent, game):
		super().__init__(parent, highlightbackground="black", highlightthickness=2)
		
		self.root = game.root
		
		self.game = game
		
		self.map_size = game.map_size
		
		self.selected_town = None
		
		self.bind("<Configure>", self.update_map)
		
		self.bind("<Button-1>", self.on_click)
		
	def on_click(self, event):
		tile_width = self.winfo_width() / self.map_size
		tile_height = self.winfo_height() / self.map_size
		
		x = int(event.x // tile_width)
		y = int(event.y // tile_height)
		
		for town in self.game.towns:
			if town.x == x and town.y == y:
				self.selected_town = town
				break
				
		else:
			self.selected_town = None
		
		self.root.update_town()
		
		self.update_map()
		
	def update_map(self, event=None):
		self.delete("all")
		
		self.update_idletasks()
		
		self.draw_tiles()
		
		self.draw_towns()
		
	def draw_tiles(self):
		canvas_width = self.winfo_width()
		canvas_height = self.winfo_height()
		
		tile_width = canvas_width / self.map_size
		tile_height = canvas_height / self.map_size
		
		for y in range(self.map_size):
			for x in range(self.map_size):
				tx = x * tile_width
				ty = y * tile_height
				
				tx1 = tx + tile_width
				ty1 = ty + tile_height
				
				fill_color = ""
				
				if self.selected_town:
					if self.selected_town.x == x and self.selected_town.y == y:
						fill_color = "yellow"
				
				self.create_rectangle(
					tx, ty,
					tx1, ty1,
					width=2,
					fill=fill_color,
				)
				
	def draw_towns(self):
		tile_width = self.winfo_width() / self.map_size
		tile_height = self.winfo_height() / self.map_size
		
		font_size = int(min(tile_width, tile_height) * 0.35)
		
		for town in self.game.towns:
			cx = (town.x + 0.5) * tile_width
			cy = (town.y + 0.5) * tile_height
			
			self.create_text(
				cx, cy,
				text="T",
				font=("Arial", font_size, "bold")
			)
			
class InfoNotebook(ttk.Notebook):
	def __init__(self, parent):
		super().__init__(parent)
		
		self.town = None
		
		self.citizens_tab = CitizensTab(self)
		self.resources_tab = ResourcesTab(self)
		self.items_tab = ItemsTab(self)
		self.price_tab = PriceTab(self)
		
		self.add(self.citizens_tab, text="Citizens")
		self.add(self.resources_tab, text="Resources")
		self.add(self.items_tab, text="Items")
		self.add(self.price_tab, text="Price")
		
		self.tabs = [
			self.citizens_tab,
			self.resources_tab,
			self.items_tab,
			self.price_tab,
		]
		
	def update_tabs(self):
		for tab in self.tabs:
			tab.update_tab()
			
class Tab(Frame):
	def __init__(self, parent):
		super().__init__(parent)
		
		self.parent = parent
		
		self.town = None
		
	def bind_town(self, town):
		if self.town is not None and self.update_tab in self.town.update_callbacks:
			self.town.update_callbacks.remove(self.update_tab)
		
		self.town = town
		
		if self.town is not None:
			self.town.update_callbacks.append(self.update_tab)
		
		self.update_tab()
		
	def update_tab(self):
		pass
		
class CitizensTab(Tab):
	def __init__(self, parent):
		super().__init__(parent)
		
	def update_tab(self):
		self.town = town = self.parent.town
		
		if not town == None:
			for child in self.winfo_children():
				child.destroy()
			
			for profession in town.professions:
				profession_num = town.professions[profession]
				
				lbl = Label(self, text=f"{profession.name}: {profession_num}")
				lbl.pack(fill=X)
		
class ResourcesTab(Tab):	
	def __init__(self, parent):
		super().__init__(parent)
		
	def update_tab(self):
		self.town = town = self.parent.town
		
		if not town == None:
			for child in self.winfo_children():
				child.destroy()
				
			for resource in town.resources:
				resource_num = town.resources[resource]
			
				lbl = Label(self, text=f"{resource.capitalize()}: {resource_num}")
				lbl.pack(fill=X)
				
class ItemsTab(Tab):
	def __init__(self, parent):
		super().__init__(parent)
		
	def update_tab(self):
		self.town = town = self.parent.town
		
		if not town == None:
			for child in self.winfo_children():
				child.destroy()
				
			for item in town.items_quantity:
				item_quantity = town.items_quantity[item]
			
				lbl = Label(self, text=f"{item.name}: {item_quantity}")
				lbl.pack(fill=X)
				
class PriceTab(Tab):	
	def __init__(self, parent):
		super().__init__(parent)
		
	def update_tab(self):
		self.town = town = self.parent.town
		
		if not town == None:
			for child in self.winfo_children():
				child.destroy()
				
			for item in town.price_modifiers:
				modified_price = town.get_modified_price(item)
				
				lbl = Label(self, text=f"{item.name}: ${item.base_value} | ${modified_price}")
				lbl.pack(fill=X)

#Game Logic			
class Game:
	def __init__(self, root):
		self.root = root
		
		self.calendar = CQCalendar()
		
		self.calendar.on_day(self.daily_update)
		
		self.map_size = 20
		
		self.town_num = 20
		
		self.towns = []
		
		self.name_prefixes = [
			"Oak",
			"Stone",
			"River",
			"Ash",
			"Iron",
			"Green",
			"Thorn",
			"Wolf",
			"Red",
			"Shadow",
			"Silver",
			"Frost",
			"Ember",
			"Raven",
			"Golden",
			"Ego",
			"Night",
			"Day",
			"Hollow",
			"Sun",
		]
		
		self.name_suffixes = [
			"den",
			"vale",
			"wood",
			"ridge",
			"hollow",
			"crest",
			"fall",
			"keep",
			"ford",
			"reach",
			"run",
			"brook",
			"field",
			"watch",
			"gate",
			"port",
			"haven",
			"pass",
			"peak",
			"shore",
		]
		
		self.professions = [
			Miner(),
			TreeCutter(),
			WoodBurner(),
			Smelter(),
			Blacksmith(),
		]
		
		self.items = {
			"Wood": Item("Wood", 2),
			"Coal": Item("Coal", 3),
			"Ore": Item("Ore", 4),
			"Metal": Item("Metal", 5),
			"Weapon": Item("Weapon", 6)
		}
		
		self.generate_towns()
		
	def generate_towns(self):
		for _ in range(self.town_num):
			prefix = random.choice(self.name_prefixes)
			suffix = random.choice(self.name_suffixes)
			name = prefix + suffix
			
			x = random.randint(0, self.map_size - 1)
			y = random.randint(0, self.map_size - 1)
			
			if self.validate_town(x, y):
				self.towns.append(Town(x, y, name, self))
				
	def validate_town(self, x, y):
		for town in self.towns:
			if town.x == x and town.y == y:
				return False
				
		return True
		
	def daily_update(self, calendar):
		if calendar.hour == 12 and not calendar.is_pm:
			for town in self.towns:
				town.run_town_production()
		
class Town:
	def __init__(self, x, y, name, game):
		self.game = game
		
		self.x = x
		self.y = y
		
		self.name = name
		
		self.resources = {
			"trees": random.randint(0, 100),
			"mineral": random.randint(0, 100),
		}
		
		self.professions = {}
		
		for profession in game.professions:
			self.professions[profession] = random.randint(0, 100)
			
		self.items_quantity = {}
		
		self.price_modifiers = {}
		
		self.update_callbacks = []
		
		self.populate_items()
		
	def run_town_production(self):
		for profession in self.professions:
			if hasattr(profession, "produce"):
				profession.produce(self)
				
		for callback in self.update_callbacks:
			callback()
			
	def populate_items(self):
		for item in self.game.items.values():
			self.items_quantity[item] = 0
			
			self.price_modifiers[item] = 0
				
	def mod_item_quantity(self, item, mod):
		if not item in self.items_quantity:
			self.items_quantity[item] = 0
			
		quantity = self.items_quantity[item]
		
		quantity += mod
		
		if quantity < 0:
			quantity = 0
			
		self.items_quantity[item] = quantity
		
	def mod_price_modifier(self, item, mod):
		if not item in self.price_modifiers:
			self.price_modifiers[item] = 0
			
		cur_mod = self.price_modifiers[item]
		
		cur_mod += mod
			
		self.price_modifiers[item] = cur_mod
		
	def get_modified_price(self, item):
		base_value = item.base_value
		
		price_mod = self.price_modifiers[item]
		
		modified_price = ((base_value * price_mod) // 100) + base_value

		if modified_price < 1:
			modified_price = 1

		return modified_price		
		
#Professions
class Miner:
	def __init__(self):
		self.name = "Miner"
		
	def produce(self, town):
		miner_num = town.professions[self]
		
		mineral = town.resources["mineral"]
		
		game = town.game
		
		ore_obj = game.items["Ore"]
		
		for _ in range(miner_num):
			if random.randint(0, 100) <= mineral:
				
				town.mod_item_quantity(ore_obj, 1)
		
class TreeCutter:
	def __init__(self):
		self.name = "Tree Cutter"
		
	def produce(self, town):
		tree_cutter_num = town.professions[self]
		
		trees = town.resources["trees"]
		
		game = town.game
		
		wood = game.items["Wood"]
		
		for _ in range(tree_cutter_num):
			if random.randint(0, 100) <= trees:
				town.mod_item_quantity(wood, 1)
		
class WoodBurner:
	def __init__(self):
		self.name = "Wood Burner"
		
	def produce(self, town):
		wood_burner_num = town.professions[self]
		
		wood_obj = town.game.items["Wood"]
		
		coal_obj = town.game.items["Coal"]
		
		for _ in range(wood_burner_num):
			wood_quantity = town.items_quantity[wood_obj]
			
			if wood_quantity == 0:
				town.mod_price_modifier(wood_obj, 1)
				
			else:
				town.mod_item_quantity(wood_obj, -1)
				town.mod_price_modifier(wood_obj, -1)
				
				town.mod_item_quantity(coal_obj, 1)
		
class Smelter:
	def __init__(self):
		self.name = "Smelter"
		
	def produce(self, town):
		smelter_num = town.professions[self]
		
		coal_obj = town.game.items["Coal"]
		metal_obj = town.game.items["Metal"]
		ore_obj = town.game.items["Ore"]
		
		for _ in range(smelter_num):
			coal_quantity = town.items_quantity[coal_obj]
			
			if coal_quantity == 0:
				town.mod_price_modifier(coal_obj, 1)
				
			ore_quantity = town.items_quantity[ore_obj]
			
			if ore_quantity == 0:
				town.mod_price_modifier(ore_obj, 1)
			
				
			if coal_quantity > 0 and ore_quantity > 0:
				town.mod_item_quantity(coal_obj, -1)
				town.mod_item_quantity(ore_obj, -1)
				
				town.mod_price_modifier(coal_obj, -1)
				town.mod_price_modifier(ore_obj, -1)
				
				town.mod_item_quantity(metal_obj, 1)
		
class Blacksmith:
	def __init__(self):
		self.name = "Blacksmith"
	
	def produce(self, town):
		blacksmith_num = town.professions[self]
		
		coal_obj = town.game.items["Coal"]
		metal_obj = town.game.items["Metal"]
		weapon_obj = town.game.items["Weapon"]
		
		for _ in range(blacksmith_num):
			coal_quantity = town.items_quantity[coal_obj]
			
			if coal_quantity == 0:
				town.mod_price_modifier(coal_obj, 1)
				
			metal_quantity = town.items_quantity[metal_obj]
			
			if metal_quantity == 0:
				town.mod_price_modifier(metal_obj, 1)
				
			if coal_quantity > 0 and metal_quantity > 0:
				town.mod_item_quantity(coal_obj, -1)
				town.mod_item_quantity(metal_obj, -1)
				
				town.mod_price_modifier(coal_obj, -1)
				town.mod_price_modifier(metal_obj, -1)
				
				town.mod_item_quantity(weapon_obj, 1)

#Items
class Item:
	def __init__(self, name="Item", base_value=1):
		self.name = name
		
		self.base_value = base_value

			
if __name__ == "__main__":
	root = Root()
	
	root.mainloop()