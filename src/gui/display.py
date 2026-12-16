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
import json
import os
import random
#Test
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
        maxspeed = safe_float(getattr(myself.app.parser, 'maxspeed', 0.0))
        wasser_temp = safe_float(getattr(myself.app.parser, 'watertemp', 0.0))
        log = safe_float(getattr(myself.app.parser, 'log', 0.0))
        trip = safe_float(getattr(myself.app.parser, 'sw_trip', 0.0))
        wind_speed = safe_float(getattr(myself.app.parser, 'ap_wind_speed', 0.0))
        wind_dir = safe_float(getattr(myself.app.parser, 'ap_wind_dir', 0.0))
        pitch = safe_float(getattr(myself.app.parser, 'pitch', 0.0))
        roll = safe_float(getattr(myself.app.parser, 'roll', 0.0 ))
        avg = safe_float(getattr(myself.app.parser, 'avg_speed_1h', 0.0 ))

        values = {
            'tiefe': lambda: f"{tiefe:.2f} m",
            'speed': lambda: f"{speed:.2f} kn",
            'maxspeed': lambda: f"{maxspeed:.2f} kn",
            'avg': lambda: f"{avg:.2f} kn",
            'wasser_temp': lambda: f"{wasser_temp:.1f}°C",
            'log': lambda: f"{log:.2f} nm",
            'trip': lambda: f"{trip:.2f} nm",
            'wind_speed': lambda: f"{wind_speed:.2f} kn",
            'wind_dir': lambda: f"{wind_dir:.1f} °",
            'pitch': lambda: f"{pitch:.1f} °",
            'roll': lambda: f"{roll:.1f} °",
            'leer': lambda: ''
        }
        return values.get(display_type, lambda: '')()


class DisplayHelper:
    """Hilfsklasse für Anzeige-Funktionalität"""
    
    TITEL_MAPPING = {
        'tiefe': 'DEPTH',
        'wasser_temp': 'WATERTEMP',
        'log': 'LOG',
        'trip' : 'TRIP', 
        'wind_speed': 'WIND SPEED',
        'wind_dir': 'WIND DIR',
        'speed': 'STW',
        'maxspeed': 'MAX SPEED',
        'avg' : 'AVG SPEED',
        'pitch': 'TRIM',
        'roll' : 'HEEL',
        'leer': ''
    }
    
    @classmethod
    def get_titel(cls, display_type):
        return cls.TITEL_MAPPING.get(display_type, '')
    

class BaseView(FloatLayout):
    """Basisklasse für alle Views mit gemeinsamer Funktionalität"""
    def __init__(self, background_color=(1, 1, 1, 1), **kwargs):
        super().__init__(**kwargs)
        
        # Basisfarbe speichern, für Helligkeit-Skalierung
        self._base_bg_color = background_color

        # Hintergrundfarbe als Instruction speichern
        with self.canvas.before:
            self.bg_color_instruction = Color(*background_color)
            self.rect = Rectangle(size=self.size, pos=self.pos)
            
        # Rechteck bei Größenänderung aktualisieren
        self.bind(size=self._update_rect, pos=self._update_rect)

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def set_helligkeit(self, percent: float):
        factor = max(0, min(percent / 100.0, 1.0))
        r, g, b, a = self._base_bg_color
        self.bg_color_instruction.r = r * factor
        self.bg_color_instruction.g = g * factor
        self.bg_color_instruction.b = b * factor
        # Alpha unverändert lassen

        # Internen Wert speichern
        self._current_helligkeit = percent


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
    CONFIG_PATH = '/home/Indy/Desktop/Master_Code/src/saves/config_saves.json'

    def __init__(self):
        # Defaultwerte
        self.links_oben_anzeige = 'tiefe'
        self.mitte_oben_anzeige = 'speed'
        self.rechts_oben_anzeige = 'pitch'
        self.links_mitte_anzeige = 'maxspeed'
        self.mitte_mitte_anzeige = 'avg'
        self.rechts_mitte_anzeige = 'roll'
        self.links_unten_anzeige = 'wasser_temp'
        self.rechts_unten_anzeige = 'trip'
        self.helligkeit_anz = '100'

        # Versuche Config zu laden
        self.load()

    def to_dict(self):
        return {
            "links_oben_anzeige": self.links_oben_anzeige,
            "mitte_oben_anzeige": self.mitte_oben_anzeige,
            "rechts_oben_anzeige": self.rechts_oben_anzeige,
            "links_mitte_anzeige": self.links_mitte_anzeige,
            "mitte_mitte_anzeige": self.mitte_mitte_anzeige,
            "rechts_mitte_anzeige": self.rechts_mitte_anzeige,
            "links_unten_anzeige": self.links_unten_anzeige,
            "rechts_unten_anzeige": self.rechts_unten_anzeige,
            "helligkeit_anz": self.helligkeit_anz
        }

    def save(self):
        os.makedirs(os.path.dirname(self.CONFIG_PATH), exist_ok=True)
        with open(self.CONFIG_PATH, 'w') as f:
            json.dump(self.to_dict(), f, indent=4)

    def load(self):
        if not os.path.exists(self.CONFIG_PATH):
            return
        
        try:
            with open(self.CONFIG_PATH, 'r') as f:
                data = json.load(f)

            for key, value in data.items():
                setattr(self, key, value)

        except Exception as e:
            return

    def update_konfiguration(self, *args):
        (
            self.links_oben_anzeige,
            self.mitte_oben_anzeige,
            self.rechts_oben_anzeige,
            self.links_mitte_anzeige,
            self.mitte_mitte_anzeige,
            self.rechts_mitte_anzeige,
            self.links_unten_anzeige,
            self.rechts_unten_anzeige
        ) = args
        # direkt nach jeder Änderung speichern
        self.save()

# Globale Instanz der Konfiguration
anzeige_config = AnzeigeKonfiguration()


# =============================================================================
# WIND DATA Animation
# =============================================================================

