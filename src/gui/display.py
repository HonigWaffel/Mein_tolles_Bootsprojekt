from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock 
import random

class home_view(FloatLayout):
    def __init__(self, app,**kwargs):
        super().__init__(**kwargs)

        self.app = app


        #self.add_widget(Image(source='/Users/paul/Desktop/Sirius 26 - Skål/Skal Logo/skalnurlogo.png',
         #               size_hint = (0.12, 0.12),
          #              pos_hint = {'x':0,'top': 1}))

        self.head = Label(text='BOOTSDATEN',
                              font_size = 40,
                              color = "#000000",
                              size_hint = (1, 0.1),
                              pos_hint = {'top':1})

        self.add_widget(self.head)

        self.tiefe_label = Label(text='DEPTH',
                                 font_size = 50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'x':0.1, 'top':0.7})
        self.add_widget(self.tiefe_label)

        self.tiefe_wert = Label(text='0.0 m',
                                font_size = 70,
                                color = '#006666',
                                size_hint = (0.4, 0.15),
                                pos_hint = {'x':0.1, 'top':0.6})
        self.add_widget(self.tiefe_wert)

        self.speed_label = Label(text='SPEED',
                                 font_size = 50,
                                 color = "#000000",
                                 size_hint = (0.4, 0.1),
                                 pos_hint = {'right':0.9, 'top':0.7})
        self.add_widget(self.speed_label)

        self.speed_wert = Label(text='0.0 kn',
                                font_size = 70,
                                color = '#006666',
                                size_hint = (0.4, 0.15),
                                pos_hint = {'right':0.9, 'top':0.6})
        self.add_widget(self.speed_wert)


        self.button_1 = Button(text='MENÜ',
                               size_hint=(0.08, 0.08),
                               bold=True,
                               background_color = '#33cccc',
                               pos_hint ={'right':1, 'bottom':1})
        self.button_1.bind(on_press=self.button_behavior)
        self.add_widget(self.button_1)

        Clock.schedule_interval(self.update_daten, 1) # Update der Daten jede Sekunde
    
    def button_behavior(self, *args):
        self.app.screen_manager.current = 'menuview'

# Random Ausgabe von Werten der Tiefe
    def update_daten(self, dt): 
        tiefe = round(random.uniform(1.0,20.0),1)
        self.tiefe_wert.text = f'{tiefe} m'
        speed = round(random.uniform(1.0,12.0),1)
        self.speed_wert.text = f'{speed} kn'

class menu_view(FloatLayout):
    def __init__(self, app,**kwargs):
        super().__init__(**kwargs)
        
        self.app = app

        self.Menue = Label(text='MENÜ',
                              font_size = 30,
                              color = '#33cccc',
                              size_hint = (1, 0.2),
                              pos_hint = {'top': 1})
                            
        self.add_widget(self.Menue)

        self.button_2 = Button(text='EXIT',
                               size_hint=(0.08, 0.08),
                               bold=True,
                               background_color = '#33cccc',
                               pos_hint ={'right':1, 'bottom':1})
        self.button_2.bind(on_press=self.button_behavior)
        self.add_widget(self.button_2)

    
    def button_behavior(self, *args):
        self.app.screen_manager.current = 'homeview'


class Schiffsmonitor(App):
    def __init__(self, config=None, parser=None, **kwargs):
        super().__init__(**kwargs)
        self.config_data = config
        self.parser = parser

    def build (self):
        Window.clearcolor = (1, 1, 1, 1)
        self.screen_manager = ScreenManager()

        self.home_view = home_view()
        screen = Screen(name='homeview')
        screen.add_widget(self.home_view)
        self.screen_manager.add_widget(screen)

        self.menu_view = menu_view()
        screen = Screen(name='menuview')
        screen.add_widget(self.menu_view)
        self.screen_manager.add_widget(screen)


        return self.screen_manager
