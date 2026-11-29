---
name: font-forge-qa
description: Contrôler, relire et corriger une police d'écriture faite avec la forge (skill font-forge) – lire une alerte de check.py ou de faire.py, trouver sa cause et son remède, passer l'épreuve en revue à l'œil avant de livrer, et transformer un défaut signalé (« ce e est bizarre », « les accents sont trop fins », « ça se touche en gras ») en correction, puis en règle et en contrôle automatique. Utilise ce skill dès qu'une police affiche une alerte, qu'une construction échoue, qu'on te demande si une police est prête, ou que quelqu'un critique une lettre, un accent, un espacement ou une graisse.
---

# Contrôler et corriger une police de la forge

Une police n'est finie que quand elle est **contrôlée et regardée**. Les contrôles attrapent ce qui se mesure ;
l'épreuve montre le reste. Ce skill sert aux deux, et à ce qu'un défaut trouvé une fois ne revienne plus.

## 1. La commande

```bash
python3 faire.py <nom>.json      # contrôles + identité + construction + épreuve + page ; finit par LIVRABLE ou non
python3 check.py <nom>.json      # les contrôles seuls ; --limite mesure la graisse maximale du dessin
```

Une alerte nomme tout ce qu'il faut : `⚠ TEST  glyphe  n×  ex. [graisse] message`. Regarde la lettre à cette graisse
avant de toucher au code : `python3 peek.py <nom>.json /tmp/x.png "k" 122 0.8 --raw` (122 = l'épaisseur du fût à cette
graisse, lue dans `"weights"`).

Corrige dans cet ordre : ce qui plante → STRUCTURE et FIDÉLITÉ → le dessin → l'espacement.

## 2. Chaque alerte, sa cause, son remède

| Alerte | Ce qu'elle dit | Cause habituelle | Remède |
|---|---|---|---|
| erreur Python | la recette ne se trace pas | variable utilisée avant sa définition, mauvais nombre d'arguments | lire la dernière ligne de l'erreur ; comparer à la recette d'une lettre voisine |
| STRUCTURE | les masters n'ont pas les mêmes points | un trait ou un point qui n'existe qu'à certaines graisses | la même recette partout ; aucune condition sur l'épaisseur |
| FIDÉLITÉ | une graisse intermédiaire n'est pas le dessin direct | `min`, `max`, `abs`, `round`, un seuil ; trop peu de masters | formule linéaire ; ajouter un master dans `weights` |
| BOUT CACHÉ | un bout déclaré caché sort de l'encre | le trait part du bord de l'autre au lieu de son axe | partir de l'axe ; couper le long du bord de l'autre trait |
| POINTE | le bord d'une courbe se replie | virage plus serré que la plume en gras | rayon qui grandit avec la graisse |
| MORCEAUX | un morceau se décolle, un trou apparaît ou se bouche selon la graisse | recouvrement trop court en maigre, contre-forme trop petite en gras | allonger le recouvrement ; faire bouger la géométrie avec la graisse |
| CONTRE-FORME | trou ou ouverture trop petits | gras trop gras pour ce dessin, lettre trop étroite | baisser le gras (`--limite`), élargir la lettre avec la graisse |
| REPÈRE | haut ou bas d'une lettre hors de son repère | bout coupé en biais ou ventre de courbe calculés de tête | tracer, mesurer, retracer (`g.cale`) |
| ÉPAISSEUR, PLUME, CONTRASTE | l'anneau du o n'a pas l'épaisseur attendue | panse faite d'un squelette décalé | donner la largeur aux quatre points cardinaux |
| ÉQUILIBRE | une ronde penche | sommet et point bas pas sur le même axe | recentrer le nœud du haut ou du bas |
| BLANCS | blancs jumeaux inégaux (M W m w), jambes du M rentrantes | pointe au centre de la lettre | pointe centrée entre les bords intérieurs |
| GOUTTE | goutte pas tangente à sa courbe | centre posé sur la coupe du bout | centre sur la perpendiculaire au bord |
| TRAIT | trait droit inégal, pointe, cheveu, ondulation, fin de courbe hors de son arc | largeur ou direction écrites à la main | largeur constante ; direction calculée (`sur_arc`, `ouvert`) |
| PINCEAU | un trait plus large que l'outil | pied ou point gonflé | plafonner à la largeur du fût |
| FÛT | le fût de p ou q s'effile | fût en aiguille | le même fût que b et d |
| CONTACT | deux lettres se touchent | accent large, crochet, bras du f | `"kern_open": true`, monter `kern_floor`, réduire l'accent |
| APPROCHE | le blanc entre deux fûts grandit avec la graisse | approche qui suit l'épaisseur | `"sb_stem": [maigre, gras]` avec gras plus petit |
| RÉFÉRENCE | une lettre n'a pas la structure de la police de référence | recette reprise d'un autre style | refaire depuis la fiche (`analyse.py`), ou déclarer l'écart voulu |
| IDENTITÉ | la police est presque la base renommée | réglages seuls, signatures non dessinées | dessiner les signatures dans `<nom>_recettes.py` |

