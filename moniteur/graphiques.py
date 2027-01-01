"""Composants dessinés avec Cairo."""
from collections import deque

from gi.repository import Gtk

POINTS = 90


def texte(classe, contenu="", **options):
    label = Gtk.Label(label=contenu, **options)
    label.add_css_class(classe)
    return label


def carte(titre):
    boite = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=8)
    boite.add_css_class("carte")
    boite.append(texte("titre", titre, xalign=0))
    return boite


class Courbe(Gtk.Box):
    """Carte avec une ou deux séries. maximum=None : échelle automatique."""

    COULEURS = [(0.22, 0.74, 0.97), (0.98, 0.75, 0.14)]

    def __init__(self, titre, maximum=100):
        super().__init__(hexpand=True)
        self.maximum = maximum
        self.series = [deque([0] * POINTS, maxlen=POINTS) for _ in range(2)]
        boite = carte(titre)
        boite.set_hexpand(True)
        self.valeur = texte("valeur", xalign=0)
        self.detail = texte("discret", xalign=0, wrap=True)
        self.zone = Gtk.DrawingArea(content_height=90, vexpand=True)
        self.zone.set_draw_func(self.dessiner)
        for enfant in (self.valeur, self.detail, self.zone):
            boite.append(enfant)
        self.append(boite)

    def maj(self, valeurs, principal, detail):
        for serie, v in zip(self.series, valeurs):
            serie.append(v)
        self.valeur.set_text(principal)
        self.detail.set_text(detail)
        self.zone.queue_draw()

    def dessiner(self, _zone, cr, l, h):
        haut = self.maximum or max(max(map(max, self.series)), 1024) * 1.1
        cr.set_line_width(1)
        cr.set_source_rgba(1, 1, 1, 0.08)
        for i in range(5):
            cr.move_to(0, 1 + i * (h - 2) / 4)
            cr.line_to(l, 1 + i * (h - 2) / 4)
        cr.stroke()
        for serie, couleur in zip(self.series, self.COULEURS):
            if not any(serie):
                continue
            pts = [(i * l / (POINTS - 1), h - 1 - v / haut * (h - 2))
                   for i, v in enumerate(serie)]
            cr.move_to(0, h)
            for p in pts:
                cr.line_to(*p)
            cr.line_to(l, h)
            cr.close_path()
            cr.set_source_rgba(*couleur, 0.15)
            cr.fill()
            cr.move_to(*pts[0])
            for p in pts[1:]:
                cr.line_to(*p)
            cr.set_line_width(2)
            cr.set_source_rgb(*couleur)
            cr.stroke()


class Barre(Gtk.Box):
    def __init__(self, titre):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=3,
                         hexpand=True)
        entete = Gtk.Box(spacing=8)
        entete.append(Gtk.Label(label=titre, xalign=0, hexpand=True))
        self.detail = texte("discret")
        entete.append(self.detail)
        self.barre = Gtk.ProgressBar()
        self.append(entete)
        self.append(self.barre)
        self.cible = 0
        self.barre.add_tick_callback(self.animer)

    def maj(self, pourcent, detail=None):
        self.cible = min(pourcent / 100, 1)
        self.detail.set_text(detail or f"{pourcent:.0f} %")
        if pourcent >= 90:
            self.barre.add_css_class("alerte")
        else:
            self.barre.remove_css_class("alerte")

    def animer(self, barre, _horloge):
        actuel = barre.get_fraction()
        if abs(self.cible - actuel) > 0.002:
            barre.set_fraction(actuel + (self.cible - actuel) * 0.12)
        return True
