from kivy.app import App
from kivy.compat import clock
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.lang import Builder
from kivy.properties import NumericProperty
from kivy.clock import Clock
from kivy.uix.image import Image


# Розмір вікна (для ПК)
Window.size = (450, 650)


# === КЛАСИ ДЛЯ ЕКРАНІВ ===
class MenuScreen(Screen):
    def go_game(self):
        self.manager.current = "game"

    def go_settings(self):
        self.manager.current = "settings"

    def exit_app(self):
        App.get_running_app().stop()


class GameScreen(Screen):
    score = NumericProperty(0)

    def on_pre_enter(self, *args):
        self.score = 0
        app = App.get_running_app()
        app.LEVEL = 0
        self.ids.level_complete.opacity = 0
        self.ids.fish.opacity = 1
        self.ids.fish.fish_index = 0
        return super().on_pre_enter(*args)

    def on_enter(self, *args):
        self.start_game()
        return super().on_enter(*args)

    def start_game(self):
        self.ids.fish.new_fish()

    def level_complete(self,*args):
        self.ids.level_complete.opacity = 1

    def go_menu(self):
        self.manager.transition.direction = "right"
        self.manager.current = "menu"


class SettingsScreen(Screen):
    def go_menu(self):
        self.manager.current = "menu"


# === КЛАС РИБИ ===
class Fish(Image):
    fish_index = 0
    hp_current = 0
    fish_current = None

    def on_touch_down(self, touch):
        if not self.collide_point(*touch.pos) or not self.opacity:
            return super().on_touch_down(touch)

        # Знаходимо GameScreen
        parent = self.parent
        while parent and not isinstance(parent, GameScreen):
            parent = parent.parent
        if not parent:
            return

        game_screen = parent
        app = App.get_running_app()

        # Клік по рибі
        self.hp_current -= 1
        game_screen.score += 1
        game_screen.ids.click_label.text = f"Clicks: {game_screen.score}"

        # Якщо риба "переможена"
        if self.hp_current <= 0:
            self.defeated()

            # Показуємо "LEVEL COMPLETE!" коротко після кожної перемоги
            game_screen.ids.level_complete.opacity = 1
            Clock.schedule_once(lambda dt: setattr(game_screen.ids.level_complete, "opacity", 0), 1.0)

            # Завантажуємо наступну рибу
            if len(app.LEVELS[app.LEVEL]) > self.fish_index + 1:
                self.fish_index += 1
                Clock.schedule_once(self.new_fish, 1.0)
            else:
                # Якщо рівень завершено — повертаємось до початку
                self.fish_index = 0
                Clock.schedule_once(game_screen.level_complete, 1.0)

        return True

    def defeated(self):
        self.opacity = 0


    def new_fish(self, *args):
        app = App.get_running_app()
        self.fish_current = app.LEVELS[app.LEVEL][self.fish_index]
        self.source = app.FISHES[self.fish_current]['source']
        self.hp_current = app.FISHES[self.fish_current]['hp']
        self.opacity = 1


# === ГОЛОВНИЙ КЛАС ЗАСТОСУНКУ ===
class ClickerApp(App):
    LEVEL = 0
    FISHES = {
        'fish1': {'source': 'assets/images/fish_01.png', 'hp': 10},
        'fish2': {'source': 'assets/images/fish_02.png', 'hp': 20}
    }
    LEVELS = [['fish1', 'fish1', 'fish2']]

    def build(self):
        sm = ScreenManager()
        sm.add_widget(MenuScreen(name="menu"))
        sm.add_widget(GameScreen(name="game"))
        sm.add_widget(SettingsScreen(name="settings"))
        return sm


if __name__ == "__main__":
    ClickerApp().run()