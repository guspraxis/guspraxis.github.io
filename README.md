# guspraxis.github.io

Dépôt public de **Guspraxis** (étudiant en BUT GEII, développeur Roblox et projets électronique/robotique).
C'est aussi le dépôt GitHub Pages de mon compte : il sert de base pour un futur site perso.

## Contenu

| Dossier | Description |
|---|---|
| [`robot-suiveur-ligne/`](robot-suiveur-ligne/robot-suiveur-ligne.ino) | Code Arduino (carte de type ESP32) d'un robot suiveur de ligne pour une course |

## Robot suiveur de ligne

Programme sous forme de machine à états, avec 4 capteurs de ligne sous le robot, un jack de départ et un fin de course.

- **Départ** : le robot attend le retrait du jack et mesure le blanc pour régler son seuil.
- **Suivi de ligne** : correction proportionnelle entre les deux capteurs du milieu (`KP`).
- **Ligne perdue** : il tourne du côté où elle se trouvait en dernier.
- **Marqueurs et intersections** : les deux capteurs extérieurs détectent un marqueur, ralentissent, puis prennent le virage à gauche du raccourci.
- **Arrivée** : arrêt au fin de course ; remise en attente en remettant le jack.

Réglages principaux en haut du fichier : broches, vitesse de base `V`, vitesse réduite `VR`, gain `KP`.

## Statut

Projet personnel en cours, le code évolue au fil des essais.
