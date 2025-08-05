import random
from kivy.app import App
from kivy.uix.widget import Widget
from kivy.properties import NumericProperty, ListProperty, BooleanProperty
from kivy.clock import Clock
from kivy.graphics import Rectangle, Color
from kivy.core.window import Window
from kivy.uix.label import Label
from kivy.uix.button import Button

Window.size = (480, 800)  # Mobile-friendly aspect

PLANETS = [
    {"name": "Earth", "bg": (0.2, 0.4, 1), "gravity": -1.0},
    {"name": "Mars", "bg": (0.8, 0.3, 0.2), "gravity": -0.8},
    {"name": "Neptune", "bg": (0.1, 0.2, 0.4), "gravity": -1.2},
    {"name": "Jupiter", "bg": (0.8, 0.6, 0.2), "gravity": -1.5},
    {"name": "Saturn", "bg": (0.9, 0.8, 0.5), "gravity": -1.3},
    {"name": "Venus", "bg": (0.9, 0.6, 0.4), "gravity": -1.1},
    {"name": "Uranus", "bg": (0.5, 0.7, 1), "gravity": -1.4}
]

CHARACTERS = [
    {'name': 'Astronaut', 'color': (1,1,1), 'cost': 0},
    {'name': 'Alien', 'color': (0,1,0), 'cost': 200},
    {'name': 'Robot', 'color': (0.7,0.7,0.7), 'cost': 300}
]

POWERUPS = [
    {'name': 'Shield', 'cost': 100, 'desc': 'Become invincible for a short time!'},
    {'name': 'Double Jump', 'cost': 150, 'desc': 'Jump twice before landing!'},
    {'name': 'Speed Boost', 'cost': 200, 'desc': 'Run faster for a limited time!'},
    {'name': 'Star Magnet', 'cost': 250, 'desc': 'Attract stars from a distance!'}
]

class Player(Widget):
    velocity_y = NumericProperty(0)
    grounded = BooleanProperty(False)
    color = ListProperty([1,1,1])
    double_jump = BooleanProperty(False)
    jumps_left = NumericProperty(1)
    shield = BooleanProperty(False)
    shield_ticks = NumericProperty(0)

    def move(self, gravity):
        self.velocity_y += gravity
        self.y += self.velocity_y

        if self.y <= 120:  # Ground level
            self.y = 120
            self.velocity_y = 0
            self.grounded = True
            self.jumps_left = 2 if self.double_jump else 1
        else:
            self.grounded = False

        if self.shield:
            self.shield_ticks -= 1
            if self.shield_ticks <= 0:
                self.shield = False

    def jump(self, jump_power):
        if self.grounded:
            self.velocity_y = jump_power
            self.jumps_left = 1

def draw(self):
        # Kivy draws via canvas, handled by parent
        pass

class Obstacle(Widget):
    pass

class Star(Widget):
    pass

class ShopMenu(Widget):
    def __init__(self, game, **kwargs):
        super().__init__(**kwargs)
        self.game = game
        self.size = (Window.width, Window.height)
        self.pos = (0, 0)
        self.bg = Color(0, 0, 0, 0.9)
        self.bg_rect = Rectangle(pos=self.pos, size=self.size)
        self.canvas.before.add(self.bg)
        self.canvas.before.add(self.bg_rect)
        self.labels = []
        self.buttons = []
        self.current_y = Window.height - 80

        # Title
        self.title = Label(text="Shop", pos=(Window.width/2-50, self.current_y), size_hint=(None,None), color=(1,1,0,1), font_size=32)
        self.add_widget(self.title)
        self.current_y -= 60

        # Characters
        self.add_widget(Label(text="Characters", pos=(20, self.current_y), size_hint=(None,None), color=(1,1,1,1), font_size=24))
        self.current_y -= 40
        for idx, char in enumerate(CHARACTERS):
            owned = char['name'] in self.game.unlocked_characters
            txt = f"{char['name']} (Cost: {char['cost']}★)"
            if owned:
                txt += " [Owned]"
            btn = Button(text=txt, pos=(40, self.current_y), size=(320, 40), size_hint=(None,None),
                         background_color=char['color'] + (1,))
            def make_select(idx=idx):
                def select_char(instance):
                    self.game.purchase_character(idx)
                return select_char
            btn.bind(on_release=make_select(idx))
            self.add_widget(btn)
            self.current_y -= 45

        # Powerups
        self.current_y -= 15
        self.add_widget(Label(text="Powerups (One Use)", pos=(20, self.current_y), size_hint=(None,None), color=(1,1,1,1), font_size=24))
        self.current_y -= 40
        for idx, pu in enumerate(POWERUPS):
            btn = Button(text=f"{pu['name']} ({pu['cost']}★) - {pu['desc']}", pos=(40, self.current_y), size=(360, 40), size_hint=(None,None))
            def make_buy(idx=idx):
                def buy_pu(instance):
                    self.game.purchase_powerup(idx)
                return buy_pu
            btn.bind(on_release=make_buy(idx))
            self.add_widget(btn)
            self.current_y -= 45

        # Close Button
        self.closebtn = Button(text="Close", pos=(Window.width-120, 30), size=(100,40), size_hint=(None,None))
        self.closebtn.bind(on_release=self.close)
        self.add_widget(self.closebtn)

    def close(self, *args):
        self.parent.remove_widget(self)

