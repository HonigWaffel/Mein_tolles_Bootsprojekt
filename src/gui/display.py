from kivy.app import App
from kivy.uix.gridlayout import GridLayout
from kivy.uix.image import Image
from kivy.uix.label import Label
from kivy.uix.button import Button
from kivy.uix.screenmanager import ScreenManager, Screen
from kivy.core.window import Window
from kivy.uix.floatlayout import FloatLayout
from kivy.clock import Clock
from datetime import datetime
from kivy.graphics import Color, Rectangle, Line, Ellipse
from kivy.uix.dropdown import DropDown
from kivy.uix.boxlayout import BoxLayout
from kivy.uix.widget import Widget
import math
import subprocess
from kivy.uix.popup import Popup
from kivy.uix.slider import Slider
import os
import glob

# =============================================================================
# HELPER CLASSES
# =============================================================================

# Globale Konfiguration

def safe_float(value):
    try:
        return float(value)
    except (ValueError, TypeError):
        return 0.0
    
class GetData:
    """Klasse um Daten aus Parser zu holen"""
    @staticmethod
    def get_display_value(display_type, myself):

        tiefe = safe_float(getattr(myself.app.parser, 'depth', 0.0))
        speed = safe_float(getattr(myself.app.parser, 'speed', 0.0))
        wasser_temp = safe_float(getattr(myself.app.parser, 'watertemp', 0.0))
        log = safe_float(getattr(myself.app.parser, 'log', 0.0))
        wind = safe_float(getattr(myself.app.parser, 'wind', 0.0))

        values = {
            'tiefe': lambda: f"{tiefe:.2f} m",
            'speed': lambda: f"{speed:.2f} kn",
            'wasser_temp': lambda: f"{wasser_temp:.2f}°C",
            'log': lambda: f"{log:.2f} nm",
            'wind': lambda: f"{wind:.2f} kn",
            'leer': lambda: ''
        }
        return values.get(display_type, lambda: '')()


class DisplayHelper:
    """Hilfsklasse für Anzeige-Funktionalität"""
    
    TITEL_MAPPING = {
        'tiefe': 'TIEFE',
        'wasser_temp': 'WASSER',
        'log': 'LOG',
        'wind': 'WIND',
        'speed': 'STW',
        'leer': ''
    }
    
    @classmethod
    def get_titel(cls, display_type):
        return cls.TITEL_MAPPING.get(display_type, '')
    

