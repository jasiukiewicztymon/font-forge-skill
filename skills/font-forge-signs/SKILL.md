---
name: font-forge-signs
description: Placer les signes et la ponctuation d'une police sur l'axe vertical – + − × ÷ = ± < > : ; - – — _ « » “ ” ( ) [ ] / | * ° · • → ~ ^ – par rapport aux repères (base, hauteur d'x, axe des chiffres, capitale) : ce qui n'a qu'une pratique admise, ce qui en a plusieurs, et la question à poser à la personne dans ce cas, avec une image par option. Utilise ce skill dès qu'on dessine, mesure ou critique la hauteur d'un signe ou d'une ponctuation (« le - est trop haut », « le point du ; devrait être plus bas », « où placer le + ? »), au cadrage d'une police qui a des signes, et avant de livrer une police de la forge (skill font-forge).
---

# La hauteur des signes

Un signe se place par rapport à quelques repères. Pour certains, une seule pratique est admise : on l'applique. Pour
d'autres, plusieurs pratiques coexistent dans des polices sérieuses, et le bon choix dépend de l'usage de la police.
Dans ce cas, **on ne décide pas seul** : on montre les options dans leurs contextes et on demande à la personne, **à
chaque police**. C'est sa demande, après les retouches de Calque : « faudrait faire de recherche, créer un skill sur
les différentes possibilitées et les places selons les règles existant, et si plusieur possibilitées existent
demander à l'utilisateur ses préférences à chaque fois ».

Ce skill vient d'une recherche documentaire et de mesures sur une quarantaine de polices. Les sources, les mesures
complètes et leurs limites sont dans `sources.md`, à côté de ce fichier.

## 1. Les repères

| Repère | Notation | Ce qui s'y aligne d'habitude |
|---|---|---|
| ligne de base | 0 | . , … le point bas de : ; |
| milieu des minuscules | x/2 | le trait d'union (un peu au-dessus), « », le point médian |
| hauteur d'x | x | le haut du point supérieur de : ; |
| axe des chiffres | F/2 (≈ H/2) | les signes mathématiques, selon la police |
| capitale | H | le haut de ! ? # % & @, des guillemets anglais (ou à A), du ° |
| ascendante, descendante | A, D | les parenthèses, crochets, la barre `|` |

**Mesurer, toujours, plutôt que deviner :**

```
python3 hauteurs.py out_<nom>/<Police>.ttf --png=out_<nom>/hauteurs.png          # la mesure et la planche
python3 hauteurs.py /usr/share/fonts/opentype/inter/Inter-Regular.otf             # une police de référence
```

La mesure donne, pour chaque signe, son bas, son haut, son centre en part de x et de H, et le repère le plus proche.
Elle lit aussi les formes capitales (`case`) et les variantes contextuelles (`calt`). La planche compose les contextes
qui décident (`a-b A-B 1-2`, `2+2=4 x+y A+B`, `a:b 10:30`, `(abc) (ABC)`, `« abc » « ABC »`, `a→b A→B`…), avec les
repères tracés : un signe se juge entre ses voisins, jamais seul.

## 2. La démarche, à chaque police

1. **Mesure** la police construite (`hauteurs.py`) et regarde la planche en grand.
2. **Applique sans demander** ce qui n'a qu'une pratique (§ 3). Un écart à ces règles est un défaut, sauf si la
   personne l'a voulu.
3. **Pour chaque famille à plusieurs pratiques (§ 4) que la police contient**, regarde si le cahier des charges ou la
   personne a déjà tranché.
   - Si oui : applique, et cite ses mots dans la charte. Ne redemande pas ce qui est dit.
   - Sinon : pose la question. Une image par option, faite avec `hauteurs.py --viser` sur la police elle-même. Les
     options sont tirées des pratiques réelles du § 4, dans les contextes qui décident. Donne ta recommandation et sa
     raison, tirée de l'usage (« des horaires partout : je propose le deux-points relevé entre chiffres »).
   - Regroupe les questions dans une seule page (`questionnaire.py --artefact`, skill generate-font). Ne demande que
     les familles présentes dans le jeu de caractères.
4. **Écris les réponses dans la charte** (fiche DA, rubrique 8 bis, ligne « hauteurs des signes »). Un groupe
   partage un axe (règle 42) : on ne bouge pas le + sans le −, le = et le ×.
5. **Corrige dans la recette, pas dans la copie.** `--viser` sert à montrer, pas à livrer. Reconstruis, mesure de
   nouveau, regarde la planche.
6. **Si la personne choisit une place hors des pratiques observées**, dis-le une fois, avec les mesures, puis fais ce
   qu'elle a choisi. Calque en est un exemple : le point haut de « : » juste au-dessus du milieu des minuscules,
   alors que toutes les polices mesurées le posent à la hauteur d'x.

**Montrer une option sans la dessiner** : `--viser` déplace un groupe de signes vers un repère, sur une copie de la
police. Plusieurs consignes se séparent par « ; ».

```
python3 hauteurs.py out_<nom>/<Police>.ttf --viser="+−=×÷±<>≤≥≈≠~@x/2" --lignes="2+2=4 x+y A+B a<b" --png=out_<nom>/q-axe-b.png
python3 hauteurs.py out_<nom>/<Police>.ttf --viser=":;^x" --lignes="a:b A:B 10:30 a;b" --png=out_<nom>/q-points-a.png
```

`GROUPE@REPÈRE` centre le groupe sur le repère ; `GROUPE^REPÈRE` y pose son haut ; `GROUPE_REPÈRE` y pose son bas.
Le repère est `base`, `x/2`, `x`, `cap/2`, `chiffres/2`, `cap`, ou un nombre d'unités. Pour « : » et « ; », seul le
point haut bouge.

## 3. Ce qui n'a qu'une pratique : applique sans demander

1. **Un seul axe** pour + − × ÷ = ± ≈ ≠ (et < > ≤ ≥, ~ s'il est un opérateur). Le − a le centre, la graisse et la
   longueur du + et des barres du = (Microsoft, Society of Fonts, et 18 polices mesurées sur 20).
2. **Les signes mathématiques restent droits**, même dans une oblique ou une italique.
3. **Un signe composé reprend ses signes** (règle 42 ter) : le + de ± est le +, ≤ ≥ reprennent < >.
4. **. , …** et le point bas de **: ;** sont sur la ligne de base ; la virgule descend dessous. « : » et « ; » ont le
   même point haut.
5. **- – —** sont à la même hauteur (19 polices sur 20). La forge les mettait jusqu'ici sur deux hauteurs (§ 4.2) :
   c'est une question à poser, pas un défaut à garder.
6. **! ?** ont leur haut à la capitale ; **¡ ¿** ont leur haut à la hauteur d'x et ne descendent pas sous D.
7. **( [ {** partagent leur étendue ; **« »** et **‹ ›** partagent leur centre, sur la hauteur d'x (centre à 49–56 %
   de x) ; **“ ” ‘ ’** sont alignés entre eux.
8. **° est au haut des chiffres** ; **$ €** sont sur la hauteur des chiffres et prennent leur chasse.
9. **_ est entièrement sous la ligne de base**, et distinct du trait d'union.
10. **Une forme capitale (`case`) ne fait que remonter un signe**, de 5 à 12 % de H en général. Elle ne change pas
    son dessin.

## 4. Les familles à plusieurs pratiques : les options, et la question

Les valeurs sont des observations sur des polices réelles (Regular), pas des normes. H = capitale, x = hauteur d'x.

### 4.1 L'axe des signes mathématiques (+ − × ÷ = ± < > ≤ ≥ ≈ ≠)

| Option | Où | Exemples | Pour |
|---|---|---|---|
| a | centre des chiffres, 47–52 % H | Source Sans, Noto, Open Sans, Montserrat, Liberation Sans | tableaux, prix, interfaces |
| b | un peu sous, 42–46 % H (la recommandation de Microsoft) | IBM Plex, DejaVu, Roboto, Ubuntu, JetBrains Mono | interface et code |
| c | axe bas, 32–39 % H (52–58 % x), proche des minuscules | Inter, Helvetica, Times, Palatino, polices MATH | formules à variables en minuscules, chiffres elzéviriens |

Les deux pratiques ont leurs défenseurs. FontLab note que ces signes « étaient autrefois centrés sur la hauteur d'x »
et qu'on les remonte. Sur TypeDrawers, au contraire, on les aligne sur les minuscules. Inter combine les deux : axe bas
par défaut, et des formes relevées vers 49 % H devant capitales et chiffres (`calt`).

**Question** : « Les signes + − = < > vivront surtout avec quoi ? (a) des chiffres et des capitales : sur l'axe des
chiffres ; (b) de l'interface ou du code : un peu sous cet axe ; (c) du texte et des formules en minuscules : plus
bas, près du milieu des minuscules ; (d) les deux : bas par défaut, relevés entre chiffres et capitales. »

La forge, par défaut : (a), `axe = 0.5*CAP` dans les recettes des bases. Sauf la base `serif-texte`, faite pour le
texte courant : (b), 0,44 de la capitale, avec les trois tirets à 0,53 x (4.2 a) — un choix fait sans personne pour
répondre, à reposer pour chaque police tirée de cette base. La base `modulaire` centre ses signes sur le rang du milieu
des capitales.

### 4.2 Les tirets (- – —)

- **Trait d'union** : un peu au-dessus du milieu des minuscules (48–60 % x, médiane vers 53 %). Il est dessiné pour
  les minuscules : entre capitales ou dans un numéro de téléphone, il paraît bas.
- **Demi-cadratin et cadratin** : à la hauteur du trait d'union dans presque toutes les polices. Exception : Roboto,
  qui les met sur l'axe des chiffres. La forge les mettait sur l'axe des chiffres et ne descendait le trait d'union
  qu'après une minuscule (`hyphen.bdc`, par `calt`).

| Option | Ce qu'on fait |
|---|---|
| a | un seul trait d'union, vers 53 % x ; – — à la même hauteur |
| b | idem, plus des formes relevées pour les capitales, à la demande (`case` : `hyphen.case`, `endash.case`, `emdash.case`) |
| c | idem, relevées automatiquement entre capitales et entre chiffres (`calt`, à la manière d'Inter ; débattu) |
| d | police de code : trait d'union au niveau du − |

**Question** : « Les capitales et les numéros (« A-B », « 07–22 », « 1-2 ») seront-ils fréquents ? (a) non : une
seule hauteur ; (b) oui : une forme relevée que tu actives (`case`) ; (c) oui, partout : relevée toute seule entre
capitales et chiffres. »

Dans la forge, `case` s'écrit avec `FONCTIONS` dans les recettes. Le relevé automatique passe par `APRES` (la lettre
d'avant), comme `hyphen.bdc`.

### 4.3 Le deux-points et le point-virgule

Standard partout : le point bas sur la base, le haut du point supérieur à la hauteur d'x (92–103 % x).

| Option | Ce qu'on fait | Exemples |
|---|---|---|
| a | forme standard seulement | Source, Plex, Noto, Roboto, Open Sans, Lato, Montserrat |
| b | deux-points relevé entre deux chiffres (« 07:00 »), automatique (`calt`), centré vers F/2 | SF (Apple), Inter, JetBrains Mono, Fira Code |
| c | b, plus une forme relevée entre capitales (`case`) | Inter |

John Hudson s'oppose à la forme relevée : pour lui, le deux-points est un signe de la ligne de base, même entre
capitales.

**Question** : « La police affichera-t-elle des heures (« 07:00 », « 10:30 ») ? (a) non ; (b) oui : un deux-points
relevé entre chiffres ; (c) oui, et entre capitales aussi. »

### 4.4 Le point médian et la puce (· •)

| Option | Où | Exemples | Pour |
|---|---|---|---|
| a | au niveau du trait d'union, 51–53 % x | Montserrat, Liberation Sans, EB Garamond | entre minuscules : écriture inclusive, catalan (l·l) |
| b | plus haut, vers 2/3 de x | Source Sans, Noto, Open Sans | séparateur d'interface |

Pour la puce •, deux pratiques : vers x/2 (Inter, Source Sans) ou vers H/2 (Noto, Roboto). Une forme `case` la
remonte souvent.

**Question** : « Le point médian servira à quoi ? (a) entre des minuscules (inclusif, catalan) : à la hauteur du
trait d'union ; (b) comme séparateur (« wght 300–700 · 7/7 tests ») : un peu plus haut. »

### 4.5 Parenthèses, crochets, barres

- **Parenthèses** : (a) courtes, de H à environ 2/3 de D (Noto, Open Sans) ; (b) pleine hauteur, de A à D (Ubuntu,
  Montserrat). Dans les deux cas, une forme `case` relevée de 5 à 11 % H est possible pour les capitales.
- **Barre oblique** : (a) posée sur la ligne de base (Noto, Open Sans) ; (b) descendante (IBM Plex, Source Sans,
  Ubuntu). La barre inverse suit.
- **Barre `|`** : en général de A à D.

**Question** : « Les parenthèses : (a) courtes ; (b) pleine hauteur ; (c) avec des formes relevées pour (ABC) ? Et la
barre oblique : (a) sur la ligne ; (b) qui descend ? »

### 4.6 Les guillemets anglais et l'apostrophe (“ ” ‘ ’ " ')

Le haut est soit sur la capitale (Inter, Noto, Open Sans, DejaVu), soit sur l'ascendante (Source, IBM Plex,
Montserrat, Roboto). Si A ≈ H, la question disparaît. Le guillemet droit sert aussi de prime (5′ 30″) : il va avec
les chiffres.

**Question**, seulement si A et H diffèrent nettement : « Le haut des guillemets anglais : (a) sur la capitale ; (b)
sur l'ascendante ? »

### 4.7 L'astérisque

| Option | Où | Pour |
|---|---|---|
| a | haut, comme un appel de note (centre à 70–90 % H) | le texte |
| b | centré comme un opérateur (≈ 50 % H) | le code (JetBrains, Fira Code) |
| c | haut, avec une forme centrée à la demande | les deux |

**Question** : « L'astérisque : (a) appel de note ; (b) opérateur centré ; (c) les deux ? »

### 4.8 Les flèches (← → ↑ ↓)

Aucune règle publiée pour le texte ; trois pratiques observées :

| Option | Où | Exemples | Pour |
|---|---|---|---|
| a | sur l'axe des signes mathématiques | DejaVu, JetBrains Mono | maths, code |
| b | à la hauteur du trait d'union, avec une forme relevée (`case`) | Source Sans, Montserrat, Inter | texte (« Paris → Lyon ») |
| c | au centre des capitales | IBM Plex | boutons, signalétique en capitales |

↑ et ↓ partagent le centre de →.

**Question** : « Les flèches serviront où ? (a) en texte, entre des mots ; (b) en interface ou en signalétique, près
des capitales ; (c) comme opérateur. »

### 4.9 Le tilde et le circonflexe ASCII (~ ^)

Le ~ est le plus souvent un opérateur, sur l'axe des signes ; certaines polices le relèvent (EB Garamond, Gentium).
Le ^ est le plus souvent haut, près de H ; certaines le centrent comme un opérateur (Source Serif, Montserrat).

**Question**, seulement si la police vise le code : « ~ et ^ : (a) comme des opérateurs, sur l'axe ; (b) ~ sur l'axe
et ^ en haut. »

### 4.10 Une police de code (`"chasse_fixe": true`)

L'option choisit d'elle-même les pratiques du code, et le dit : trait d'union au niveau du moins, sans forme basse
après une minuscule (4.2 d — « x-1 » est une soustraction) ; astérisque centré sur l'axe, comme un opérateur
(4.7 b) ; `~` sur l'axe et `^` en haut, sa pointe sur la capitale (4.9 b) ; `< >` sur l'axe des signes ; `| [ {` à
l'étendue des parenthèses ; `_` sous la ligne. Une police de code se lit avec ces signes-là : on ne pose la question
que si la personne veut une autre pratique (un astérisque d'appel de note pour une police de terminal qui sert
aussi au texte). Pas encore de deux-points relevé entre chiffres (4.3 b) ni de forme `case` dans l'option.

## 5. Les pièges

- **Juger un signe seul.** Un trait d'union juste entre minuscules paraît bas entre capitales. Regarde toujours la
  planche des contextes.
- **Bouger un signe sans son groupe.** Le − avec le +, le ; avec le :, ‹ › avec « », – — avec - (§ 3).
- **Une forme `calt` qui surprend.** Un relevé automatique change le texte sans que la personne le demande : il se
  propose (§ 4.2, 4.3) et se dit en livrant. Une forme `case` ne s'active que si on la demande.
- **Laisser `--viser` dans la police livrée.** C'est un aperçu : la correction se fait dans la recette.
- **Redemander ce qui est tranché.** Ce que le cahier des charges ou la personne a dit s'applique et se cite.

## 6. Un exemple : Calque (forge/polices/v0.3-alpha/la-forge/)

Après la première livraison, la personne a placé elle-même deux familles :
- « le - devrait être aligné sur le répère du milieu » : le trait d'union est centré sur x/2, c'est l'option 4.2 a ;
- « les point du haut de ; et : devrait être placé juste au dessus de ce repère » : le bas du point haut est à 277 u.
  C'est hors des pratiques observées (le haut du point est à la hauteur d'x partout ailleurs) : on l'a dit, puis fait.

Le reste (l'axe des signes, – —, les flèches, le point médian) est resté au réglage de la forge, sans question. Cela a
laissé – — sur l'axe des chiffres, au-dessus du trait d'union, ce qui contredit le § 3.5. C'est ce manque qui a fait
naître ce skill.

Les six questions ont ensuite été posées, une image par option (`processus/04-hauteurs/`). Les réponses : l'axe des
signes mathématiques près des minuscules (4.1 c, à 0,55 x), les trois tirets au milieu des minuscules (4.2 a), le
reste comme avant. Conséquence à dire : centrés plus bas, ± et ≤ ≥ ont dû être réduits pour ne pas passer sous la
ligne de base en gras. L'autre solution admise (règle 42 ter) était de les laisser à leur taille, posés sur la ligne
de base, un peu au-dessus de l'axe.
