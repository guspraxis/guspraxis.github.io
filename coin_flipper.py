"""Coin Flipper : un petit clicker de pile ou face.

On clique sur la pièce, elle est lancée. Face rapporte de l'argent,
et plusieurs Faces d'affilée forment un combo qui multiplie les gains.
On dépense l'argent dans des améliorations.

Lancer le jeu : python coin_flipper.py   (Python 3, rien à installer)
"""
import json
import math
import os
import random
import tkinter as tk
from tkinter import messagebox, ttk

FICHIER = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sauvegarde.json")

# Couleurs
FOND = "#f4f1ea"
OR = "#e8b923"
OR_FONCE = "#a77c0b"
TEXTE = "#2b2b2b"

# Les améliorations : nom, description, prix de départ, hausse du prix, niveau max
AMELIORATIONS = {
    "valeur": ("Valeur de la pièce", "+1 € par Face", 10, 1.5, None),
    "pieces": ("Plus de pièces", "+1 pièce lancée à chaque clic", 60, 2.2, None),
    "truque": ("Pièce truquée", "+5 % de chance de Face", 40, 1.8, 8),
    "combo": ("Bonus de combo", "+0,1 par Face d'affilée", 120, 2.0, None),
    "auto": ("Lanceur automatique", "+1 lancer gratuit par seconde", 200, 1.8, None),
}

NB_IMAGES = 24  # nombre d'images de l'animation du lancer


def etat_initial():
    return {
        "argent": 0,
        "lancers": 0,
        "combo": 0,
        "niveaux": {cle: 0 for cle in AMELIORATIONS},
    }


etat = etat_initial()
occupe = {"lancer": False}  # True pendant que la pièce tourne


# ---------------------------------------------------------------- calculs

def prix(cle):
    _, _, base, hausse, _ = AMELIORATIONS[cle]
    return int(base * hausse ** etat["niveaux"][cle])


def chance_face():
    return 0.5 + 0.05 * etat["niveaux"]["truque"]


def bonus_combo():
    return 0.2 + 0.1 * etat["niveaux"]["combo"]


def valeur_face():
    """Argent gagné pour une Face, sans le combo."""
    return (1 + etat["niveaux"]["valeur"]) * (1 + etat["niveaux"]["pieces"])


def multiplicateur():
    return 1 + etat["combo"] * bonus_combo()


# ---------------------------------------------------------------- sauvegarde

def sauvegarder():
    try:
        with open(FICHIER, "w") as f:
            json.dump(etat, f)
    except OSError:
        pass  # pas grave si on ne peut pas sauvegarder


def charger():
    try:
        with open(FICHIER) as f:
            sauvegarde = json.load(f)
        etat["argent"] = sauvegarde["argent"]
        etat["lancers"] = sauvegarde["lancers"]
        for cle in AMELIORATIONS:
            etat["niveaux"][cle] = sauvegarde["niveaux"].get(cle, 0)
    except (OSError, ValueError, KeyError):
        pass  # pas de sauvegarde valide : on commence une nouvelle partie


# ---------------------------------------------------------------- fenêtre

fenetre = tk.Tk()
fenetre.title("Coin Flipper")
fenetre.configure(bg=FOND)
fenetre.resizable(False, False)

style = ttk.Style()
style.theme_use("clam")
style.configure("Centre.TButton", font=("Helvetica", 10), padding=8)
style.configure("TButton", font=("Helvetica", 10), padding=8, anchor="w", justify="left")

gauche = tk.Frame(fenetre, bg=FOND)
gauche.grid(row=0, column=0, padx=20, pady=20)
droite = tk.Frame(fenetre, bg=FOND)
droite.grid(row=0, column=1, padx=(0, 20), pady=20, sticky="n")

titre_argent = tk.Label(gauche, bg=FOND, fg=TEXTE, font=("Helvetica", 28, "bold"))
titre_argent.pack()
titre_stats = tk.Label(gauche, bg=FOND, fg="#666666", font=("Helvetica", 11))
titre_stats.pack()

canvas = tk.Canvas(gauche, width=360, height=300, bg=FOND, highlightthickness=0)
canvas.pack(pady=5)

message = tk.Label(gauche, bg=FOND, fg=TEXTE, font=("Helvetica", 13), height=2)
message.pack()

tk.Label(droite, text="Améliorations", bg=FOND, fg=TEXTE,
         font=("Helvetica", 14, "bold")).pack(anchor="w", pady=(0, 8))

boutons = {}


# ---------------------------------------------------------------- dessin