class BaseView(FloatLayout):
    """Basisklasse für alle Views mit gemeinsamer Funktionalität"""
    
    def __init__(self, background_color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        
        with self.canvas.before:
            Color(*background_color)
            self.rect = Rectangle(size=self.size, pos=self.pos)
        self.bind(size=self._update_rect, pos=self._update_rect)
    
    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size
    
    def create_button(self, text, size_hint, pos_hint, callback, **kwargs):
        """Erstellt einen standardisierten Button"""
        button = Button(
            text=text,
            size_hint=size_hint,
            bold=True,
            background_color=kwargs.pop('background_color', '#33cccc'),
            pos_hint=pos_hint,
            **kwargs
        )
        button.bind(on_press=callback)
        self.add_widget(button)
        return button
    
    def create_label(self, text, font_size, color, size_hint, pos_hint, **kwargs):
        """Erstellt ein standardisiertes Label"""
        label = Label(
            text=text,
            font_size=font_size,
            color=color,
            size_hint=size_hint,
            pos_hint=pos_hint,
            **kwargs
        )
        self.add_widget(label)
        return label

# =============================================================================
# ANZEIGE KONFIGURATION
# =============================================================================

class AnzeigeKonfiguration:
    def __init__(self):
        self.links_oben_anzeige = 'tiefe'
        self.mitte_oben_anzeige = 'speed'
        self.rechts_oben_anzeige = 'wind'
        self.links_mitte_anzeige = 'tiefe'
        self.mitte_mitte_anzeige = 'speed'
        self.rechts_mitte_anzeige = 'wind'
        self.links_unten_anzeige = 'wasser_temp'
        self.rechts_unten_anzeige = 'log'


    def update_konfiguration(self, links_oben, mitte_oben, rechts_oben, links_mitte, mitte_mitte, rechts_mitte, links_unten, rechts_unten):
        self.links_oben_anzeige = links_oben
        self.mitte_oben_anzeige = mitte_oben
        self.rechts_oben_anzeige = rechts_oben
        self.links_mitte_anzeige = links_mitte
        self.mitte_mitte_anzeige = mitte_mitte
        self.rechts_mitte_anzeige = rechts_mitte
        self.links_unten_anzeige = links_unten
        self.rechts_unten_anzeige = rechts_unten

# Globale Instanz der Konfiguration
anzeige_config = AnzeigeKonfiguration()

# =============================================================================
# POPUP CLASSES
# =============================================================================

class HelligkeitPopup(Popup):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.title = 'Helligkeit einstellen'
        self.size_hint = (0.6, 0.4)
        self.auto_dismiss = False
        
        app = App.get_running_app()
        self.aktuelle_helligkeit = getattr(app, 'aktuelle_helligkeit', 100)
        
        content = BoxLayout(orientation='vertical', spacing=10, padding=10)
        
        self.helligkeit_label = Label(
            text=f'Helligkeit: {int(self.aktuelle_helligkeit)}%',
            font_size=24,
            size_hint=(1, 0.3)
        )
        content.add_widget(self.helligkeit_label)
        
        self.helligkeit_slider = Slider(
            min=0,
            max=100,
            value=self.aktuelle_helligkeit,
            step=1,
            size_hint=(1, 0.3)
        )
        self.helligkeit_slider.bind(value=self.update_helligkeit_label)
        content.add_widget(self.helligkeit_slider)
        
        button_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint=(1, 0.3))
        
        self.uebernehmen_btn = Button(
            text='Übernehmen',
            background_color='#33cccc'
        )
        self.uebernehmen_btn.bind(on_press=self.uebernehmen_helligkeit)
        button_layout.add_widget(self.uebernehmen_btn)
        
        self.abbrechen_btn = Button(
            text='Abbrechen',
            background_color='#cccccc'
        )
        self.abbrechen_btn.bind(on_press=self.dismiss)
        button_layout.add_widget(self.abbrechen_btn)
        
        content.add_widget(button_layout)
        self.content = content
        
    def update_helligkeit_label(self, instance, value):
        self.helligkeit_label.text = f'Helligkeit: {int(value)}%'
    
    def uebernehmen_helligkeit(self, instance):
        helligkeit = int(self.helligkeit_slider.value)
        # Helligkeit in der Haupt-App setzen
        app = App.get_running_app()
        if hasattr(app, 'set_software_helligkeit'):
            app.set_software_helligkeit(helligkeit)
        
        app.aktuelle_helligkeit = helligkeit
        self.dismiss()


class BrightnessApp(App):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.aktuelle_helligkeit = 100
        self.original_colors = {}
    
    def set_software_helligkeit(self, helligkeit):
        """Passt die Helligkeit aller Widgets softwarebasiert an"""
        brightness_factor = helligkeit / 100.0
        
        # Haupt-Hintergrund anpassen
        self.apply_brightness_to_window(brightness_factor)
        # Alle root-Widgets durchlaufen und Farben anpassen
        if self.root:
            self.adjust_widget_brightness(self.root, brightness_factor)
    
    def apply_brightness_to_window(self, brightness_factor):
        """Passt den Fensterhintergrund an"""
        Window.clearcolor = (
            Window.clearcolor[0] * brightness_factor,
            Window.clearcolor[1] * brightness_factor, 
            Window.clearcolor[2] * brightness_factor,
            Window.clearcolor[3]  # Alpha unverändert
        )
    
    def adjust_widget_brightness(self, widget, brightness_factor):
        """Passt die Farben eines Widgets und seiner Kinder an"""
        # Hintergrundfarbe anpassen falls vorhanden
        if hasattr(widget, 'background_color'):
            original_color = self.original_colors.get(widget, widget.background_color)
            widget.background_color = (
                original_color[0] * brightness_factor,
                original_color[1] * brightness_factor,
                original_color[2] * brightness_factor,
                original_color[3]
            )
            self.original_colors[widget] = original_color
        # Textfarbe anpassen für Label/Button
        if hasattr(widget, 'color'):
            original_color = self.original_colors.get(f"{widget}_color", widget.color)
            widget.color = (
                original_color[0] * brightness_factor,
                original_color[1] * brightness_factor, 
                original_color[2] * brightness_factor,
                original_color[3]
            )
            self.original_colors[f"{widget}_color"] = original_color
        
        # Rekursiv für Kinder
        if hasattr(widget, 'children'):
            for child in widget.children:
                self.adjust_widget_brightness(child, brightness_factor)

            
            


