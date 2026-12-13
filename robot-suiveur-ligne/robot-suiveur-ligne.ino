#include <Arduino.h>

// broches (capteurs de gauche a droite sous le robot)
const int C_EXT_G = 33;  // capteur exterieur gauche
const int C_G = 32;      // capteur milieu gauche
const int C_D = 35;      // capteur milieu droit
const int C_EXT_D = 34;  // capteur exterieur droit
const int FDC = 16;      // fin de course
const int JACK = 23;     // jack de depart
const int PWM1 = 26;     // moteur gauche
const int PWM2 = 27;     // moteur droit

const int V = 300;       // vitesse de base (0 a 1023)
const int VR = 250;      // vitesse reduite avant de tourner dans le raccourci
const float KP = 0.33;   // force de la correction

int etat = 0;
int valG, valD, extG, extD, jack, fdc;
int ligne, ecart, correction;
int seuil = 400;         // limite entre le blanc et la moquette, mesuree au depart
int ligneAGauche = 1;    // cote ou etait la ligne la derniere fois
unsigned long t0;

void setup() {
  pinMode(JACK, INPUT_PULLUP);
  pinMode(FDC, INPUT_PULLUP);
  ledcAttach(PWM1, 20000, 10);
  ledcAttach(PWM2, 20000, 10);
}

void loop() {
  // lecture des entrees
  valG = analogRead(C_G);
  valD = analogRead(C_D);
  extG = analogRead(C_EXT_G) > seuil;
  extD = analogRead(C_EXT_D) > seuil;
  jack = digitalRead(JACK);
  fdc = digitalRead(FDC) == LOW;

  // position de la ligne
  ligne = valG + valD > seuil;                      // 1 si la ligne est sous les capteurs du milieu
  ecart = (valG - valD) * 100 / (valG + valD + 1);  // de -100 (ligne a droite) a +100 (ligne a gauche)
  correction = KP * V * ecart / 100;
  if (ligne == 1) ligneAGauche = ecart > 0;
  else if (extG != extD) ligneAGauche = extG;

  if (fdc == 1 && etat != 0) etat = 7;

  switch (etat) {
    case 0:  // attente du depart, on mesure le blanc
      ledcWrite(PWM1, 0);
      ledcWrite(PWM2, 0);
      if (valG + valD > 200) seuil = (valG + valD) / 3;
      if (jack == 1) etat = 1;
      break;
    case 1:  // suivi de ligne
      ledcWrite(PWM1, constrain(V - correction, 0, V));
      ledcWrite(PWM2, constrain(V + correction, 0, V));
      if (ligne == 0) etat = 2;
      else if (extD == 1) t0 = millis();
      else if (extG == 1 && millis() - t0 > 200) etat = 3;
      break;
    case 2:  // ligne perdue : on tourne du cote ou elle etait
      if (ligneAGauche == 1) {
        ledcWrite(PWM1, 0);
        ledcWrite(PWM2, V);
      } else {
        ledcWrite(PWM1, V);
        ledcWrite(PWM2, 0);
      }
      if (ligne == 1) etat = 1;
      break;
    case 3:  // blanc a gauche : marqueur ou croisement ?
      ledcWrite(PWM1, constrain(V - correction, 0, V));
      ledcWrite(PWM2, constrain(V + correction, 0, V));
      if (ligne == 0) etat = 2;
      else if (extD == 1) etat = 1;
      else if (extG == 0) {
        t0 = millis();
        etat = 4;
      }
      break;
    case 4:  // marqueur passe : on ralentit jusqu'a l'intersection
      ledcWrite(PWM1, constrain(VR - correction, 0, VR));
      ledcWrite(PWM2, constrain(VR + correction, 0, VR));
      if (ligne == 0) etat = 6;
      else if (extD == 1 && millis() - t0 < 200) etat = 1;
      else if (extG == 1 && millis() - t0 > 100) etat = 5;
      else if (millis() - t0 > 4000) etat = 1;
      break;
    case 5:  // virage a gauche : on quitte l'ancienne ligne
      ledcWrite(PWM1, 0);
      ledcWrite(PWM2, V);
      if (ligne == 0) etat = 6;
      break;
    case 6:  // virage a gauche : on attend la nouvelle ligne
      ledcWrite(PWM1, 0);
      ledcWrite(PWM2, V);
      if (ligne == 1) etat = 1;
      break;
    case 7:  // arrivee
      ledcWrite(PWM1, 0);
      ledcWrite(PWM2, 0);
      if (jack == 0) etat = 0;
      break;
    default:
      etat = 0;
  }
}
