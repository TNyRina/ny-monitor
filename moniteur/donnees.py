"""Lecture des ressources système (aucun code graphique)."""
import time

import psutil


def taille(octets):
    for unite in ("o", "Ko", "Mo", "Go"):
        if octets < 1024:
            return f"{octets:.1f} {unite}"
        octets /= 1024
    return f"{octets:.1f} To"


class Debits:
    """Transforme des compteurs cumulés en débits par seconde."""

    def __init__(self):
        self.avant = self._lire()
        self.instant = time.monotonic()

    def _lire(self):
        net = psutil.net_io_counters()
        disque = psutil.disk_io_counters()
        return (net.bytes_recv, net.bytes_sent,
                disque.read_bytes if disque else 0,
                disque.write_bytes if disque else 0)

    def mesurer(self):
        apres, maintenant = self._lire(), time.monotonic()
        duree = max(maintenant - self.instant, 0.001)
        debits = [max(b - a, 0) / duree for a, b in zip(self.avant, apres)]
        self.avant, self.instant = apres, maintenant
        return debits  # réception, envoi, lecture, écriture


def disques():
    resultat = {}
    for part in psutil.disk_partitions():
        if part.fstype == "squashfs":
            continue
        try:
            resultat[part.mountpoint] = psutil.disk_usage(part.mountpoint)
        except OSError:
            pass
    return resultat


def temperature():
    capteurs = psutil.sensors_temperatures()
    for nom in ("coretemp", "k10temp", "cpu_thermal", "acpitz"):
        if capteurs.get(nom):
            return f"{max(c.current for c in capteurs[nom]):.0f} °C"
    return "n/d"


def duree_activite():
    minutes = int(time.time() - psutil.boot_time()) // 60
    return f"{minutes // 60} h {minutes % 60:02d}"
