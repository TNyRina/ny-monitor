"""Onglet Vue d'ensemble."""
import os

import psutil
from gi.repository import Gtk

from . import donnees
from .graphiques import Barre, Courbe, carte
from .donnees import taille


class Apercu(Gtk.ScrolledWindow):
    def __init__(self):
        super().__init__(vexpand=True)
        page = Gtk.Box(orientation=Gtk.Orientation.VERTICAL, spacing=14,
                       margin_top=8, margin_bottom=16,
                       margin_start=16, margin_end=16)
        self.cpu = Courbe("Processeur")
        self.ram = Courbe("Mémoire")
        self.net = Courbe("Réseau", maximum=None)
        self.io = Courbe("Activité disque", maximum=None)
        for gauche, droite in ((self.cpu, self.ram), (self.net, self.io)):
            rangee = Gtk.Box(spacing=14, homogeneous=True)
            rangee.append(gauche)
            rangee.append(droite)
            page.append(rangee)

        coeurs = carte("Cœurs")
        grille = Gtk.Grid(column_spacing=20, row_spacing=8,
                          column_homogeneous=True)
        self.coeurs = [Barre(f"CPU {i}") for i in range(psutil.cpu_count())]
        for i, barre in enumerate(self.coeurs):
            grille.attach(barre, i % 4, i // 4, 1, 1)
        coeurs.append(grille)
        page.append(coeurs)

        self.zone_disques = carte("Disques")
        self.disques = {}
        page.append(self.zone_disques)
        self.set_child(page)
        self.debits = donnees.Debits()
        psutil.cpu_percent(percpu=True)

    def actualiser(self):
        par_coeur = psutil.cpu_percent(percpu=True)
        total = sum(par_coeur) / len(par_coeur)
        charge = " / ".join(f"{c:.2f}" for c in os.getloadavg())
        self.cpu.maj([total], f"{total:.0f} %",
                     f"Température {donnees.temperature()}, charge {charge}, "
                     f"allumé depuis {donnees.duree_activite()}")
        for barre, valeur in zip(self.coeurs, par_coeur):
            barre.maj(valeur)

        ram, swap = psutil.virtual_memory(), psutil.swap_memory()
        etat_swap = (f"{taille(swap.used)} sur {taille(swap.total)}"
                     if swap.total else "désactivé")
        self.ram.maj([ram.percent, swap.percent], f"{ram.percent:.0f} %",
                     f"{taille(ram.available)} disponibles sur "
                     f"{taille(ram.total)}, cache {taille(ram.cached)}, "
                     f"swap (jaune) {etat_swap}")

        recu, envoye, lu, ecrit = self.debits.mesurer()
        self.net.maj([recu, envoye], f"↓ {taille(recu)}/s",
                     f"Envoi (jaune) {taille(envoye)}/s")
        self.io.maj([lu, ecrit], f"{taille(lu + ecrit)}/s",
                    f"Lecture {taille(lu)}/s, écriture (jaune) "
                    f"{taille(ecrit)}/s")
        self.actualiser_disques()

    def actualiser_disques(self):
        presents = donnees.disques()
        for point in list(self.disques):
            if point not in presents:
                self.zone_disques.remove(self.disques.pop(point))
        for point, u in presents.items():
            if point not in self.disques:
                self.disques[point] = Barre(point)
                self.zone_disques.append(self.disques[point])
            self.disques[point].maj(
                u.percent,
                f"{taille(u.free)} libres sur {taille(u.total)} "
                f"({u.percent:.0f} %)")
