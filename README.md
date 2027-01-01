<<<<<<< HEAD
# ny-monitor
Application graphique pour superviser les ressources d'un système Ubuntu, écrite en Python avec GTK4, Cairo et psutil.
=======
# Moniteur Ubuntu

Application graphique pour superviser les ressources d'un système Ubuntu, écrite en Python avec GTK4, Cairo et psutil.

**Version 1.0**

## Présentation

Moniteur Ubuntu rassemble dans une seule fenêtre l'état de votre machine : ce qui sollicite le processeur, la mémoire disponible, la place restante sur les disques et le trafic réseau. Il s'adresse notamment aux développeurs qui veulent repérer rapidement un processus gourmand ou une partition presque pleine, sans enchaîner les commandes `top`, `free` et `df`.

## Captures d'écran

### Vue d'ensemble

![Vue d'ensemble : courbes, cœurs et disques](docs/vue.png)

### Processus

![Liste des processus avec recherche et arrêt](docs/processus.png)

## Fonctionnalités

- Courbes du processeur, de la mémoire, du réseau et de l'activité disque
- Utilisation par cœur, température, charge et durée d'activité
- Détails de la mémoire et du swap
- Espace libre par partition, avec alerte à partir de 90 %
- Liste des processus avec tri, recherche et arrêt après confirmation
- Bouton Pause et thème sombre

## Prérequis

- Ubuntu avec un environnement graphique
- Python 3, GTK4 et psutil

```bash
sudo apt install python3-gi python3-gi-cairo gir1.2-gtk-4.0 python3-psutil
```

## Installation et lancement

Téléchargez ou clonez ce dépôt, puis, depuis le dossier du projet :

```bash
python3 main.py
```


## Feuille de route

- [ ] Onglet de configuration (swap, `swappiness`, journaux, services)
- [ ] Nettoyage guidé des caches avec aperçu
- [ ] Paquet `.deb` et lanceur dans le menu des applications
>>>>>>> origin/master
