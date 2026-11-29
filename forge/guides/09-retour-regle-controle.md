# Un retour d'usage devient une règle, puis un contrôle

Quand quelqu'un signale un défaut (« le e est bizarre », « les accents sont trop fins », « ça devient trop
géométrique »), le travail a quatre temps. Sauter le troisième, c'est refaire la même erreur à la police suivante.

1. **Comprendre le défaut en termes de dessin.** Regarde la lettre en grand (`peek.py … --raw`) et nomme la cause :
   « la fin du trait est écrite à 72° alors que la corde est à 27° », pas « la courbe est moche ».
2. **Corriger par la cause, pour toute la famille.** Si le e a ce défaut, c, s, r, 3, 5 l'ont sans doute aussi.
   Corrige la fonction commune, pas la lettre.
3. **Écrire la règle** (une phrase, avec son pourquoi) dans le README de la forge et dans le guide 05, et en faire un
   **contrôle** qui lèvera une alerte la prochaine fois : une mesure dans `check.py` (voir les tests existants : chacun
   mesure une chose et ajoute `alerts.append(('NOM', glyphe, graisse, message))`), ou une règle dans
   `gestes._regles_du_trait` pour ce qui concerne la forme d'un trait. Vérifie que le contrôle attrape bien l'ancien
   défaut (remets-le une seconde) et ne lève rien sur les autres polices (`check.py` sur chaque `.json` de la forge).
4. **Ne pas sur-corriger.** Enlever un défaut ne doit pas enlever le caractère. Si la correction rend la police plus
   fade, propose 2 à 4 pistes sur quelques lettres et laisse choisir.

Quand un retour contredit une règle existante, c'est la demande explicite qui gagne — pour cette police. La règle
générale reste, avec « sauf demande contraire ».