# =============================================================================
# VIEW CLASSES
# =============================================================================

class HomeView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app            = app
        self._setup_ui()
    
    def _setup_ui(self):
        #Logo
        self.add_widget(Image(
            source='/home/Indy/Desktop/Master_Code/src/images/skalnurlogo.png',
            size_hint = (0.12, 0.12),
            pos_hint = {'x':0,'top': 1}
        ))
        
        # Überschrift
        self.create_label('BOOTSDATEN', 40, "#000000", (1, 0.1), {'top': 1})

        # Anzeige von Datum und Uhrzeit
        self.datum_label = self.create_label(text='',
                                            font_size = 20,
                                            color='#000000',
                                            size_hint = (0.3,0.05),
                                            pos_hint= {'right':1, 'top':0.98}, 
                                            halign = 'right') # Text rechtsbündig
        
        
        self.uhrzeit_label = self.create_label(text='',
                                            font_size = 20,
                                            color='#000000',
                                            size_hint = (0.3,0.05),
                                            pos_hint= {'right':1, 'top':0.95}, 
                                            halign = 'right') # Text rechtsbündig)
        
         # Anzeigebereiche
        self._setup_display_areas()

        # Menü Button
        self.create_button('MENÜ', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.button_behavior)

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_daten, self.app.config_data.UPDATE_INTERVAL_MS/1000)
 
        self.update_uhrzeit()
        self.update_anzeige_titel()
        self.update_anzeigen()


    def _setup_display_areas(self):
        """Setup für alle Anzeigebereiche"""
        # Links-Oben Bereich
        self.links_oben_label = self.create_label('', 50, "#000000", 
                                                (0.4, 0.08), {'x': 0, 'top': 0.85})
        self.links_oben_wert = self.create_label('', 70, '#006666', 
                                               (0.4, 0.12), {'x': 0, 'top': 0.75}, halign='right')
       
        # Mitte-Oben Bereich
        self.mitte_oben_label = self.create_label('', 50, "#000000", 
                                                (0.4, 0.08), {'right': 0.7, 'top': 0.85})
        self.mitte_oben_wert = self.create_label('', 70, '#006666', 
                                               (0.4, 0.12), {'right': 0.7, 'top': 0.75})

        # Rechts-Oben Bereich
        self.rechts_oben_label = self.create_label('', 50, "#000000", 
                                                 (0.4, 0.08), {'right': 1, 'top': 0.85})
        self.rechts_oben_wert = self.create_label('', 70, '#006666', 
                                                (0.4, 0.12), {'right': 1, 'top': 0.75})

        # Links-Mitte Bereich
        self.links_mitte_label = self.create_label('', 50, "#000000", 
                                                 (0.4, 0.08), {'x': 0, 'top': 0.55})
        self.links_mitte_wert = self.create_label('', 70, '#006666', 
                                                (0.4, 0.12), {'x': 0, 'top': 0.47})

        # Mitte-Mitte Bereich
        self.mitte_mitte_label = self.create_label('', 50, "#000000", 
                                                 (0.4, 0.08), {'right': 0.7, 'top': 0.55})
        self.mitte_mitte_wert = self.create_label('', 70, '#006666', 
                                                (0.4, 0.12), {'right': 0.7, 'top': 0.47})

        # Rechts-Mitte Bereich
        self.rechts_mitte_label = self.create_label('', 50, "#000000", 
                                                  (0.4, 0.08), {'right': 1, 'top': 0.55})
        self.rechts_mitte_wert = self.create_label('', 70, '#006666', 
                                                 (0.4, 0.12), {'right': 1, 'top': 0.47})

        # Links-Unten Bereich
        self.links_unten_label = self.create_label('', 30, "#000000", 
                                                 (0.4, 0.08), {'x': 0, 'top': 0.23})
        self.links_unten_wert = self.create_label('', 50, '#006666', 
                                                (0.4, 0.12), {'x': 0, 'top': 0.20})

        # Rechts-Unten Bereich
        self.rechts_unten_label = self.create_label('', 30, "#000000", 
                                                  (0.4, 0.08), {'right': 1, 'top': 0.23})
        self.rechts_unten_wert = self.create_label('', 50, '#006666', 
                                                 (0.4, 0.12), {'right': 1, 'top': 0.20})
        
    def button_behavior(self, *args):
        self.app.screen_manager.current = 'menuview'
        
    def update_anzeige_titel(self):
        """Aktualisiert alle Anzeige-Titel"""
        titel_mapping = [
            ('links_oben_anzeige', self.links_oben_label),
            ('mitte_oben_anzeige', self.mitte_oben_label),
            ('rechts_oben_anzeige', self.rechts_oben_label),
            ('links_mitte_anzeige', self.links_mitte_label),
            ('mitte_mitte_anzeige', self.mitte_mitte_label),
            ('rechts_mitte_anzeige', self.rechts_mitte_label),
            ('links_unten_anzeige', self.links_unten_label),
            ('rechts_unten_anzeige', self.rechts_unten_label)
        ]
        
        for config_attr, label_widget in titel_mapping:
            display_type = getattr(anzeige_config, config_attr)
            label_widget.text = DisplayHelper.get_titel(display_type)

    def update_anzeigen(self):
        """Aktualisiert alle Anzeigen mit vereinfachter Logik"""
        self.update_anzeige_titel()
        
        # Mapping von Konfiguration zu Widgets
        display_mapping = [
            ('links_oben_anzeige', self.links_oben_wert),
            ('mitte_oben_anzeige', self.mitte_oben_wert),
            ('rechts_oben_anzeige', self.rechts_oben_wert),
            ('links_mitte_anzeige', self.links_mitte_wert),
            ('mitte_mitte_anzeige', self.mitte_mitte_wert),
            ('rechts_mitte_anzeige', self.rechts_mitte_wert),
            ('links_unten_anzeige', self.links_unten_wert),
            ('rechts_unten_anzeige', self.rechts_unten_wert)
        ]
        
        
        for config_attr, widget in display_mapping:
            display_type = getattr(anzeige_config, config_attr)
            widget.text = GetData.get_display_value(display_type, myself=self)

    def update_daten(self, dt):
        self.update_anzeigen()
        self.update_uhrzeit()

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text
    