class SpaceRunGame(Widget):
    player = None
    obstacles = ListProperty([])
    stars = ListProperty([])
    score = NumericProperty(0)
    stars_collected = NumericProperty(0)
    mission_complete = BooleanProperty(False)
    planet_index = 0
    planet = PLANETS[0]
    mission_label = None

    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.bg_color = self.planet['bg']
        with self.canvas.before:
            self.bg = Color(*self.bg_color)
            self.bg_rect = Rectangle(pos=self.pos, size=Window.size)
        self.bind(pos=self.update_bg, size=self.update_bg)
        self.player = Player(size=(64, 64), pos=(80, 120))
        self.add_widget(self.player)
        self.mission_label = Label(text=self.get_mission_text(), pos=(20, Window.height-60), size_hint=(None, None), color=(1,1,1,1), font_size=22)
        self.score_label = Label(text="Stars: 0", pos=(Window.width-130, Window.height-60), size_hint=(None, None), color=(1,1,0,1), font_size=22)
        self.shopbtn = Button(text="Shop", pos=(Window.width-120, 10), size=(100, 40), size_hint=(None,None))
        self.shopbtn.bind(on_release=self.toggle_shop)
        self.add_widget(self.mission_label)
        self.add_widget(self.score_label)
        self.add_widget(self.shopbtn)
        self.add_widget(self.mission_label)
        Clock.schedule_interval(self.update, 1/60.)
        self.spawn_counter = 0
        self.planet_timer = 0

    def update_bg(self, *args):
        self.bg_rect.size = Window.size
        self.bg_rect.pos = self.pos

    def get_mission_text(self):
        return f"Planet: {self.planet['name']} - Collect 5 stars!"
    
    def get_selected_character_color(self):
        for char in CHARACTERS:
            if char['name'] == self.selected_character:
                return char['color']
        return (1,1,1)

    def on_touch_down(self, touch):
        self.player.jump(jump_power=20)


    def toggle_shop(self, *args):
        if not self.shop_open:
            self.shop_open = True
            self.add_widget(ShopMenu(self))
        else:
            for child in self.children:
                if isinstance(child, ShopMenu):
                    self.remove_widget(child)
            self.shop_open = False

    def update(self, dt):
        self.bg.rgba = self.planet['bg'] + (1,)
        self.player.color = self.get_selected_character_color()
        self.player.move(self.planet['gravity'])

        # Spawn obstacles and stars
        self.spawn_counter += 1
        if self.spawn_counter % 90 == 0:
            obs = Obstacle(size=(random.randint(40,80), random.randint(40,80)),
                           pos=(Window.width, 120))
            self.add_widget(obs)
            self.obstacles.append(obs)
        if self.spawn_counter % 60 == 0:
            star = Star(size=(32,32), pos=(Window.width, random.randint(200, Window.height-100)))
            self.add_widget(star)
            self.stars.append(star)

        # Move and remove obstacles/stars
        for obs in list(self.obstacles):
            obs.x -= 6
            if obs.x < -100:
                self.remove_widget(obs)
                self.obstacles.remove(obs)
            elif obs.collide_widget(self.player):
                self.game_over()

        for star in list(self.stars):
            star.x -= 6
            if star.x < -50:
                self.remove_widget(star)
                self.stars.remove(star)
            elif star.collide_widget(self.player):
                self.remove_widget(star)
                self.stars.remove(star)
                self.stars_collected += 1
                self.score += 1

        # Mission check
        if not self.mission_complete and self.stars_collected >= 5:
            self.mission_complete = True
            self.planet_timer = 120  # 2 seconds before next planet

        if self.mission_complete:
            self.planet_timer -= 1
            self.mission_label.text = "Mission complete! Next planet..."
            if self.planet_timer <= 0:
                self.next_planet()

        # Update score/mission label
        if not self.mission_complete:
            self.mission_label.text = self.get_mission_text() + f"  Score: {self.score}"

    def next_planet(self):
        # Reset for next planet
        self.planet_index = (self.planet_index + 1) % len(PLANETS)
        self.planet = PLANETS[self.planet_index]
        self.bg_color = self.planet['bg']
        self.stars_collected = 0
        self.mission_complete = False
        self.mission_label.text = self.get_mission_text()
        # Remove all obstacles/stars
        for o in self.obstacles + self.stars:
            self.remove_widget(o)
        self.obstacles.clear()
        self.stars.clear()

    def game_over(self):
        Clock.unschedule(self.update)
        self.mission_label.text = f"Game Over! Final Score: {self.score}"

     # --- Shop Methods ---

    def purchase_character(self, idx):
        char = CHARACTERS[idx]
        if char['name'] in self.unlocked_characters:
            # Select
            self.selected_character = char['name']
        else:
            if self.score >= char['cost']:
                self.score -= char['cost']
                self.unlocked_characters.append(char['name'])
                self.selected_character = char['name']
                self.score_label.text = f"Stars: {self.score}"

    def purchase_powerup(self, idx):
        pu = POWERUPS[idx]
        if self.score >= pu['cost']:
            self.score -= pu['cost']
            if pu['name'] == 'Shield':
                self.player.shield = True
                self.player.shield_ticks = 240  # 4 seconds at 60fps
            elif pu['name'] == 'Double Jump':
                self.player.double_jump = True
                Clock.schedule_once(self.disable_double_jump, 8)  # 8 seconds
            self.score_label.text = f"Stars: {self.score}"

    def disable_double_jump(self, dt):
        self.player.double_jump = False   

class SpaceRunApp(App):
    def build(self):
        root = SpaceRunGame()
        return root

if __name__ == '__main__':
    SpaceRunApp().run()