def dessiner_piece(echelle, texte, hauteur=0):
    """Dessine la pièce. echelle = 1 : de face, proche de 0 : vue de côté."""
    canvas.delete("all")
    cx, cy, r = 180, 165 - hauteur, 95
    # l'ombre rétrécit quand la pièce monte
    ombre = 70 * (1 - hauteur / 150)
    canvas.create_oval(cx - ombre, 275, cx + ombre, 291, fill="#d8d2c2", outline="")
    # la pièce
    largeur = max(r * echelle, 3)
    canvas.create_oval(cx - largeur, cy - r, cx + largeur, cy + r,
                       fill=OR, outline=OR_FONCE, width=6)
    interieur = max((r - 16) * echelle, 2)
    canvas.create_oval(cx - interieur, cy - r + 16, cx + interieur, cy + r - 16,
                       outline=OR_FONCE, width=2)
    if echelle > 0.45:
        canvas.create_text(cx, cy, text=texte, fill=OR_FONCE,
                           font=("Helvetica", 28, "bold"))


def rafraichir():
    """Met à jour les textes et les boutons."""
    titre_argent.config(text=f"{etat['argent']} €")
    titre_stats.config(text=f"{etat['lancers']} lancers  |  "
                            f"combo : {etat['combo']}  (x{multiplicateur():.1f})")
    for cle, bouton in boutons.items():
        nom, description, _, _, maximum = AMELIORATIONS[cle]
        niveau = etat["niveaux"][cle]
        if maximum is not None and niveau >= maximum:
            bouton.config(text=f"{nom} (niv. {niveau})\n{description}\nNiveau max", state="disabled")
        else:
            bouton.config(text=f"{nom} (niv. {niveau})\n{description}\nPrix : {prix(cle)} €",
                          state="normal" if etat["argent"] >= prix(cle) else "disabled")


# ---------------------------------------------------------------- jeu

def lancer(event=None):
    """Lance la pièce (clic sur la pièce ou touche espace)."""
    if occupe["lancer"]:
        return
    occupe["lancer"] = True
    resultat = "FACE" if random.random() < chance_face() else "PILE"
    animer(0, resultat)


def animer(i, resultat):
    """Anime la pièce : 2 tours pour Face, 2 tours et demi pour Pile."""
    if i > NB_IMAGES:
        dessiner_piece(1, resultat)
        appliquer(resultat)
        return
    t = i / NB_IMAGES
    angle = t * (4 * math.pi if resultat == "FACE" else 5 * math.pi)
    texte = "FACE" if math.cos(angle) > 0 else "PILE"
    dessiner_piece(abs(math.cos(angle)), texte, math.sin(t * math.pi) * 55)
    fenetre.after(20, animer, i + 1, resultat)


def appliquer(resultat):
    """Donne l'argent une fois que la pièce est retombée."""
    etat["lancers"] += 1
    pieces = 1 + etat["niveaux"]["pieces"]
    if resultat == "FACE":
        etat["combo"] += 1
        gain = round(valeur_face() * multiplicateur())
        message.config(text=f"Face !  +{gain} €")
    else:
        gain = pieces
        message.config(text=f"Pile...  +{gain} €, combo perdu" if etat["combo"] > 0
                       else f"Pile...  +{gain} €")
        etat["combo"] = 0
    etat["argent"] += gain
    occupe["lancer"] = False
    rafraichir()


def acheter(cle):
    if etat["argent"] >= prix(cle):
        etat["argent"] -= prix(cle)
        etat["niveaux"][cle] += 1
        rafraichir()
        sauvegarder()


def lancers_auto():
    """Chaque seconde, le lanceur automatique rapporte de l'argent."""
    niveau = etat["niveaux"]["auto"]
    if niveau > 0:
        etat["argent"] += niveau * valeur_face()
        rafraichir()
    fenetre.after(1000, lancers_auto)


def recommencer():
    if messagebox.askyesno("Recommencer", "Tout remettre à zéro ?"):
        etat.update(etat_initial())
        message.config(text="")
        rafraichir()
        sauvegarder()


def quitter():
    sauvegarder()
    fenetre.destroy()


# ---------------------------------------------------------------- démarrage

for cle in AMELIORATIONS:
    boutons[cle] = ttk.Button(droite, width=34, command=lambda c=cle: acheter(c))
    boutons[cle].pack(pady=3)

ttk.Button(droite, text="Recommencer", style="Centre.TButton", command=recommencer).pack(pady=(14, 0))

canvas.bind("<Button-1>", lancer)
fenetre.bind("<space>", lancer)
fenetre.protocol("WM_DELETE_WINDOW", quitter)

charger()
dessiner_piece(1, "FACE")
message.config(text="Clique sur la pièce pour la lancer")
rafraichir()
lancers_auto()
fenetre.mainloop()
