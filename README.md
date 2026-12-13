# Coin Flipper

Un petit clicker de pile ou face en Python, avec Tkinter (déjà inclus dans Python, rien à installer).

On clique sur la pièce pour la lancer : **Face** rapporte de l'argent, et plusieurs Faces d'affilée forment un **combo** qui multiplie les gains. **Pile** ne rapporte presque rien et casse le combo. Avec l'argent, on achète des améliorations :

- **Valeur de la pièce** : chaque Face rapporte plus
- **Plus de pièces** : on lance plusieurs pièces à chaque clic
- **Pièce truquée** : plus de chances de tomber sur Face
- **Bonus de combo** : chaque Face d'affilée compte davantage
- **Lanceur automatique** : des lancers gratuits chaque seconde

La partie est sauvegardée dans `sauvegarde.json` à chaque achat et à la fermeture.

## Lancer le jeu

```
python coin_flipper.py
```

Clic sur la pièce ou touche espace pour lancer.