#############################################################################
class MenuView(BaseView): 
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dropdown = None
        self._setup_ui()
    
    def _setup_ui(self):
        # Menü-Überschrift
        self.create_label('MENÜ', 40, "#000000", (1, 0.1), {'top': 1})

        # Dropdown-Menü Bereich
        self.dropdown_layout = BoxLayout(orientation='vertical',
                                        size_hint=(0.4, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.7},
                                        spacing=20)
        self.add_widget(self.dropdown_layout)

        # Haupt-Button für Dropdown
        self.main_dropdown_button = Button(text='Einstellungen',
                                        size_hint=(1, 0.3),
                                        bold=True,
                                        background_color=(0.2, 0.8, 0.8, 1))
        self.main_dropdown_button.bind(on_release=self.open_dropdown)
        self.dropdown_layout.add_widget(self.main_dropdown_button)

        # Exit-Button
        self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.back_home)
        self.create_button('Nachtmodus', (0.15, 0.08), {'left': 1, 'bottom': 1}, 
                         self.Night_behavior)
        
    def open_dropdown(self, instance):
        if self.dropdown is not None: 
            return
        self.dropdown = DropDown(auto_dismiss = True)
        options = [
            ('Anzeige Konfiguration', 'Anzeige Konfiguration'),
            ('Bootsanimation', 'Bootsanimation'),
            ('Helligkeit', 'Helligkeit'),
            ('Geräte', 'Geräte'),
            ('Systeminfo', 'info')
        ]
        for text, option_id in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=44,
                background_color=(0.2, 0.8, 0.8, 1)
            )
            
            btn.bind(on_release=lambda btn,opt=option_id: self.dropdown_select(opt))
            self.dropdown.add_widget(btn)

        self.dropdown.open(instance)

    def dropdown_select(self, option_id):
        if self.dropdown: 
            self.dropdown.dismiss()
            self.dropdown = None

        if option_id == 'Helligkeit':
            self.open_helligkeit()
        elif option_id == 'Anzeige Konfiguration':
            self.open_config()
        elif option_id == 'Bootsanimation':
            self.open_animation()
        elif option_id == 'info':
            self.show_info()


    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'

    def Night_behavior(self, *args):
        self.app.screen_manager.current = 'nightview'

    def open_helligkeit(self):
        """Öffnet das Helligkeits-Popup"""
        helligkeit_popup = HelligkeitPopup()
        helligkeit_popup.open()

    def open_config(self):
        self.app.screen_manager.current = 'configview'

    def open_animation(self):
        self.app.screen_manager.current = 'nightview'
 
    def show_info(self):
        self.app.screen_manager.current = 'nightview'
        