Le détail et les exemples sont dans `guides/06-controles.md` de la forge.

**Ne fais jamais taire un contrôle** (seuil relevé, test retiré, glyphe exclu) pour obtenir LIVRABLE : la personne
verra le défaut sur la police, et le contrôle ne protégera plus les polices suivantes. Trois essais sans progrès :
reviens à la recette de la base pour cette lettre, puis applique la signature autrement. Une alerte qui reste se
déclare dans le compte rendu.

## 3. La revue à l'œil (obligatoire avant de livrer)

Ouvre `out_<nom>/epreuve.png` et regarde-la en entier, puis quelques lettres en grand aux graisses extrêmes :

- **Le gris.** À distance, la ligne est-elle d'un gris égal, ou une lettre fait-elle tache ?
- **Le rythme.** Les blancs entre lettres sont-ils réguliers ? Le gras est-il plus serré que le maigre ?
- **Les familles.** n h m u ; o c e ; b d p q ; v w y ; les chiffres. Ont-elles l'air de familles ?
- **Les signatures.** Visibles ? Appliquées partout où elles devraient, en haut comme en bas ?
- **Les fins de traits.** Aucune pointe, aucun cheveu, aucune ondulation, la même fin partout.
- **Les extrêmes.** Le maigre tient-il ? Le gras se bouche-t-il (a e s g 8 B) ?
- **Accents et ponctuation.** À la graisse du texte ? Le point aussi large que le fût ? Rien ne touche ?

Les règles qui servent de mesure sont dans le skill font-forge-drawing-rules.

## 4. Quand quelqu'un signale un défaut

1. **Nommer la cause en termes de dessin**, lettre en grand sous les yeux : « la fin du trait est écrite à 72° alors
   que la corde est à 27° », pas « la courbe est moche ». Si tu ne vois pas le défaut, demande où regarder.
2. **Corriger la cause pour toute la famille** : si le e l'a, c, s, r, 3, 5 l'ont sans doute. Corrige la fonction
   commune.
3. **En faire une règle et un contrôle** : une phrase avec son pourquoi dans le README de la forge et dans
   `guides/05-regles-de-dessin.md`, puis une mesure dans `check.py` (ou dans `gestes._regles_du_trait` pour la forme
   d'un trait) qui lèvera une alerte la prochaine fois. Vérifie qu'elle attrape l'ancien défaut et ne lève rien sur
   les autres styles de la forge. Voir `guides/09-retour-regle-controle.md`.
4. **Ne pas sur-corriger.** Si la correction rend la police plus fade, c'est un nouveau défaut : propose 2 à 4 pistes
   sur quelques lettres et laisse choisir.
5. **Montrer avant / après** sur les mêmes mots, aux mêmes graisses, et dire ce qui reste à juger.

## 5. Dire où on en est, sans arrondir

- « Terminé » veut dire : `faire.py` a affiché LIVRABLE et l'épreuve a été regardée en entier.
- Sinon, dis exactement ce qui reste : les alertes, les lettres que tu trouves faibles, ce que tu n'as pas vérifié.
- Un doute nommé vaut mieux qu'un défaut découvert par la personne qui reçoit la police.
