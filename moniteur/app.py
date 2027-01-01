"""Fenêtre principale."""
from pathlib import Path

import gi

gi.require_version("Gtk", "4.0")
gi.require_version("Gdk", "4.0")
gi.require_foreign("cairo")
from gi.repository import Gdk, GLib, Gtk  # noqa: E402

from .apercu import Apercu  # noqa: E402
from .processus import Processus  # noqa: E402


class Fenetre(Gtk.ApplicationWindow):
    def __init__(self, app):
        super().__init__(application=app, title="Moniteur Ubuntu",
                         default_width=1000, default_height=760)
        self.apercu, self.processus = Apercu(), Processus()
        self.pile = Gtk.Stack(
            transition_type=Gtk.StackTransitionType.CROSSFADE)
        self.pile.add_titled(self.apercu, "apercu", "Vue d'ensemble")
        self.pile.add_titled(self.processus, "processus", "Processus")
        entete = Gtk.HeaderBar()
        entete.set_title_widget(Gtk.StackSwitcher(stack=self.pile))
        self.pause = Gtk.ToggleButton(label="Pause")
        entete.pack_end(self.pause)
        self.set_titlebar(entete)
        self.set_child(self.pile)

        self.tour = 0
        self.actualiser()
        self.minuteur = GLib.timeout_add_seconds(1, self.actualiser)
        self.connect("close-request", self.fermer)

    def actualiser(self):
        if not self.pause.get_active():
            self.apercu.actualiser()
            if self.tour % 2 == 0:
                self.processus.actualiser()
            self.tour += 1
        return GLib.SOURCE_CONTINUE

    def fermer(self, _fenetre):
        GLib.source_remove(self.minuteur)
        return False


def activer(app):
    fenetre = app.get_active_window()
    if not fenetre:
        Gtk.Settings.get_default().set_property(
            "gtk-application-prefer-dark-theme", True)
        style = Gtk.CssProvider()
        style.load_from_path(str(Path(__file__).with_name("style.css")))
        Gtk.StyleContext.add_provider_for_display(
            Gdk.Display.get_default(), style,
            Gtk.STYLE_PROVIDER_PRIORITY_APPLICATION)
        fenetre = Fenetre(app)
    fenetre.present()


def lancer(argv):
    app = Gtk.Application(application_id="mg.ny.Moniteur")
    app.connect("activate", activer)
    return app.run(argv)
