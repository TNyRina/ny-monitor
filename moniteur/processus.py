"""Onglet Processus : tri, recherche et arrêt."""
import psutil
from gi.repository import Gtk

from .graphiques import texte


class Processus(Gtk.Box):
    def __init__(self):
        super().__init__(orientation=Gtk.Orientation.VERTICAL, spacing=8,
                         margin_top=8, margin_bottom=16,
                         margin_start=16, margin_end=16)
        self.lignes = {}   # pid -> itérateur
        self.objets = {}   # pid -> psutil.Process
        self.a_confirmer = None
        self.recherche = Gtk.SearchEntry(placeholder_text="Filtrer par nom")
        self.append(self.recherche)

        # PID, nom, utilisateur, CPU %, mémoire Mo
        self.modele = Gtk.ListStore(int, str, str, float, float)
        self.filtre = self.modele.filter_new()
        self.filtre.set_visible_func(self.visible)
        self.recherche.connect("search-changed",
                               lambda _e: self.filtre.refilter())
        tri = Gtk.TreeModelSort(model=self.filtre)
        tri.set_sort_column_id(4, Gtk.SortType.DESCENDING)
        self.vue = Gtk.TreeView(model=tri)
        titres = ("PID", "Nom", "Utilisateur", "CPU %", "Mémoire (Mo)")
        for i, titre in enumerate(titres):
            rendu = Gtk.CellRendererText()
            colonne = Gtk.TreeViewColumn(titre, rendu, text=i)
            if i >= 3:
                colonne.set_cell_data_func(rendu, self.arrondir, i)
            colonne.set_sort_column_id(i)
            colonne.set_resizable(True)
            colonne.set_expand(i == 1)
            self.vue.append_column(colonne)
        self.append(Gtk.ScrolledWindow(child=self.vue, vexpand=True))

        pied = Gtk.Box(spacing=12)
        self.message = texte("discret", "Sélectionnez un processus.",
                             xalign=0, hexpand=True, wrap=True)
        self.bouton = Gtk.Button(label="Arrêter le processus")
        self.bouton.connect("clicked", self.arreter)
        pied.append(self.message)
        pied.append(self.bouton)
        self.append(pied)
        self.vue.get_selection().connect("changed", self.annuler)

    def visible(self, modele, it, _donnee):
        mot = self.recherche.get_text().lower()
        return mot in (modele[it][1] or "").lower()

    def arrondir(self, _col, rendu, modele, it, i):
        rendu.set_property("text", f"{modele[it][i]:.1f}")

    def actualiser(self):
        vus = set()
        attributs = ["name", "username", "cpu_percent", "memory_info"]
        for p in psutil.process_iter(attributs):
            info = p.info
            memoire = info["memory_info"]
            ligne = [p.pid, info["name"] or "?", info["username"] or "?",
                     info["cpu_percent"] or 0.0,
                     memoire.rss / 1024**2 if memoire else 0.0]
            vus.add(p.pid)
            self.objets[p.pid] = p
            if p.pid in self.lignes:
                self.modele[self.lignes[p.pid]][:] = ligne
            else:
                self.lignes[p.pid] = self.modele.append(ligne)
        for pid in set(self.lignes) - vus:
            self.modele.remove(self.lignes.pop(pid))
            self.objets.pop(pid, None)

    def annuler(self, _selection):
        self.a_confirmer = None
        self.bouton.set_label("Arrêter le processus")

    def arreter(self, _bouton):
        modele, it = self.vue.get_selection().get_selected()
        if it is None:
            self.message.set_text("Sélectionnez d'abord un processus.")
            return
        pid, nom = modele[it][0], modele[it][1]
        if self.a_confirmer != pid:
            self.a_confirmer = pid
            self.bouton.set_label(f"Confirmer l'arrêt de {nom} ({pid})")
            return
        try:
            self.objets[pid].terminate()
            self.message.set_text(f"Arrêt demandé à {nom}.")
        except KeyError:
            self.message.set_text(f"{nom} n'existe plus.")
        except psutil.NoSuchProcess:
            self.message.set_text(f"{nom} n'existe plus.")
        except psutil.AccessDenied:
            self.message.set_text(f"Droits insuffisants pour arrêter {nom}.")
        self.annuler(None)