######################################################
class ConfigView(BaseView):
    def __init__(self,app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self._setup_ui()

    def _setup_ui(self):
        self.create_label('ANZEIGE KONFIGURATION', 40, "#000000", (1, 0.1), {'top': 1})

        # Haupt-Layouts
        self.anzeige_layout_oben = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.8},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_oben)

        self.anzeige_layout_mitte = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.55},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_mitte)

        self.anzeige_layout_unten = BoxLayout(orientation='horizontal',
                                        size_hint=(0.9, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.3},
                                        spacing=20)
        self.add_widget(self.anzeige_layout_unten)

        # Anzeigebereiche erstellen
        self._create_display_areas()
        
        # Timer für Live-Daten 
        Clock.schedule_interval(self.update_anzeigen, self.app.config_data.UPDATE_INTERVAL_MS/1000)
        
        # Speichern-Button
        self.create_button('SPEICHERN & ZURÜCK', (0.4, 0.08), 
                         {'center_x': 0.5, 'bottom': 0.2}, self.save_konfiguration)

        # Standardwerte setzen
        self._init_current_values()

    def _create_display_areas(self):
        """Erstellt alle Anzeigebereiche"""
        # Obere Reihe
        self._create_display_area('links_oben', 'Anzeige links-oben', self.anzeige_layout_oben)
        self._create_display_area('mitte_oben', 'Anzeige mitte-oben', self.anzeige_layout_oben)
        self._create_display_area('rechts_oben', 'Anzeige rechts-oben', self.anzeige_layout_oben)
        
        # Mittlere Reihe
        self._create_display_area('links_mitte', 'Anzeige links-mitte', self.anzeige_layout_mitte)
        self._create_display_area('mitte_mitte', 'Anzeige mitte-mitte', self.anzeige_layout_mitte)
        self._create_display_area('rechts_mitte', 'Anzeige rechts-mitte', self.anzeige_layout_mitte)
        
        # Untere Reihe
        self._create_display_area('links_unten', 'Anzeige links-unten', self.anzeige_layout_unten)
        self._create_display_area('rechts_unten', 'Anzeige rechts-unten', self.anzeige_layout_unten)

    def _create_display_area(self, area_id, title, parent_layout):
        """Erstellt einen Anzeigebereich mit Dropdown"""
        container = BoxLayout(orientation='vertical', size_hint=(0.3, 1), spacing=2)
        parent_layout.add_widget(container)

        # Titel
        label = Label(text=title, font_size=20, color='#000000', size_hint=(1, 0.01))
        container.add_widget(label)

        # Dropdown
        dropdown = DropDown(auto_dismiss = False)
        options = [
            ('Tiefe', 'tiefe'),
            ('STW', 'speed'),
            ('Wind', 'wind'),
            ('Wassertemperatur', 'wasser_temp'),
            ('LOG', 'log'),
            ('--', 'leer')
        ]
        
        for text, option_id in options:
            btn = Button(text=text, size_hint_y=None, height=44, background_color='#33cccc')
            btn.bind(on_release=lambda btn, opt=option_id, aid=area_id: self.bereich_auswahl(aid, btn, opt))
            dropdown.add_widget(btn)

        # Haupt-Button
        main_button = Button(text='Auswählen', size_hint=(1, 0.01), background_color='#33cccc')
        main_button.bind(on_release=dropdown.open)
        container.add_widget(main_button)

        # Anzeige
        anzeige = Label(text=f'{options[0][0]}: 0.0', font_size=24, color='#006666', size_hint=(1, 0.01))
        container.add_widget(anzeige)

        # Widgets speichern
        setattr(self, f'dropdown_{area_id}', dropdown)
        setattr(self, f'main_button_{area_id}', main_button)
        setattr(self, f'anzeige_{area_id}', anzeige)

    def _init_current_values(self):
        """Initialisiert die aktuellen Werte"""
        self.aktuelle_links_oben_anzeige = anzeige_config.links_oben_anzeige
        self.aktuelle_mitte_oben_anzeige = anzeige_config.mitte_oben_anzeige
        self.aktuelle_rechts_oben_anzeige = anzeige_config.rechts_oben_anzeige
        self.aktuelle_links_mitte_anzeige = anzeige_config.links_mitte_anzeige
        self.aktuelle_mitte_mitte_anzeige = anzeige_config.mitte_mitte_anzeige
        self.aktuelle_rechts_mitte_anzeige = anzeige_config.rechts_mitte_anzeige
        self.aktuelle_links_unten_anzeige = anzeige_config.links_unten_anzeige
        self.aktuelle_rechts_unten_anzeige = anzeige_config.rechts_unten_anzeige

    def bereich_auswahl(self, bereich, button, option_id):
        """Behandelt die Auswahl in einem Dropdown"""
        dropdown = getattr(self, f'dropdown_{bereich}')
        main_button = getattr(self, f'main_button_{bereich}')
        
        main_button.text = button.text
        setattr(self, f'aktuelle_{bereich}_anzeige', option_id)
        dropdown.dismiss()

    def save_konfiguration(self, instance):

        if hasattr(self, 'update_event') and self.update_event is not None:
            self.update_event.cancel()
            self.update_event = None

        """Speichert die Konfiguration und kehrt zurück"""
        anzeige_config.update_konfiguration(
            self.aktuelle_links_oben_anzeige,
            self.aktuelle_mitte_oben_anzeige,
            self.aktuelle_rechts_oben_anzeige,
            self.aktuelle_links_mitte_anzeige,
            self.aktuelle_mitte_mitte_anzeige,
            self.aktuelle_rechts_mitte_anzeige,
            self.aktuelle_links_unten_anzeige,
            self.aktuelle_rechts_unten_anzeige
        )   
        self.app.screen_manager.current = 'homeview'

    def update_anzeigen(self, dt):
        """Aktualisiert alle Vorschau-Anzeigen"""
        areas = [
            'links_oben', 'mitte_oben', 'rechts_oben',
            'links_mitte', 'mitte_mitte', 'rechts_mitte', 
            'links_unten', 'rechts_unten'
        ]
        
        for area in areas:
            if hasattr(self, f'aktuelle_{area}_anzeige'):
                display_type = getattr(self, f'aktuelle_{area}_anzeige')
                anzeige_widget = getattr(self, f'anzeige_{area}')
                
                # Titel für die Anzeige
                titel_mapping = {
                    'tiefe': 'Tiefe', 'speed': 'STW', 'wind': 'Wind',
                    'wasser_temp': 'Wasser', 'log': 'LOG', 'leer': ''
                }
                titel = titel_mapping.get(display_type, '')
                
                # Wert generieren
                wert = GetData.get_display_value(display_type, myself=self)
                
                if display_type == 'leer':
                    anzeige_widget.text = ''
                else:
                    anzeige_widget.text = f'{titel}: {wert}'

