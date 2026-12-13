// Les améliorations disponibles dans la boutique
const ameliorations = [
  { id: "clic",  nom: "Meilleur clic",     effet: "+1 coin par clic",       prixBase: 10 },
  { id: "carte", nom: "Carte graphique",   effet: "+1 coin par seconde",    prixBase: 15 },
  { id: "ferme", nom: "Ferme de mineurs",  effet: "+5 coins par seconde",   prixBase: 100 },
  { id: "datac", nom: "Datacenter",        effet: "+25 coins par seconde",  prixBase: 600 }
];

// Ce que le joueur possède (chargé depuis la sauvegarde si elle existe)
let coins = 0;
let possedes = { clic: 0, carte: 0, ferme: 0, datac: 0 };

// Les éléments de la page
const affichageCoins = document.getElementById("coins");
const affichageRate = document.getElementById("rate");
const boutonCoin = document.getElementById("coin");
const boutique = document.getElementById("shop");
const boutonReset = document.getElementById("reset");

// Le prix augmente de 15% à chaque achat
function prix(amelioration) {
  return Math.floor(amelioration.prixBase * Math.pow(1.15, possedes[amelioration.id]));
}

function coinsParClic() {
  return 1 + possedes.clic;
}

function coinsParSeconde() {
  return possedes.carte * 1 + possedes.ferme * 5 + possedes.datac * 25;
}

function formater(nombre) {
  return Math.floor(nombre).toLocaleString("fr-FR");
}

// Sauvegarde dans le navigateur
function sauvegarder() {
  try {
    localStorage.setItem("cryptominer", JSON.stringify({ coins: coins, possedes: possedes }));
  } catch (e) {
    // si le navigateur refuse, on ne sauvegarde simplement pas
  }
}

function charger() {
  try {
    const sauvegarde = JSON.parse(localStorage.getItem("cryptominer"));
    if (sauvegarde) {
      coins = sauvegarde.coins || 0;
      for (const id in possedes) {
        possedes[id] = (sauvegarde.possedes && sauvegarde.possedes[id]) || 0;
      }
    }
  } catch (e) {
    // sauvegarde illisible : on repart de zéro
  }
}

// Création des boutons de la boutique (une seule fois)
const boutonsBoutique = {};
ameliorations.forEach(function (a) {
  const li = document.createElement("li");
  const bouton = document.createElement("button");
  bouton.addEventListener("click", function () {
    acheter(a);
  });
  li.appendChild(bouton);
  boutique.appendChild(li);
  boutonsBoutique[a.id] = bouton;
});

function acheter(amelioration) {
  const cout = prix(amelioration);
  if (coins >= cout) {
    coins -= cout;
    possedes[amelioration.id]++;
    afficher();
    sauvegarder();
  }
}

// Met à jour tout ce qui est écrit sur la page
function afficher() {
  affichageCoins.textContent = formater(coins) + (Math.floor(coins) > 1 ? " coins" : " coin");
  affichageRate.textContent = formater(coinsParSeconde()) + (coinsParSeconde() > 1 ? " coins par seconde" : " coin par seconde");

  ameliorations.forEach(function (a) {
    const bouton = boutonsBoutique[a.id];
    bouton.disabled = coins < prix(a);
    bouton.innerHTML =
      a.nom + " (" + possedes[a.id] + ")" +
      '<span class="prix">' + formater(prix(a)) + "</span><br>" +
      "<small>" + a.effet + "</small>";
  });
}

// Clic sur la pièce
boutonCoin.addEventListener("click", function () {
  coins += coinsParClic();
  afficher();
});

// Chaque seconde, les mineurs rapportent des coins
setInterval(function () {
  coins += coinsParSeconde();
  afficher();
  sauvegarder();
}, 1000);

boutonReset.addEventListener("click", function () {
  if (confirm("Tout recommencer à zéro ?")) {
    coins = 0;
    for (const id in possedes) {
      possedes[id] = 0;
    }
    afficher();
    sauvegarder();
  }
});

charger();
afficher();