class WindIndicator(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.true_wind_direction = 0  # TWD in Grad
        self.true_wind_speed = 0  # TWS in Knoten
        self.apparent_wind_angle = 0  # AWA in Grad (relativ zum Bug)
        self.apparent_wind_speed = 0  # AWS in Knoten
        self.bind(pos=self._update_canvas, size=self._update_canvas)
    
    def update_wind_data(self, twd, tws, awa, aws):
        """Aktualisiert alle Winddaten"""
        self.true_wind_direction = twd
        self.true_wind_speed = tws
        self.apparent_wind_angle = awa
        self.apparent_wind_speed = aws
        self._update_canvas()
    
    def _update_canvas(self, *args):
        self.canvas.clear()
        
        center_x, center_y = self.center
        radius = min(self.width, self.height) * 0.4
        
        with self.canvas:
            # Farbbereiche (rechts grün, links rot)
            self._draw_color_sectors(center_x, center_y, radius)
            
            # Äußerer Kreis für Windrose
            self._draw_windrose_circle(center_x, center_y, radius)
            
            # Gradteilung mit feinen Strichen
            self._draw_degree_marks(center_x, center_y, radius)
            
            # Zahlen für Grad (0°, 30°, 60°, 90°, 120°)
            self._draw_degree_numbers(center_x, center_y, radius)
            
            # Himmelsrichtungen
            self._draw_cardinal_points(center_x, center_y, radius)
            
            # Segelboot-Umriss in der Mitte
            self._draw_boat_silhouette(center_x, center_y, radius)
            
            # Wahren Wind-Pfeil (rot)
            self._draw_true_wind_arrow(center_x, center_y, radius)
            
            # Scheinbaren Wind-Pfeil (blau)
            self._draw_apparent_wind_arrow(center_x, center_y, radius)
            
            # Bug-Markierung (vorne des Bootes)
            self._draw_bow_marker(center_x, center_y, radius)
    
    def _draw_color_sectors(self, center_x, center_y, radius):
        """Zeichnet farbige Bereiche (rechts grün, links rot)"""
        # Grün für Steuerbord (rechts, 0° bis 180°)
        Color(0, 0.8, 0, 0.2)  # Grün, leicht transparent
        for angle in range(0, 180, 2):
            angle_rad = math.radians(angle)
            inner_radius = radius * 0.7
            outer_radius = radius * 0.95
            
            points = [
                center_x + inner_radius * math.sin(angle_rad), center_y + inner_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(angle_rad), center_y + outer_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(math.radians(angle + 2)), center_y + outer_radius * math.cos(math.radians(angle + 2)),
                center_x + inner_radius * math.sin(math.radians(angle + 2)), center_y + inner_radius * math.cos(math.radians(angle + 2))
            ]
            Line(points=points, close=True, width=1)
        
        # Rot für Backbord (links, 180° bis 360°)
        Color(0.8, 0, 0, 0.2)  # Rot, leicht transparent
        for angle in range(180, 360, 2):
            angle_rad = math.radians(angle)
            inner_radius = radius * 0.7
            outer_radius = radius * 0.95
            
            points = [
                center_x + inner_radius * math.sin(angle_rad), center_y + inner_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(angle_rad), center_y + outer_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(math.radians(angle + 2)), center_y + outer_radius * math.cos(math.radians(angle + 2)),
                center_x + inner_radius * math.sin(math.radians(angle + 2)), center_y + inner_radius * math.cos(math.radians(angle + 2))
            ]
            Line(points=points, close=True, width=1)
    
    def _draw_windrose_circle(self, center_x, center_y, radius):
        """Zeichnet die äußere Windrose"""
        # Äußerer Kreis
        Color(0.2, 0.2, 0.2, 1)  # Dunkelgrau
        Line(circle=(center_x, center_y, radius), width=3)
        
        # Innerer Kreis
        Color(0.8, 0.8, 0.8, 0.3)  # Hellgrau, leicht transparent
        Line(circle=(center_x, center_y, radius * 0.7), width=1)
    
    def _draw_degree_marks(self, center_x, center_y, radius):
        """Zeichnet feine Gradmarkierungen"""
        # Hauptmarkierungen bei 0°, 30°, 60°, 90°, 120° (sowohl rechts als auch links)
        main_angles = [0, 30, 60, 90, 120, 150, 180, 210, 240, 270, 300, 330]
        
        for angle in main_angles:
            self._draw_scale_mark(center_x, center_y, radius, angle, is_main=True)
        
        # Feine Markierungen bei 10°, 20°, 40°, 50°, 70°, 80°, 100°, 110°, etc.
        small_angles = []
        for i in range(0, 360, 10):
            if i not in main_angles:
                small_angles.append(i)
        
        for angle in small_angles:
            self._draw_scale_mark(center_x, center_y, radius, angle, is_main=False)
    
    def _draw_scale_mark(self, center_x, center_y, radius, angle, is_main):
        """Zeichnet eine einzelne Skalenmarkierung"""
        angle_rad = math.radians(angle)
        
        if is_main:
            inner_radius = radius * 0.85
            outer_radius = radius * 0.95
            Color(0, 0, 0, 1)  # Schwarz für Hauptmarkierungen
            line_width = 2
        else:
            inner_radius = radius * 0.9
            outer_radius = radius * 0.95
            Color(0.5, 0.5, 0.5, 1)  # Grau für feine Markierungen
            line_width = 1
        
        start_x = center_x + inner_radius * math.sin(angle_rad)
        start_y = center_y + inner_radius * math.cos(angle_rad)
        end_x = center_x + outer_radius * math.sin(angle_rad)
        end_y = center_y + outer_radius * math.cos(angle_rad)
        
        Line(points=[start_x, start_y, end_x, end_y], width=line_width)
    
    def _draw_degree_numbers(self, center_x, center_y, radius):
        """Zeichnet die Gradzahlen (0°, 30°, 60°, 90°, 120°)"""
        # Wichtige Gradzahlen für beide Seiten
        important_angles = [
            (0, '0°'), (30, '30°'), (60, '60°'), (90, '90°'), (120, '120°'),
            (180, '180°'), (210, '150°'), (240, '120°'), (270, '90°'), (300, '60°'), (330, '30°')
        ]
        
        for angle, text in important_angles:
            angle_rad = math.radians(angle)
            text_radius = radius * 0.75
            
            # Position berechnen
            x = center_x + text_radius * math.sin(angle_rad)
            y = center_y + text_radius * math.cos(angle_rad)
            
            # Kleinen Punkt für die Zahl zeichnen
            Color(0, 0, 0, 1)
            Ellipse(pos=(x-3, y-3), size=(6, 6))
    
    def _draw_cardinal_points(self, center_x, center_y, radius):
        """Zeichnet die Himmelsrichtungen"""
        cardinal_points = [
            (0, 'N', (1, 0, 0, 1)),    # Norden - Rot
            (90, 'E', (0, 0, 1, 1)),   # Osten - Blau
            (180, 'S', (0, 0.5, 0, 1)), # Süden - Grün
            (270, 'W', (1, 0.5, 0, 1))  # Westen - Orange
        ]
        
        for angle, text, color in cardinal_points:
            angle_rad = math.radians(angle)
            text_radius = radius * 1.05
            
            x = center_x + text_radius * math.sin(angle_rad)
            y = center_y + text_radius * math.cos(angle_rad)
            
            # Größerer Punkt für Himmelsrichtungen
            Color(*color)
            Ellipse(pos=(x-6, y-6), size=(12, 12))
    
    def _draw_boat_silhouette(self, center_x, center_y, radius):
        """Zeichnet einen Segelboot-Umriss von oben"""
        boat_radius = radius * 0.2
        
        # Bootsrumpf (elliptische Form)
        Color(0.2, 0.2, 0.6, 1)  # Dunkelblau
        Ellipse(pos=(center_x - boat_radius, center_y - boat_radius * 0.5), 
               size=(boat_radius * 2, boat_radius))
        
        # Mast
        Color(0.3, 0.2, 0.1, 1)  # Braun für Mast
        mast_height = boat_radius * 1.5
        Line(points=[center_x, center_y + boat_radius * 0.3, 
                    center_x, center_y + boat_radius * 0.3 + mast_height], width=3)
        
        # Großsegel (Dreieck)
        Color(0.8, 0.8, 0.8, 0.8)  # Hellgrau, leicht transparent
        sail_points = [
            center_x, center_y + boat_radius * 0.3,  # Mastfuß
            center_x, center_y + boat_radius * 0.3 + mast_height,  # Mastspitze
            center_x + boat_radius * 0.8, center_y + boat_radius * 0.3 + mast_height * 0.7  # Schothorn
        ]
        Line(points=sail_points, close=True, width=2)
        
        # Vorsegel
        Color(0.9, 0.9, 0.9, 0.7)  # Noch heller, noch transparenter
        jib_points = [
            center_x, center_y + boat_radius * 0.3 + mast_height * 0.8,  # Mast
            center_x - boat_radius * 0.7, center_y + boat_radius * 0.3 + mast_height * 0.5,  # Bug
            center_x, center_y + boat_radius * 0.3  # Vorliek
        ]
        Line(points=jib_points, close=True, width=2)
    
    def _draw_true_wind_arrow(self, center_x, center_y, radius):
        """Zeichnet den wahren Wind-Pfeil"""
        # Rot für wahren Wind
        Color(1, 0, 0, 1)
        
        # Wind kommt AUS dieser Richtung (gegenüber von der angezeigten Richtung)
        # In der Schifffahrt zeigt der Pfeil in die Richtung, AUS der der Wind kommt
        wind_from_direction = self.true_wind_direction
        angle_rad = math.radians(wind_from_direction)
        arrow_length = radius * 0.65
        
        # Pfeilspitze (außen am Kreis)
        arrow_tip_x = center_x + arrow_length * math.sin(angle_rad)
        arrow_tip_y = center_y + arrow_length * math.cos(angle_rad)
        
        # Linie von nahe der Mitte zur Spitze (etwas kürzer für bessere Sichtbarkeit)
        start_radius = radius * 0.25
        start_x = center_x + start_radius * math.sin(angle_rad)
        start_y = center_y + start_radius * math.cos(angle_rad)
        
        Line(points=[start_x, start_y, arrow_tip_x, arrow_tip_y], width=4)
        
        # Pfeilspitze zeichnen
        self._draw_arrowhead(arrow_tip_x, arrow_tip_y, angle_rad, 20, Color(1, 0, 0, 1))
        
        # Kreis an der Pfeilbasis für bessere Sichtbarkeit
        Color(1, 0, 0, 0.5)
        Ellipse(pos=(start_x-4, start_y-4), size=(8, 8))
    
    def _draw_apparent_wind_arrow(self, center_x, center_y, radius):
        """Zeichnet den scheinbaren Wind-Pfeil"""
        # Blau für scheinbaren Wind
        Color(0, 0, 1, 1)
        
        # Scheinbarer Windwinkel (0° = vorn, 180° = hinten)
        angle_rad = math.radians(self.apparent_wind_angle)
        arrow_length = radius * 0.55
        
        # Pfeilspitze
        arrow_tip_x = center_x + arrow_length * math.sin(angle_rad)
        arrow_tip_y = center_y + arrow_length * math.cos(angle_rad)
        
        # Linie von nahe der Mitte zur Spitze
        start_radius = radius * 0.2
        start_x = center_x + start_radius * math.sin(angle_rad)
        start_y = center_y + start_radius * math.cos(angle_rad)
        
        Line(points=[start_x, start_y, arrow_tip_x, arrow_tip_y], width=3)
        
        # Pfeilspitze zeichnen
        self._draw_arrowhead(arrow_tip_x, arrow_tip_y, angle_rad, 15, Color(0, 0, 1, 1))
    
    def _draw_arrowhead(self, x, y, angle_rad, size, color):
        """Zeichnet eine Pfeilspitze"""
        Color(*color.rgba if hasattr(color, 'rgba')else color)
        
        # Winkel für die Pfeilspitze
        points = [
            x, y,
            x - size * math.sin(angle_rad - 0.3), y - size * math.cos(angle_rad - 0.3),
            x - size * math.sin(angle_rad + 0.3), y - size * math.cos(angle_rad + 0.3)
        ]
        Line(points=points, close=True, width=2)
    
    def _draw_bow_marker(self, center_x, center_y, radius):
        """Zeichnet Bug-Markierung (vorne des Bootes = 0°)"""
        Color(0, 0, 0, 1)
        
        # Kleines Dreieck für Bugrichtung (oben = 0°)
        triangle_size = radius * 0.08
        points = [
            center_x, center_y + radius * 0.72,
            center_x - triangle_size, center_y + radius * 0.72 - triangle_size * 1.5,
            center_x + triangle_size, center_y + radius * 0.72 - triangle_size * 1.5
        ]
        Line(points=points, close=True, width=2, joint='miter')
        
        # "B" für Bug anzeigen - mit Label Widget
        # Achtung: Hier muss das Label zum Parent hinzugefügt werden
        # Wir speichern die Position für später
        self.bug_label_pos = (center_x-10, center_y + radius * 0.72 - 25)

# =============================================================================
# BOOT INCLINOMETER
# =============================================================================

class BoatInclinometer(FloatLayout):
    def __init__(self, **kwargs):
        super().__init__(**kwargs)
        self.angle = 0  # Neigungswinkel in Grad
        self.bind(pos=self._update_canvas, size=self._update_canvas)

    def update_angle(self, new_angle):
        self.angle = new_angle
        self._update_canvas()

    def _update_canvas(self, *args):
        self.canvas.clear()
        
        center_x, center_y = self.center
        radius = min(self.width, self.height) * 0.4  # Radius des Kreises
        
        with self.canvas:
            # Wasserbereich komplett ausfüllen (UNTERE Hälfte)
            self._draw_water_area(center_x, center_y, radius)
            
            # Kreis zeichnen
            factor = safe_float(anzeige_config.helligkeit_anz)/100.0
            Color(0.8*factor, 0.8*factor, 0.8*factor, 1*factor)  # Hellgrau für Kreis
            Line(circle=(center_x, center_y, radius), width=2)
            
            # Farbbereiche für die Skala
            self._draw_color_sectors(center_x, center_y, radius)
            
            # Gradteilung zeichnen (-45° bis +45°)
            self._draw_scale(center_x, center_y, radius)
            
            # Boots-Querschnitt zeichnen (bewegt sich mit, 90° zum Mast)
            self._draw_boat_cross_section(center_x, center_y, radius)
            
            # Mast zeichnen (zeigt auf aktuellen Winkel)
            self._draw_mast(center_x, center_y, radius)

    def _draw_water_area(self, center_x, center_y, radius):
        """Zeichnet den Wasserbereich als ausgefüllten Halbkreis UNTEN"""
        factor = safe_float(anzeige_config.helligkeit_anz)/100.0
        Color(0.6*factor, 0.8*factor, 1.0*factor, 0.6*factor)  # Hellblau
        
        # OBEREN Halbkreis ausfüllen (von 90° bis 270°) - das ist die UNTERE Hälfte
        points = []
        
        # Vom rechten Rand starten (90°)
        start_angle = 90
        end_angle = 270
        
        # Ersten Punkt hinzufügen
        start_rad = math.radians(start_angle)
        points.extend([center_x + radius * math.sin(start_rad), 
                      center_y + radius * math.cos(start_rad)])
        
        # Halbkreis zeichnen (von 90° bis 270° - das ist die UNTERE Hälfte)
        for angle in range(start_angle, end_angle + 1, 2):
            angle_rad = math.radians(angle)
            x = center_x + radius * math.sin(angle_rad)
            y = center_y + radius * math.cos(angle_rad)
            points.extend([x, y])
        
        # Letzten Punkt hinzufügen
        end_rad = math.radians(end_angle)
        points.extend([center_x + radius * math.sin(end_rad), 
                      center_y + radius * math.cos(end_rad)])
        
        # Zurück zum Startpunkt für geschlossene Form
        points.extend([center_x + radius * math.sin(start_rad), 
                      center_y + radius * math.cos(start_rad)])
        
        # Gefüllte Form zeichnen mit vielen Dreiecken vom Mittelpunkt aus
        for i in range(2, len(points)-2, 2):
            factor = safe_float(anzeige_config.helligkeit_anz)/100.0
            Color(0.6*factor, 0.8*factor, 1.0*factor, 0.6*factor)  # Hellblau
            from kivy.graphics import Triangle
            Triangle(points=[
                center_x, center_y,  # Mittelpunkt
                points[i], points[i+1],  # Erster Punkt auf dem Kreis
                points[i+2], points[i+3]  # Nächster Punkt auf dem Kreis
            ])

    def _draw_color_sectors(self, center_x, center_y, radius):
        """Zeichnet die farbigen Bereiche nur hinter den Skalenstrichen"""
        # Grüner Bereich (rechts, 0° bis +45°)
        Color(0, 0.8, 0, 0.4)  # Grün
        for angle in range(0, 45, 1):
            angle_rad = math.radians(angle)
            inner_radius = radius * 0.92
            outer_radius = radius * 1.08
            
            points = [
                center_x + inner_radius * math.sin(angle_rad), center_y + inner_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(angle_rad), center_y + outer_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(math.radians(angle + 1)), center_y + outer_radius * math.cos(math.radians(angle + 1)),
                center_x + inner_radius * math.sin(math.radians(angle + 1)), center_y + inner_radius * math.cos(math.radians(angle + 1))
            ]
            Line(points=points, close=True, width=1)
        
        # Roter Bereich (links, 0° bis -45°)
        Color(0.8, 0, 0, 0.4)  # Rot
        for angle in range(0, -45, -1):
            angle_rad = math.radians(angle)
            inner_radius = radius * 0.92
            outer_radius = radius * 1.08
            
            points = [
                center_x + inner_radius * math.sin(angle_rad), center_y + inner_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(angle_rad), center_y + outer_radius * math.cos(angle_rad),
                center_x + outer_radius * math.sin(math.radians(angle - 1)), center_y + outer_radius * math.cos(math.radians(angle - 1)),
                center_x + inner_radius * math.sin(math.radians(angle - 1)), center_y + inner_radius * math.cos(math.radians(angle - 1))
            ]
            Line(points=points, close=True, width=1)

    def _draw_scale(self, center_x, center_y, radius):
        """Zeichnet die Gradteilung von -45° bis +45°"""
        # Hauptmarkierungen bei ±15°, ±30°, ±45°
        main_angles = [-45, -30, -15, 0, 15, 30, 45]
        
        for angle in main_angles:
            self._draw_scale_mark(center_x, center_y, radius, angle, is_main=True)
        
        # Kleine Markierungen zwischen den Hauptmarkierungen
        small_angle_groups = [
            range(-40, -30, 5),   # Zwischen -45° und -30°
            range(-25, -15, 5),   # Zwischen -30° und -15°
            range(-10, 0, 5),     # Zwischen -15° und 0°
            range(5, 15, 5),      # Zwischen 0° und 15°
            range(20, 30, 5),     # Zwischen 15° und 30°
            range(35, 45, 5)      # Zwischen 30° und 45°
        ]
        
        for angle_group in small_angle_groups:
            for angle in angle_group:
                self._draw_scale_mark(center_x, center_y, radius, angle, is_main=False)

    def _draw_scale_mark(self, center_x, center_y, radius, angle, is_main):
        """Zeichnet eine einzelne Skalenmarkierung"""
        angle_rad = math.radians(angle)
        
        if is_main:
            inner_radius = radius * 0.85
            outer_radius = radius * 1.15
            Color(0.2, 0.2, 0.2, 1)
            line_width = 3
        else:
            inner_radius = radius * 0.92
            outer_radius = radius * 1.08
            Color(0.5, 0.5, 0.5, 1)
            line_width = 1
        
        start_x = center_x + inner_radius * math.sin(angle_rad)
        start_y = center_y + inner_radius * math.cos(angle_rad)
        end_x = center_x + outer_radius * math.sin(angle_rad)
        end_y = center_y + outer_radius * math.cos(angle_rad)
        
        Line(points=[start_x, start_y, end_x, end_y], width=line_width)

    def _draw_boat_cross_section(self, center_x, center_y, radius):
        """Zeichnet den Boots-Querschnitt als Halbkreis mit Kiel (90° zum Mast)"""
        angle_rad = math.radians(self.angle)
        
        # Boot bewegt sich mit dem Winkel
        boat_center_x = center_x + radius * 0.1 * math.sin(angle_rad)
        boat_center_y = center_y + radius * 0.1 * math.cos(angle_rad)
        
        # Bootsrumpf als Halbkreis (runde Seite nach UNTEN)
        Color(0.2, 0.2, 0.2, 1)  # Schwarz für Rumpf
        
        boat_radius = radius * 0.25
        
        # Halbkreis zeichnen (von 0° bis 180° - runde Seite nach UNTEN)
        # Der Halbkreis ist um 90° zum Mast gedreht
        hull_points = []
        for angle in range(-15, 196, 5):
            local_angle_rad = math.radians(angle)
            # Boot ist um 90° zum Mast gedreht (Mast + 90°)
            rotated_angle = local_angle_rad + angle_rad + math.pi/2  # +90° zum Mast
            x = boat_center_x + boat_radius * math.sin(rotated_angle)
            y = boat_center_y + boat_radius * math.cos(rotated_angle)
            hull_points.extend([x, y])
        
        Line(points=hull_points, width=3)

    def _draw_mast(self, center_x, center_y, radius):
        """Zeichnet den Mast, der auf den aktuellen Winkel zeigt"""
        Color(0.2, 0.2, 0.2, 1)  # Dunkelgrau für Mast
        
        angle_rad = math.radians(self.angle)
        mast_length = radius * 0.7
        
        # Mast von der Mitte zum Kreisrand
        mast_end_x = center_x + mast_length * math.sin(angle_rad)
        mast_end_y = center_y + mast_length * math.cos(angle_rad)
        
        Line(points=[center_x, center_y, mast_end_x, mast_end_y], width=4)
        
        # Aktuelle Gradzahl anzeigen
        self._draw_angle_indicator(center_x, center_y, radius)

    def _draw_angle_indicator(self, center_x, center_y, radius):
        """Zeichnet die aktuelle Gradzahl"""
        Color(1, 0, 0, 1)
        
        angle_rad = math.radians(self.angle)
        indicator_radius = radius * 0.82
        
        indicator_x = center_x + indicator_radius * math.sin(angle_rad)
        indicator_y = center_y + indicator_radius * math.cos(angle_rad)
        
        arrow_size = radius * 0.1
        arrow_points = [
            indicator_x, indicator_y,
            indicator_x - arrow_size * math.sin(angle_rad - 0.3), indicator_y - arrow_size * math.cos(angle_rad - 0.3),
            indicator_x - arrow_size * math.sin(angle_rad + 0.3), indicator_y - arrow_size * math.cos(angle_rad + 0.3)
        ]
        Line(points=arrow_points, close=True, width=2)

# =============================================================================
# POPUP CLASSES
# =============================================================================

class HelligkeitPopup(Popup):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.title = 'Adjust brightness'
        self.size_hint = (0.6, 0.4)
        self.auto_dismiss = False

        content = BoxLayout(orientation='vertical', spacing=10, padding=10)

        # Helligkeitswert Anzeige
        self.helligkeit_label = Label(
            text='',
            font_size=24,
            size_hint=(1, 0.3)
        )
        content.add_widget(self.helligkeit_label)

        # Schiebebalken für Helligkeit
        self.helligkeit_slider = Slider(
            min=5,
            max=100,
            step=1,
            size_hint=(1, 0.3)
        )

        # Slider auf aktuelle Helligkeit setzen
        try:
            homeview = self.app.screen_manager.get_screen('homeview').children[0]
            if hasattr(homeview, '_current_helligkeit'):
                self.helligkeit_slider.value = homeview._current_helligkeit
            else:
                self.helligkeit_slider.value = 100
        except Exception:
            self.helligkeit_slider.value = 100

        self.helligkeit_label.text = f'Brightness level: {int(self.helligkeit_slider.value)}%'
        self.helligkeit_slider.bind(value=self.update_helligkeit_label)
        content.add_widget(self.helligkeit_slider)

        # Buttons wie gehabt
        button_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint=(1, 0.3))
        self.uebernehmen_btn = Button(text='Save', background_color='#33cccc')
        self.uebernehmen_btn.bind(on_press=self.uebernehmen_helligkeit)
        button_layout.add_widget(self.uebernehmen_btn)

        self.abbrechen_btn = Button(text='Cancel', background_color='#cccccc')
        self.abbrechen_btn.bind(on_press=self.dismiss)
        button_layout.add_widget(self.abbrechen_btn)

        content.add_widget(button_layout)
        self.content = content

        
    def update_helligkeit_label(self, instance, value):
        """Aktualisiert die Helligkeits-Anzeige"""
        self.helligkeit_label.text = f'Brightness level: {int(value)}%'
    
    def uebernehmen_helligkeit(self, instance):
        """Setzt die Helligkeit des Displays"""
        helligkeit = int(self.helligkeit_slider.value)
        self.schreibe_helligkeit(helligkeit=helligkeit)

    def schreibe_helligkeit(self, helligkeit):
        try:
            # Liste der Screens, die die Helligkeit unterstützen
            screens_mit_helligkeit = ['homeview', 'menuview', 'configview', 'animationview', 'nightview']

            for screen_name in screens_mit_helligkeit:
                screen = self.app.screen_manager.get_screen(screen_name)
                # child[0] ist die BaseView-Erweiterung
                view = screen.children[0]
                if hasattr(view, 'set_helligkeit') and callable(view.set_helligkeit):
                    view.set_helligkeit(helligkeit)
                if hasattr(view, 'set_button_helligkeit') and callable(view.set_button_helligkeit):
                    view.set_button_helligkeit(helligkeit)
                    
            anzeige_config.helligkeit_anz = str(helligkeit)
            anzeige_config.save()
            self.dismiss()

        except Exception as e:
            fehler_popup = Popup(
                title='Fehler',
                content=Label(text=f'unexpected error:\n{str(e)}'),
                size_hint=(0.6, 0.3)
            )
            fehler_popup.open()