class NightView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(background_color=(0, 0, 0, 1), **kwargs)
        self.app = app
        self._setup_ui()

    def _setup_ui(self):

        self.create_label('BOOTSDATEN', 40, "#FFFFFF", (1, 0.1), {'top': 1})
    
        # Anzeige von Datum und Uhrzeit
        self.datum_label = self.create_label(text='',
                                   font_size = 20,
                                   color="#FFFFFF",
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.98}, 
                                   halign = 'right') # Text rechtsbündig
        
        self.uhrzeit_label = self.create_label(text='',
                                   font_size = 20,
                                   color="#FFFFFF",
                                   size_hint = (0.3,0.05),
                                   pos_hint= {'right':1, 'top':0.95}, 
                                   halign = 'right') # Text rechtsbündig)

        # Anzeigebereiche
        self._setup_display_areas()
        
        # Exit-Button
        self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.back_to_home, background_color="#000000", color='#FFFFFF')
        

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_daten, self.app.config_data.UPDATE_INTERVAL_MS/1000)
        self.update_uhrzeit()
        self.update_anzeige_titel()
        self.update_anzeigen()

    def _setup_display_areas(self):
        """Setup für alle Anzeigebereiche"""
        # Links-Oben Bereich
        self.links_oben_label = self.create_label('', 50, "#FFFFFF", 
                                                (0.4, 0.08), {'x': 0, 'top': 0.85})
        self.links_oben_wert = self.create_label('', 70, '#FFFFFF', 
                                               (0.4, 0.12), {'x': 0, 'top': 0.75}, halign='right')
       
        # Mitte-Oben Bereich
        self.mitte_oben_label = self.create_label('', 50, "#FFFFFF", 
                                                (0.4, 0.08), {'right': 0.7, 'top': 0.85})
        self.mitte_oben_wert = self.create_label('', 70, '#FFFFFF', 
                                               (0.4, 0.12), {'right': 0.7, 'top': 0.75})

        # Rechts-Oben Bereich
        self.rechts_oben_label = self.create_label('', 50, "#FFFFFF", 
                                                 (0.4, 0.08), {'right': 1, 'top': 0.85})
        self.rechts_oben_wert = self.create_label('', 70, '#FFFFFF', 
                                                (0.4, 0.12), {'right': 1, 'top': 0.75})

        # Links-Mitte Bereich
        self.links_mitte_label = self.create_label('', 50, "#FFFFFF", 
                                                 (0.4, 0.08), {'x': 0, 'top': 0.55})
        self.links_mitte_wert = self.create_label('', 70, '#FFFFFF', 
                                                (0.4, 0.12), {'x': 0, 'top': 0.47})

        # Mitte-Mitte Bereich
        self.mitte_mitte_label = self.create_label('', 50, "#FFFFFF", 
                                                 (0.4, 0.08), {'right': 0.7, 'top': 0.55})
        self.mitte_mitte_wert = self.create_label('', 70, '#FFFFFF', 
                                                (0.4, 0.12), {'right': 0.7, 'top': 0.47})

        # Rechts-Mitte Bereich
        self.rechts_mitte_label = self.create_label('', 50, "#FFFFFF", 
                                                  (0.4, 0.08), {'right': 1, 'top': 0.55})
        self.rechts_mitte_wert = self.create_label('', 70, '#FFFFFF', 
                                                 (0.4, 0.12), {'right': 1, 'top': 0.47})

        # Links-Unten Bereich
        self.links_unten_label = self.create_label('', 30, "#FFFFFF", 
                                                 (0.4, 0.08), {'x': 0, 'top': 0.23})
        self.links_unten_wert = self.create_label('', 50, '#FFFFFF', 
                                                (0.4, 0.12), {'x': 0, 'top': 0.20})

        # Rechts-Unten Bereich
        self.rechts_unten_label = self.create_label('', 30, "#FFFFFF", 
                                                  (0.4, 0.08), {'right': 1, 'top': 0.23})
        self.rechts_unten_wert = self.create_label('', 50, '#FFFFFF', 
                                                 (0.4, 0.12), {'right': 1, 'top': 0.20})

    def update_anzeige_titel(self):
        """Aktualisiert alle Anzeige-Titel"""
        titel_mapping = [
            ('links_oben_anzeige', self.links_oben_label),
            ('mitte_oben_anzeige', self.mitte_oben_label),
            ('rechts_oben_anzeige', self.rechts_oben_label),
            ('links_mitte_anzeige', self.links_mitte_label),
            ('mitte_mitte_anzeige', self.mitte_mitte_label),
            ('rechts_mitte_anzeige', self.rechts_mitte_label),
            ('links_unten_anzeige', self.links_unten_label),
            ('rechts_unten_anzeige', self.rechts_unten_label)
        ]
        
        for config_attr, label_widget in titel_mapping:
            display_type = getattr(anzeige_config, config_attr)
            label_widget.text = DisplayHelper.get_titel(display_type)

    def update_anzeigen(self):
        """Aktualisiert alle Anzeigen mit vereinfachter Logik"""
        self.update_anzeige_titel()
         # Mapping von Konfiguration zu Widgets
        display_mapping = [
            ('links_oben_anzeige', self.links_oben_wert),
            ('mitte_oben_anzeige', self.mitte_oben_wert),
            ('rechts_oben_anzeige', self.rechts_oben_wert),
            ('links_mitte_anzeige', self.links_mitte_wert),
            ('mitte_mitte_anzeige', self.mitte_mitte_wert),
            ('rechts_mitte_anzeige', self.rechts_mitte_wert),
            ('links_unten_anzeige', self.links_unten_wert),
            ('rechts_unten_anzeige', self.rechts_unten_wert)
        ]
        
        for config_attr, widget in display_mapping:
            display_type = getattr(anzeige_config, config_attr)
            widget.text = GetData.get_display_value(display_type, myself=self)

    def update_daten(self, dt):
        self.update_anzeigen()
        self.update_uhrzeit()

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text
    
    def back_to_home(self, *args):
        # Hintergrund wieder auf weiß setzten
        Window.clearcolor = (1,1,1,1)
        self.app.screen_manager.current = 'homeview'

# =============================================================================
# MAIN APP
# =============================================================================   

class Schiffsmonitor(App):
    def __init__(self, config, parser, **kwargs):
        super().__init__(**kwargs)
        self.config_data = config
        self.parser = parser
        self.screen_manager = ScreenManager()

    def build(self):
        # Vollbild & Maus ausblenden
        if getattr(self.config_data, 'FULLSCREEN', True):
            Window.fullscreen = True
        if getattr(self.config_data, 'HIDE_CURSOR', True):
            Window.show_cursor = False

        Window.clearcolor = (1, 1, 1, 1)

        # Screens erstellen
        screens = [
            ('homeview', HomeView(app=self)),
            ('menuview', MenuView(app=self)),
            ('nightview', NightView(app=self)),
            ('configview', ConfigView(app=self))#,
            #('animationview', AnimationView())
        ]
        for name, view in screens:
            screen = Screen(name=name)
            screen.add_widget(view)
            self.screen_manager.add_widget(screen)
        
        return self.screen_manager
        