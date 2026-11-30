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

## Le test qui garde la règle (`tests.py`)

Un contrôle peut se dérégler sans bruit : un seuil retouché, une fonction du moteur réécrite, et il ne voit plus le
défaut pour lequel il a été écrit. Chaque retour devenu règle a donc un test dans `tests.py` : une fonction
`test_<nom>` qui FABRIQUE le défaut (un trait de bec arrêté dix degrés après son délié), vérifie que la mesure le voit,
vérifie qu'elle se tait sur le cas propre, et vérifie que les bases de la forge ne l'ont pas.

    python3 tests.py              tous les tests (trois à quatre minutes)
    python3 tests.py dent         ceux dont le nom contient « dent »

Exemple complet, la petite dent du e de Roseau (29 novembre 2026). Le retour : « une petite imperfection dans la version
grosse, vers la fin ». La cause : le trait finissait à 334°, quatorze degrés après son délié, au milieu du repli de son
bord. La mesure : `dents.py` (trois coins dans 9 u, dont un demi-tour). Le contrôle : l'alerte DENT de `check.py` — elle
a trouvé le même défaut sur le 2 et le ?, que personne n'avait signalés. La correction : finir à 342°, partir juste
après le délié. La règle : guide 05, règle 34. Le test : `test_dent_trait_coupe_dans_son_repli` et
`test_dent_aucune_dans_les_bases`.