# =============================================================================
# VIEW CLASSES
# =============================================================================
class WindAnimationView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app            = app
        self._setup_ui()

        self.text_buttons = [
            getattr(self, attr) for attr in [
                'EXIT_button_label'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for button in self.text_buttons:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            button.color = (factor, factor, factor, button.color[3])

    def _setup_ui(self):
        self.animation_label = self.create_label('WINDDATA', 40, "#000000", 
                                               (1, 0.1), {'top': 1})

        # Container für die Neigungsanzeige
        self.wind_container = FloatLayout(size_hint=(0.8, 0.7),
                                                 pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.add_widget(self.wind_container)

        self.wind_indicator = WindIndicator(size_hint=(0.8, 0.7),
                                            pos_hint={'center_x':0.5, 'center_y': 0.5})
        
        self.wind_container.add_widget(self.wind_indicator)

         # Digitale Anzeigen - EINFACHER gemacht
        self._create_simple_displays()
        
        # Exit Button
        self.EXIT_button_label = self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.exit_behavior)

        # Timer für Animation-Updates
        Clock.schedule_interval(self.update_wind_animation, self.app.config_data.UPDATE_INTERVAL_MS/1000)

    
    def _create_simple_displays(self):
        """Erstellt einfachere digitale Anzeigen"""
        # Container für Anzeigen
        display_container = GridLayout(cols=2, rows=2,
                                      size_hint=(0.6, 0.2),
                                      pos_hint={'center_x': 0.5, 'top': 0.95},
                                      spacing=10, padding=10)
        self.wind_container.add_widget(display_container)
        
        # True Wind Anzeige
        true_wind_box = FloatLayout(size_hint=(1, 1))
        
        # Hintergrund für TWD/TWS
        with true_wind_box.canvas.before:
            Color(1, 0.9, 0.9, 0.3)  # Sehr helles Rot
            Rectangle(pos=true_wind_box.pos, size=true_wind_box.size)
        
        twd_label = Label(text='TWD', font_size=16, color=(0.7, 0, 0, 1),
                         size_hint=(None, None), size=(60, 25),
                         pos_hint={'x': 0, 'top': 1})
        true_wind_box.add_widget(twd_label)
        
        self.twd_value = Label(text='000°', font_size=22, color=(1, 0, 0, 1),
                              size_hint=(None, None), size=(80, 35),
                              pos_hint={'x': 0, 'top': 0.7})
        true_wind_box.add_widget(self.twd_value)
        
        tws_label = Label(text='TWS', font_size=16, color=(0.7, 0, 0, 1),
                         size_hint=(None, None), size=(60, 25),
                         pos_hint={'right': 1, 'top': 1})
        true_wind_box.add_widget(tws_label)
        
        self.tws_value = Label(text='0.0 kn', font_size=22, color=(1, 0, 0, 1),
                              size_hint=(None, None), size=(80, 35),
                              pos_hint={'right': 1, 'top': 0.7})
        true_wind_box.add_widget(self.tws_value)
        
        display_container.add_widget(true_wind_box)
        
        # Apparent Wind Anzeige
        apparent_wind_box = FloatLayout(size_hint=(1, 1))
        
        # Hintergrund für AWA/AWS
        with apparent_wind_box.canvas.before:
            Color(0.9, 0.9, 1, 0.3)  # Sehr helles Blau
            Rectangle(pos=apparent_wind_box.pos, size=apparent_wind_box.size)
        
        awa_label = Label(text='AWA', font_size=16, color=(0, 0, 0.7, 1),
                         size_hint=(None, None), size=(60, 25),
                         pos_hint={'x': 0, 'top': 1})
        apparent_wind_box.add_widget(awa_label)
        
        self.awa_value = Label(text='000°', font_size=22, color=(0, 0, 1, 1),
                              size_hint=(None, None), size=(80, 35),
                              pos_hint={'x': 0, 'top': 0.7})
        apparent_wind_box.add_widget(self.awa_value)
        
        aws_label = Label(text='AWS', font_size=16, color=(0, 0, 0.7, 1),
                         size_hint=(None, None), size=(60, 25),
                         pos_hint={'right': 1, 'top': 1})
        apparent_wind_box.add_widget(aws_label)
        
        self.aws_value = Label(text='0.0 kn', font_size=22, color=(0, 0, 1, 1),
                              size_hint=(None, None), size=(80, 35),
                              pos_hint={'right': 1, 'top': 0.7})
        apparent_wind_box.add_widget(self.aws_value)
        
        display_container.add_widget(apparent_wind_box)
        
        # Legende für Windarten
        legend_box = GridLayout(cols=2, rows=1,
                               size_hint=(1, 0.5),
                               spacing=5, padding=5)
        display_container.add_widget(legend_box)
        
        # Wahrer Wind Legende
        true_legend = BoxLayout(orientation='horizontal', spacing=5)
        true_color = Label(text='●', font_size=20, color=(1, 0, 0, 1))
        true_text = Label(text='Wahrer Wind', font_size=14)
        true_legend.add_widget(true_color)
        true_legend.add_widget(true_text)
        legend_box.add_widget(true_legend)
        
        # Scheinbarer Wind Legende
        app_legend = BoxLayout(orientation='horizontal', spacing=5)
        app_color = Label(text='●', font_size=20, color=(0, 0, 1, 1))
        app_text = Label(text='Scheinbarer Wind', font_size=14)
        app_legend.add_widget(app_color)
        app_legend.add_widget(app_text)
        legend_box.add_widget(app_legend)
    
    def exit_behavior(self, *args):
        self.app.screen_manager.current = 'menuview'
    
    def update_wind_animation(self, dt):
        """Aktualisiert die Winddaten mit realistischen Werten"""
        # Lokale Variablen für die Winddaten
        if not hasattr(self, '_current_twd'):
            self._current_twd = random.uniform(0, 360)
            self._current_tws = random.uniform(2, 10)
        
        # TWD ändert sich langsam
        self._current_twd = (self._current_twd + random.uniform(-5, 5)) % 360
        self._current_tws = max(0, self._current_tws + random.uniform(-1, 1))
        
        # Grenzen setzen
        if self._current_tws < 2:
            self._current_tws = random.uniform(2, 5)
        elif self._current_tws > 25:
            self._current_tws = random.uniform(15, 20)
        
        # AWA basiert auf TWD und Bootskurs (simuliert)
        if not hasattr(self, '_boat_heading'):
            self._boat_heading = random.uniform(0, 360)
        
        # Bootskurs ändert sich langsam
        self._boat_heading = (self._boat_heading + random.uniform(-3, 3)) % 360
        
        # Scheinbarer Windwinkel berechnen
        apparent_angle = (self._current_twd - self._boat_heading + 180) % 360 - 180
        apparent_speed = self._current_tws * random.uniform(0.8, 1.2)
        
        # Digitale Anzeigen aktualisieren
        self.twd_value.text = f'{int(self._current_twd)}°'
        self.tws_value.text = f'{self._current_tws:.1f}kn'
        self.awa_value.text = f'{int(apparent_angle)}°'
        self.aws_value.text = f'{apparent_speed:.1f}kn'
        
        # Windanzeige aktualisieren
        self.wind_indicator.update_wind_data(
            self._current_twd, 
            self._current_tws, 
            apparent_angle, 
            apparent_speed
        )

###############################################################################
class AnimationView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app            = app
        self._setup_ui()

        self.text_buttons = [
            getattr(self, attr) for attr in [
                'EXIT_button_label'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for button in self.text_buttons:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            button.color = (factor, factor, factor, button.color[3])

    def _setup_ui(self):
        self.animation_label = self.create_label('CLINOMETER', 40, "#000000", 
                                               (1, 0.1), {'top': 1})

        # Container für die Neigungsanzeige
        self.inclinometer_container = FloatLayout(size_hint=(0.8, 0.7),
                                                 pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.add_widget(self.inclinometer_container)

        # Neigungsanzeige Widget
        self.inclinometer = BoatInclinometer(size_hint=(0.8, 0.8),
                                           pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.inclinometer_container.add_widget(self.inclinometer)

        # Text-Labels für Zahlen außerhalb des Kreises
        self._create_number_labels()

        # Anzeige des Neigungswinkels - DIREKT ZUM CONTAINER HINZUFÜGEN
        self.angle_label = Label(text='Heel: 0.0°', font_size=30, color="#000000",
                                size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.42})
        self.inclinometer_container.add_widget(self.angle_label)
        
        self.angle_pitch_label = Label(text='Trim: 0.0°', font_size=30, color="#000000",
                                      size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.35})
        self.inclinometer_container.add_widget(self.angle_pitch_label)

        # Exit Button
        self.EXIT_button_label = self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.exit_behavior)

        # Timer für Animation-Updates
        Clock.schedule_interval(self.update_animation, self.app.config_data.UPDATE_INTERVAL_MS/1000)

    def _create_number_labels(self):
        """Erstellt Text-Labels für die Zahlen außerhalb des Kreises"""
        # Label für 0° - oben in der Mitte
        self.label_0 = Label(text='0°', font_size=28, color=(0, 0, 0, 1),
                           size_hint=(None, None), size=(40, 40),
                           pos_hint={'center_x': 0.505, 'top': 0.81})
        self.add_widget(self.label_0)
        
        # Label für 30° - rechts oben
        self.label_30 = Label(text='30°', font_size=28, color=(0, 0, 0, 1),
                            size_hint=(None, None), size=(50, 40),
                            pos_hint={'right': 0.61, 'top': 0.78})
        self.add_widget(self.label_30)
        
        # Label für -30° - links oben
        self.label_minus_30 = Label(text='-30°', font_size=28, color=(0, 0, 0, 1),
                                  size_hint=(None, None), size=(60, 40),
                                  pos_hint={'x': 0.39, 'top': 0.78})
        self.add_widget(self.label_minus_30)

    def exit_behavior(self, *args):
        self.app.screen_manager.current = 'menuview'

    def update_animation(self, dt):
        # Hole die aktuellen Winkel vom Parser
        try:
            # Verwende die safe_float Funktion für robuste Typkonvertierung
            heel_angle = safe_float(getattr(self.app.parser, 'roll', 0.0))
            pitch_angle = safe_float(getattr(self.app.parser, 'pitch', 0.0))
            
            # Aktualisiere die Text-Labels mit den echten Parser-Daten
            self.angle_label.text = f'Heel: {heel_angle:+.1f}°'
            self.angle_pitch_label.text = f'Trim: {pitch_angle:+.1f}°'
            
            # Aktualisiere die Neigungsanzeige mit dem Roll-Winkel (Heel)
            self.inclinometer.update_angle(heel_angle)
            
        except Exception as e:
            # Fallback bei Fehler - verwende Standardwerte
            print(f"Fehler beim Abrufen der Neigungsdaten: {e}")
            heel_angle = 0.0
            pitch_angle = 0.0
            self.angle_label.text = f'Heel: ERR{heel_angle:+.1f}°'
            self.angle_pitch_label.text = f'Trim: ERR{pitch_angle:+.1f}°'
            self.inclinometer.update_angle(heel_angle)

###############################################################################
class HomeView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app            = app
        self._setup_ui()

        self.text_buttons = [
            getattr(self, attr) for attr in [
                'MENU_button_label'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for button in self.text_buttons:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            button.color = (factor, factor, factor, button.color[3])

    def _setup_ui(self):
        #Logo
        self.add_widget(Image(
            source='/home/Indy/Desktop/Master_Code/src/images/haw_logo.png',
            size_hint = (0.12, 0.12),
            pos_hint = {'x':0,'top': 1}
        ))
        
        # Überschrift
        self.create_label('BOAT DATA', 40, "#000000", (1, 0.1), {'top': 1})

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
        
        # Animation Container
        self._setup_animation()
        
        # Anzeigebereiche
        self._setup_display_areas()

        # Menü Button
        self.MENU_button_label = self.create_button('MENU', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.button_behavior)

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_daten, self.app.config_data.UPDATE_INTERVAL_MS/1000)
 
        self.update_uhrzeit()
        self.update_anzeige_titel()
        self.update_anzeigen()
        self.update_animation()
        
    def _setup_animation(self):
        #Setup für die Neigungsanimation
        self.animation_container = FloatLayout(size_hint=(0.35, 0.35),
                                              pos_hint={'x': 0.325, 'y': 0})
        self.add_widget(self.animation_container)

        # Neigungsanzeige Widget
        self.inclinometer = BoatInclinometer(size_hint=(0.8, 0.8),
                                           pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.animation_container.add_widget(self.inclinometer)

        self._create_number_labels()

        # Zahl-Anzeige des Neigungswinkels - DIREKT ZUM CONTAINER HINZUFÜGEN
        self.angle_label = Label(text='Heel: 0.0°', font_size=20, color="#000000",
                                size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.42})
        self.animation_container.add_widget(self.angle_label)

        self.angle_pitch_label = Label(text='Trim: 0.0°', font_size=20, color="#000000",
                                      size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.34})
        self.animation_container.add_widget(self.angle_pitch_label)
        
    def _create_number_labels(self):
        """Erstellt Text-Labels für die Zahlen außerhalb des Kreises"""
        # Label für 0° - oben in der Mitte
        self.label_0 = Label(text='0°', font_size=20, color=(0, 0, 0, 1),
                           size_hint=(None, None), size=(40, 40),
                           pos_hint={'center_x': 0.507, 'top': 0.99})
        self.animation_container.add_widget(self.label_0)
        
        # Label für 30° - rechts oben
        self.label_30 = Label(text='30°', font_size=20, color=(0, 0, 0, 1),
                            size_hint=(None, None), size=(50, 40),
                            pos_hint={'right': 0.7, 'top': 0.94})
        self.animation_container.add_widget(self.label_30)
        
        # Label für -30° - links oben
        self.label_minus_30 = Label(text='-30°', font_size=20, color=(0, 0, 0, 1),
                                  size_hint=(None, None), size=(60, 40),
                                  pos_hint={'x': 0.3, 'top': 0.94})
        self.animation_container.add_widget(self.label_minus_30)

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
        self.update_animation()

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text

    def update_animation(self):
        # Hole die aktuellen Winkel vom Parser
        try:
            # Verwende die safe_float Funktion für robuste Typkonvertierung
            heel_angle = safe_float(getattr(self.app.parser, 'roll', 0.0))
            pitch_angle = safe_float(getattr(self.app.parser, 'pitch', 0.0))
            
            # Aktualisiere die Text-Labels mit den echten Parser-Daten
            self.angle_label.text = f'Heel: {heel_angle:+.1f}°'
            self.angle_pitch_label.text = f'Trim: {pitch_angle:+.1f}°'
            
            # Aktualisiere die Neigungsanzeige mit dem Roll-Winkel (Heel)
            self.inclinometer.update_angle(heel_angle)
            
        except Exception as e:
            # Fallback bei Fehler - verwende Standardwerte
            print(f"Error for getting clinometer data: {e}")
            heel_angle = 0.0
            pitch_angle = 0.0
            self.angle_label.text = f'Heel: ERR'
            self.angle_pitch_label.text = f'Trim: ERR'
            self.inclinometer.update_angle(heel_angle)
    
###############################################################################
class MenuView(BaseView): 
    def __init__(self, app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self.dropdown = None
        self._setup_ui()
        
        self.text_buttons = [
            getattr(self, attr) for attr in [
                'EXIT_button_label', 'NIGHTMODE_button_label',
                'main_dropdown_button'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for button in self.text_buttons:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            button.color = (factor, factor, factor, button.color[3])

    def _setup_ui(self):
        
        # Menü-Überschrift
        self.create_label('MENU', 40, "#000000", (1, 0.1), {'top': 1})

        # Dropdown-Menü Bereich
        self.dropdown_layout = BoxLayout(orientation='vertical',
                                        size_hint=(0.4, 0.2),
                                        pos_hint={'center_x': 0.5, 'center_y': 0.7},
                                        spacing=20)
        self.add_widget(self.dropdown_layout)

        # Haupt-Button für Dropdown
        self.main_dropdown_button = Button(text='Settings',
                                        size_hint=(1, 0.3),
                                        bold=True,
                                        background_color=(0.2, 0.8, 0.8, 1))
        self.main_dropdown_button.bind(on_release=self.open_dropdown)
        self.dropdown_layout.add_widget(self.main_dropdown_button)

        # Exit-Button
        self.EXIT_button_label = self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.back_home)
        self.NIGHTMODE_button_label = self.create_button('NIGHT MODE', (0.15, 0.08), {'left': 1, 'bottom': 1}, 
                         self.Night_behavior)
        
    def open_dropdown(self, instance):
        if self.dropdown is not None: 
            return
        self.dropdown = DropDown(auto_dismiss = True)
        self.dropdown.bind(on_dismiss=self._dropdown_closed)
        options = [
            ('Display configuration', 'Anzeige Konfiguration'),
            ('Clinometer', 'Neigungsanzeige'),
            ('Winddata', 'Windanimation'),
            ('Brightness', 'Helligkeit'),
            ('Quit system', 'System verlassen'),
            ('Restart', 'Neustart'),
            ('Shutdown', 'Herunterfahren')
        ]
        
        brg = safe_float(anzeige_config.helligkeit_anz)/100.0

        for text, option_id in options:
            btn = Button(
                text=text,
                size_hint_y=None,
                height=44,
                background_color=(0.2, 0.8, 0.8, 1),
                color=(brg, brg, brg, 1)
            )
            
            btn.bind(on_release=lambda btn,opt=option_id: self.dropdown_select(opt))
            self.dropdown.add_widget(btn)

        self.dropdown.open(instance)

    def _dropdown_closed(self, instance):
        # Dropdown ist geschlossen (egal wie)
        self.dropdown = None
        
    def dropdown_select(self, option_id):
        if self.dropdown: 
            self.dropdown.dismiss()
            self.dropdown = None

        if option_id == 'Helligkeit':
            self.open_helligkeit()
        elif option_id == 'Anzeige Konfiguration':
            self.open_config()
        elif option_id == 'Neigungsanzeige':
            self.open_animation()
        elif option_id == 'Windanimation':
            self.open_windanimation()
        elif option_id == 'System verlassen':
            self.open_systemclose()
        elif option_id == 'Neustart':
            self.open_reboot()
        elif option_id == 'Herunterfahren':
            self.open_shutdown()

    def _update_rect(self, instance, value):
        self.rect.pos = instance.pos
        self.rect.size = instance.size

    def back_home(self, *args):
        self.app.screen_manager.current = 'homeview'

    def Night_behavior(self, *args):
        self.app.screen_manager.current = 'nightview'
        self.app.parser.send_night_mode_activ()

    def open_helligkeit(self):
        """Öffnet das Helligkeits-Popup"""
        popup = HelligkeitPopup(app=App.get_running_app())
        popup.open()

    def open_systemclose(self):
        self._show_popup("Quit system", "Sure to quit?", self._execute_systemclose)

    def open_reboot(self):
        self._show_popup("Restart", "Sure to restart?", self._execute_reboot)

    def open_shutdown(self):
        self._show_popup("Shutdown", "Sure to shutdown?", self._execute_shutdown)

    def _show_popup(self, title, message, callback):
        content = BoxLayout(orientation='vertical', spacing=10)
        
        btn_layout = BoxLayout(orientation='horizontal', spacing=10, size_hint=(1, 0.4))
        
        cancel_btn = Button(text='Cancel')
        confirm_btn = Button(text='Confirm')
        
        popup = Popup(
            title=title,
            content=content,
            size_hint=(0.6, 0.4)
        )
        
        content.add_widget(Label(text=message))
        btn_layout.add_widget(cancel_btn)
        btn_layout.add_widget(confirm_btn)
        content.add_widget(btn_layout)
        
        cancel_btn.bind(on_press=popup.dismiss)
        confirm_btn.bind(on_press=callback)
        
        popup.open()

    def _execute_systemclose(self, instance):
        subprocess.Popen(['lxterminal'])
        #App.get_running_app().stop()

    def _execute_shutdown(self, instance):
        subprocess.run(["sudo", "shutdown", "-h", "now"])
    
    def _execute_reboot(self, instance):
        subprocess.run(["sudo", "shutdown", "-r", "now"])

    def open_config(self):
        self.app.screen_manager.current = 'configview'

    def open_animation(self):
        self.app.screen_manager.current = 'animationview'
    
    def open_windanimation(self):
        self.app.screen_manager.current = 'windanimationview'

###############################################################################
class ConfigView(BaseView):
    def __init__(self,app, **kwargs):
        super().__init__(**kwargs)
        self.app = app
        self._original_values = {} 
        self._setup_ui()

        self.text_buttons = [
            getattr(self, attr) for attr in [
                'EXIT_button_label', 'CANCEL_button_label'
            ]
        ]
        self.dd_buttons = [
            getattr(self, attr) for attr in [
                'tl', 'tm', 'tr',
                'ml', 'mm', 'mr',
                'bl', 'br'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for button in self.text_buttons:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            button.color = (factor, factor, factor, button.color[3])
        for main_button in self.dd_buttons:
            main_button.color = (factor, factor, factor, button.color[3])

    def _setup_ui(self):
        self.create_label('DISPLAY CONFIGURATION', 40, "#000000", (1, 0.1), {'top': 1})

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
        self.EXIT_button_label = self.create_button('SAVE & EXIT', (0.4, 0.08), 
                         {'center_x': 0.5, 'bottom': 0.2}, self.save_konfiguration)
        
        # Cancel-Button
        self.CANCEL_button_label = self.create_button('CANCEL', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.cancel)

        # Standardwerte setzen
        self._init_current_values()

    def on_enter(self, *args):
        """Wird aufgerufen, wenn diese View angezeigt wird"""
        super().on_enter(*args)
        # Stelle sicher, dass mit aktuellen Werten gestartet
        self._reset_to_original_values()

    def _create_display_areas(self):
        """Erstellt alle Anzeigebereiche"""
        # Obere Reihe
        self.tl = self._create_display_area('links_oben', 'display top left', self.anzeige_layout_oben)
        self.tm = self._create_display_area('mitte_oben', 'display top middle', self.anzeige_layout_oben)
        self.tr = self._create_display_area('rechts_oben', 'display top right', self.anzeige_layout_oben)
        
        # Mittlere Reihe
        self.ml = self._create_display_area('links_mitte', 'display middle left', self.anzeige_layout_mitte)
        self.mm = self._create_display_area('mitte_mitte', 'display middle centre', self.anzeige_layout_mitte)
        self.mr = self._create_display_area('rechts_mitte', 'display middle right', self.anzeige_layout_mitte)
        
        # Untere Reihe
        self.bl = self._create_display_area('links_unten', 'display bottom left', self.anzeige_layout_unten)
        self.br = self._create_display_area('rechts_unten', 'display bottom right', self.anzeige_layout_unten)

    def _create_display_area(self, area_id, title, parent_layout):
        container = BoxLayout(orientation='vertical', size_hint=(0.3, 1), spacing=2)
        parent_layout.add_widget(container)

        label = Label(text=title, font_size=20, color='#000000', size_hint=(1, 0.01))
        container.add_widget(label)

        brg = safe_float(anzeige_config.helligkeit_anz)/100.0
        main_button = Button(text='select', size_hint=(1, 0.01), background_color='#33cccc', color=(brg, brg, brg, 1))
        container.add_widget(main_button)

        anzeige = Label(text=f'Tiefe: 0.0', font_size=24, color='#006666', size_hint=(1, 0.01))
        container.add_widget(anzeige)

        def open_dropdown(btn):
            dropdown = DropDown(auto_dismiss=True)
            
            # Container für die Buttons
            button_layout = BoxLayout(orientation='vertical', size_hint_y=None)
            button_layout.bind(minimum_height=button_layout.setter('height'))

            options = [
                ('Tiefe', 'tiefe'),
                ('STW', 'speed'),
                ('Max Speed', 'maxspeed'),
                ('AVG Speed', 'avg'),
                ('Windspeed', 'wind_speed'),
                ('Winddirection', 'wind_dir'),
                ('Wassertemperatur', 'wasser_temp'),
                ('LOG', 'log'),
                ('TRIP', 'trip'),
                ('Trim', 'pitch'),
                ('Heel', 'roll'),
                ('--', 'leer')
            ]
            brg = safe_float(anzeige_config.helligkeit_anz)/100.0
            for text, opt_id in options:
                b = Button(text=text, size_hint_y=None, height=44, color=(brg, brg, brg, 1))
                # Übergabe des Dropdowns direkt an die Auswahlfunktion
                b.bind(on_release=lambda b, opt=opt_id: self.bereich_auswahl(area_id, b, opt, dropdown))
                dropdown.add_widget(b)

            dropdown.open(btn)

        main_button.bind(on_release=open_dropdown)

        # Widgets speichern (Dropdown nicht nötig)
        setattr(self, f'main_button_{area_id}', main_button)
        setattr(self, f'anzeige_{area_id}', anzeige)
        return main_button

    def _init_current_values(self):
        """Initialisiert die aktuellen Werte und speichert Originalwerte"""
        # Speichere Originalwerte (Kopien, nicht Referenzen)
        self._original_values = {
            'links_oben': anzeige_config.links_oben_anzeige,
            'mitte_oben': anzeige_config.mitte_oben_anzeige,
            'rechts_oben': anzeige_config.rechts_oben_anzeige,
            'links_mitte': anzeige_config.links_mitte_anzeige,
            'mitte_mitte': anzeige_config.mitte_mitte_anzeige,
            'rechts_mitte': anzeige_config.rechts_mitte_anzeige,
            'links_unten': anzeige_config.links_unten_anzeige,
            'rechts_unten': anzeige_config.rechts_unten_anzeige
        }
        
        # Setze aktuelle Werte basierend auf Originalwerten
        self._reset_to_original_values()

    def _reset_to_original_values(self):
        """Setzt alle Werte zurück zu den gespeicherten Originalwerten"""
        for area, value in self._original_values.items():
            setattr(self, f'aktuelle_{area}_anzeige', value)
            
            # Aktualisiere auch den Button-Text basierend auf dem Wert
            main_button = getattr(self, f'main_button_{area}', None)
            if main_button:
                # Finde den passenden Text für den Wert
                options = {
                    'tiefe': 'Tiefe',
                    'speed': 'STW',
                    'maxspeed': 'Max Speed',
                    'avg': 'AVG Speed',
                    'wind': 'Wind',
                    'wasser_temp': 'Wassertemperatur',
                    'log': 'LOG',
                    'trip': 'TRIP',
                    'pitch': 'Trim',
                    'roll': 'Heel',
                    'leer': '--'
                }
                # Finde den Text für den aktuellen Wert
                for opt_text, opt_id in options.items():
                    if opt_id.lower().replace(' ', '') == value:
                        main_button.text = opt_text
                        break
                    else:
                        main_button.text = 'select' # Fallback

    def bereich_auswahl(self, bereich, button, option_id, dropdown):
        main_button = getattr(self, f'main_button_{bereich}')
        main_button.text = button.text
        setattr(self, f'aktuelle_{bereich}_anzeige', option_id)
        dropdown.dismiss()

    def cancel(self, *args):
        """Setzt alle Änderungen zurück und kehrt zurück"""
        # Setze alle Werte zurück zu den Originalwerten
        self._reset_to_original_values()

        self.app.screen_manager.current = 'homeview'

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

        # Aktualisiere auch die Originalwerte für das nächste Mal
        self._original_values = {
            'links_oben': self.aktuelle_links_oben_anzeige,
            'mitte_oben': self.aktuelle_mitte_oben_anzeige,
            'rechts_oben': self.aktuelle_rechts_oben_anzeige,
            'links_mitte': self.aktuelle_links_mitte_anzeige,
            'mitte_mitte': self.aktuelle_mitte_mitte_anzeige,
            'rechts_mitte': self.aktuelle_rechts_mitte_anzeige,
            'links_unten': self.aktuelle_links_unten_anzeige,
            'rechts_unten': self.aktuelle_rechts_unten_anzeige
        }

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
                    'tiefe': 'Depth', 'speed': 'STW', 'maxspeed': 'Max Speed', 'avg': 'AVG Speed',
                    'wind_speed': 'Wind Speed','wind_dir': 'Wind Direction', 'wasser_temp': 'Watertemp', 
					'log': 'LOG', 'trip': 'Trip', 'pitch': 'Trim','roll': 'Heel', 'leer': ''
                }
                titel = titel_mapping.get(display_type, '')
                
                # Wert generieren
                wert = GetData.get_display_value(display_type, myself=self)
                
                if display_type == 'leer':
                    anzeige_widget.text = ''
                else:
                    anzeige_widget.text = f'{titel}: {wert}'

###############################################################################
class NightView(BaseView):
    def __init__(self, app, **kwargs):
        super().__init__(background_color=(0, 0, 0, 1), **kwargs)
        self.app = app
        self._setup_ui()

        # Alle Labels sammeln, deren Farbe angepasst werden soll
        self.text_labels = [
            getattr(self, attr) for attr in [
                'datum_label', 'uhrzeit_label',
                'links_oben_label', 'links_oben_wert',
                'mitte_oben_label', 'mitte_oben_wert',
                'rechts_oben_label', 'rechts_oben_wert',
                'links_mitte_label', 'links_mitte_wert',
                'mitte_mitte_label', 'mitte_mitte_wert',
                'rechts_mitte_label', 'rechts_mitte_wert',
                'links_unten_label', 'links_unten_wert',
                'rechts_unten_label', 'rechts_unten_wert',
                'headline_label', 'button_label'
            ]
        ]

    def set_button_helligkeit(self, percent: float):
        """Passt die Helligkeit der Schrift an (0=schwarz, 100=weiß)"""
        factor = max(0, min(percent / 100.0, 1.0))
        for label in self.text_labels:
            # Ausgangsfarbe ist weiß (1,1,1), multiplizieren mit factor
            label.color = (factor, factor, factor, label.color[3])

        self.angle_pitch_label.color = (factor, factor, factor, label.color[3])
        self.angle_label.color = (factor, factor, factor, label.color[3])
        self.label_0.color = (factor, factor, factor, label.color[3])
        self.label_30.color = (factor, factor, factor, label.color[3])
        self.label_minus_30.color = (factor, factor, factor, label.color[3])

    def _setup_ui(self):

        self.headline_label = self.create_label('BOAT DATA', 40, "#FFFFFF", (1, 0.1), {'top': 1})
    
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

        # Animation Container
        self._setup_animation()

        # Anzeigebereiche
        self._setup_display_areas()
        
        # Exit-Button
        self.button_label = self.create_button('EXIT', (0.08, 0.08), {'right': 1, 'bottom': 1}, 
                         self.back_to_home, background_color="#000000", color='#FFFFFF')
        

        # Daten-Update jede Sekunde
        Clock.schedule_interval(self.update_daten, self.app.config_data.UPDATE_INTERVAL_MS/1000)

        self.update_uhrzeit()
        self.update_anzeige_titel()
        self.update_anzeigen()
        self.update_animation()

    def _setup_animation(self):
        #Setup für die Neigungsanimation
        self.animation_container = FloatLayout(size_hint=(0.35, 0.35),
                                              pos_hint={'x': 0.325, 'y': 0})
        self.add_widget(self.animation_container)

        # Neigungsanzeige Widget
        self.inclinometer = BoatInclinometer(size_hint=(0.8, 0.8),
                                           pos_hint={'center_x': 0.5, 'center_y': 0.5})
        self.animation_container.add_widget(self.inclinometer)

        self._create_number_labels()

        # Zahl-Anzeige des Neigungswinkels - DIREKT ZUM CONTAINER HINZUFÜGEN
        self.angle_label = Label(text='Heel: 0.0°', font_size=20, color="#FFFFFF",
                                size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.42})
        self.animation_container.add_widget(self.angle_label)

        self.angle_pitch_label = Label(text='Trim: 0.0°', font_size=20, color="#FFFFFF",
                                      size_hint=(1, 0.1), pos_hint={'center_x': 0.5, 'top': 0.34})
        self.animation_container.add_widget(self.angle_pitch_label)
        
        
    def _create_number_labels(self):
        """Erstellt Text-Labels für die Zahlen außerhalb des Kreises"""
        # Label für 0° - oben in der Mitte
        self.label_0 = Label(text='0°', font_size=20, color=(1,1,1,1),
                           size_hint=(None, None), size=(40, 40),
                           pos_hint={'center_x': 0.507, 'top': 0.99})
        self.animation_container.add_widget(self.label_0)
        
        # Label für 30° - rechts oben
        self.label_30 = Label(text='30°', font_size=20, color=(1,1,1,1),
                            size_hint=(None, None), size=(50, 40),
                            pos_hint={'right': 0.7, 'top': 0.94})
        self.animation_container.add_widget(self.label_30)
        
        # Label für -30° - links oben
        self.label_minus_30 = Label(text='-30°', font_size=20, color=(1,1,1,1),
                                  size_hint=(None, None), size=(60, 40),
                                  pos_hint={'x': 0.3, 'top': 0.94})
        self.animation_container.add_widget(self.label_minus_30)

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
        self.update_animation()

    def update_uhrzeit(self):
        jetzt = datetime.now()
        datum_text = jetzt.strftime("%d.%m.%Y") 
        uhrzeit_text = jetzt.strftime("%H:%M:%S")  

        self.datum_label.text = datum_text
        self.uhrzeit_label.text = uhrzeit_text
    
    def update_animation(self):
        # Hole die aktuellen Winkel vom Parser
        try:
            # Verwende die safe_float Funktion für robuste Typkonvertierung
            heel_angle = safe_float(getattr(self.app.parser, 'roll', 0.0))
            pitch_angle = safe_float(getattr(self.app.parser, 'pitch', 0.0))
            
            # Aktualisiere die Text-Labels mit den echten Parser-Daten
            self.angle_label.text = f'Heel: {heel_angle:+.1f}°'
            self.angle_pitch_label.text = f'Trim: {pitch_angle:+.1f}°'
            
            # Aktualisiere die Neigungsanzeige mit dem Roll-Winkel (Heel)
            self.inclinometer.update_angle(heel_angle)
            
        except Exception as e:
            # Fallback bei Fehler - verwende Standardwerte
            print(f"Error for getting clinometer data: {e}")
            heel_angle = 0.0
            pitch_angle = 0.0
            self.angle_label.text = f'Heel: ERR'
            self.angle_pitch_label.text = f'Trim: ERR'
            self.inclinometer.update_angle(heel_angle)
    
    def back_to_home(self, *args):
        # Hintergrund wieder auf weiß setzten
        Window.clearcolor = (1,1,1,1)
        self.app.screen_manager.current = 'homeview'
        self.app.parser.send_night_mode_inactiv()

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
            ('configview', ConfigView(app=self)),
            ('animationview', AnimationView(app=self)),
            ('windanimationview', WindAnimationView(app=self))
        ]
        for name, view in screens:
            screen = Screen(name=name)
            screen.add_widget(view)
            self.screen_manager.add_widget(screen)
            view.set_helligkeit(safe_float(anzeige_config.helligkeit_anz))
            if hasattr(view, 'set_button_helligkeit') and callable(view.set_button_helligkeit):
                view.set_button_helligkeit(safe_float(anzeige_config.helligkeit_anz))
        
        return self.screen_manager
        
