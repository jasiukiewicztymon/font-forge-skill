# Tour 2 — Traduire et préciser — Maison Vérel

## 1. Ce que j'ai compris

Tes mots, cités, et ce qu'ils veulent dire pour le dessin :

- « un flacon en cristal épais, taillé à facettes, bouchon en laiton » → une police pour du verre : contraste fort possible, rien de flou, des bouts nets.
- « peu de parfums, tous gravés à la main sur le verre, jamais de logo imprimé » → les lettres sont des **traits gravés**, pas des lettres imprimées : pas de pochoir, pas de décor, des coupes franches.
- « le burin sur cristal : un trait qui s'affine jusqu'à disparaître » → le délié (trait fin) tend vers zéro ; c'est l'idée forte, à pousser ou à retenir.
- « précis, lumineux, retenu » → des contreformes ouvertes, une hauteur d'x confortable, pas de graisse excessive, pas d'ornement.
- « ni clinquant, ni froid, ni rétro » → pas de dorure, pas de volutes, pas de géométrie Art déco, et un dessin qui reste moderne (les didones de mode, pas celles de 1900).
- « le V de Vérel : pointe basse très aiguë, délié gauche presque invisible, plein droit épais » → le V est la signature à dessiner en premier.

**Une tension à trancher** : tu veux un délié qui disparaît, et une police lisible de 3 mm (gravé) à 2 m (enseigne). À 3 mm, un fil presque nul ne se voit plus. La version poussée (A) est la plus fidèle au burin ; la version prudente (B) garde un fil lisible en petit. C'est la question 1.

## 2. Trois esquisses sur mesure, tirées de tes mots

Image : `images/verel_pistes.png`

Chaque esquisse part de la base serif (didone et garalde du luxe, réglages sur mesure, pas les presets tels quels).

- **A · burin** (`hair_k` 0.0, `stress` 0.0, hauteur d'x 470, empattements fins, bouts nets). Le contraste le plus fort : le délié tend vers zéro comme dans ta description. Lumineux et précis. Ce qui se dessinera ensuite : le V à pointe basse aiguë et délié qui disparaît, des fûts pleins, des bouts coupés net (pas de boules).
- **B · verre** (`hair_k` 0.05, `stress` 4.0, hauteur d'x 500, empattements un peu plus marqués). Le délié reste un fil visible, plus sûr en petit. Ce qui se dessinera ensuite : un V à pointe aiguë qui garde un délié fin mais présent ; une hauteur d'x plus haute pour le texte.
- **C · gravure** (`hair_k` 0.1, `stress` 10.0, hauteur d'x 490). Le contraste doux de la gravure du XVIIIᵉ. Je la garde en comparaison, pas comme piste : elle est plus proche de « gravure ancienne » que de ton « burin sur cristal ». Ce qui se dessinera ensuite : empattements raccordés, têtes taillées en biais.

Je recommande **A**, avec **B** comme solution de repli si la lisibilité à 3 mm pose problème.

Planche des formes à variantes (sur la direction A) : `images/verel_variantes_burin.png`

Le V n'est pas sur cette planche : sa pointe basse aiguë est une signature à dessiner, pas un choix de variante.

## 3. Quatre questions précises

**Question 1 — l'idée forte, et jusqu'où la pousser.** Sur `verel_pistes.png`, compare la ligne A (délié qui disparaît) et la ligne B (un fil visible). Dans ton dessin du burin, le trait fin disparaît-il tout à fait sur les courbes (o, c, e, la panse du a), ou seulement sur les pointes (V, A, M) ? À trois mètres comme à 3 mm, lequel veux-tu garder ? Exemples de réponses : « A partout, quitte à perdre du fin en petit » · « B, mais le V seul à délié qui disparaît » · « entre les deux, un fil par courbe ». Ou décris ce que tu vois.

**Question 2 — le V.** Sur `verel_pistes.png`, regarde le V de « Vérel » dans les trois lignes. Sa pointe s'arrête-t-elle sur la ligne de base, ou descend-elle en pointe aiguë sous la ligne, comme une plume qui passe sous la ligne ? Et son délié gauche : il disparaît tout à fait, ou il reste comme un fil à peine visible ? Exemples de réponses : « pointe qui descend sous la ligne, délié qui disparaît » · « pointe sur la ligne, délié fin visible » · « une autre forme ». Ou décris ce que tu vois.

**Question 3 — la fin des traits.** Regarde les bouts des lettres sur la ligne A de `verel_pistes.png` : le c, le e, le r et le t de « Maison » et « Vérel ». Ils sont coupés net comme un burin qui s'arrête, en goutte, en pointe, ou en boule ? Exemples de réponses : « coupés net, sans goutte » · « une petite goutte fine » · « pointe aiguë sur le e et le r seulement ». Ou décris ce que tu vois.

**Question 4 — les formes à variantes.** Sur `verel_variantes_burin.png`, choisis une forme pour chaque lettre : le a à deux étages (à gauche) ou à un étage (à droite) ; le g simple ou à deux étages ; le 0 plein, barré, ou pointé ; le R à jambe droite ou à queue ; le 1 à drapeau ou à bec. Dis-moi aussi si tes capitales sont toutes de la même largeur, ou si le O est plus large que le E et le S. Exemples de réponses : « a à deux étages, g simple, 0 plein, R à jambe droite » · « je préfère le 0 barré pour les prix » · « une forme qui n'est pas sur la planche ». Ou décris ce que tu vois.

## 4. Fiche DA — brouillon

```
FICHE DA — Maison Vérel — <nom de la police : à valider, voir rubrique 13>

0. Ses mots        : « précis, lumineux, retenu » ; à éviter : « clinquant, froid, rétro » ;
                     aimé : « les didones de mode et la gravure sur verre » ; détesté : « les scripts dorés,
                     l'Art déco trop géométrique, les polices faire-part de mariage » ;
                     le geste : « le burin sur cristal : un trait qui s'affine jusqu'à disparaître » ;
                     la lettre : « le V de Vérel : pointe basse très aiguë, délié gauche presque invisible,
                     plein droit épais ».
1. Projet          : parfumerie parisienne fondée en 1927, flacons en cristal taillé, gravés à la main, sans logo imprimé. (donné)
2. Usage           : logo, gravure sur flacon, étiquettes, coffrets ; de 3 mm (gravé) à 2 m (enseigne) → les deux
                     (logo et gravure = titrage ; étiquettes et coffrets = petit corps). À trancher : deux styles ? (manque)
3. Mots            : « Maison Vérel » ; un titre type « Maison Vérel » ; une ligne de prix « N° 5 · 120 € » (déduit : N°, €, &)
4. Personnalité    : précis, lumineux, retenu. Curseurs : sobre↔expressif → sobre ; chaleureux↔technique → technique ;
                     classique↔contemporain → contemporain (didone de mode) ; géométrique↔fait main → fait main (burin) ;
                     calme↔énergique → calme ; léger↔massif → léger ; étroit↔large → normal. (déduit de « précis, lumineux, retenu »)
5. Références      : didones de mode ; gravure sur verre. aimé : ces deux-là. détesté : scripts dorés, Art déco géométrique, faire-part. (donné)
6. DA retenue      : didone de mode, gravée au burin — A · burin (choisi, à valider).
                     Écartées : B · verre (plus sûr en petit, à garder en repli) ; C · gravure (trop XVIIIᵉ). (choisi)
                     Idée forte : le délié qui tend vers zéro, sur les courbes (et le V) — jusqu'où : question 1.
7. Outil / base    : plume à contraste → base serif (faste.json) ; je m'en écarte par hair_k 0.0, stress 0.0, xh 470. (choisi)
8. Signatures      : 1) le V : pointe basse aiguë, délié gauche qui disparaît, plein droit épais — V (et A, M : à confirmer)
                     2) bouts coupés net, sans boule ni goutte — c e r t (question 3)
                     3) le délié qui s'affine jusqu'à disparaître sur les courbes — o c e a (question 1)
                     (3 signatures ; à confirmer par les réponses 1 à 3)
9. Réglages        : largeur normale ; hauteur d'x 470 (A) ou 500 (B, repli) ; contraste maximal (hair_k 0.0) ;
                     graisses : une plage fine à régulière, la plus grasse selon `check.py --limite` ; pas de pente.
10. Formes choisies : à confirmer par la question 4 (planche `verel_variantes_burin.png`) ; points ronds ou carrés à demander (manque) ;
                     hors planche, à dessiner : pointe du V sous la ligne (signature 1).
11. Contraintes    : caractères : É, è, ê, accents, N°, &, €, chiffres ; chiffres alignés : à demander (manque) ; langue : français ; italique : non dit (manque).
12. À éviter       : clinquant (dorure, volutes) ; froid (géométrie sèche) ; rétro (Art déco, faire-part, scripts) ; délié qui se perd à 3 mm sans version de repli.
13. Nom            : « Burin » en nom de travail (ni le nom de la maison, ni une police existante) — à valider avec toi.
```

## Résumé à montrer avant de dessiner (8 lignes, à valider au tour 3)

```
Maison Vérel — pour le logo, la gravure, les étiquettes et les coffrets, en titrage et petit corps.
DA : didone de mode gravée au burin (plutôt que le verre ou la gravure ancienne).
Outil : plume à contraste, base serif, réglages A.
Signatures : le V à pointe aiguë ; des bouts coupés net ; un délié qui disparaît sur les courbes.
Proportions : hair_k 0.0, stress 0.0, hauteur d'x 470 ; graisses à définir.
Mots de test : Maison Vérel · N° 5 · 120 € · Parfum & cristal.
À éviter : clinquant, froid, rétro, et un délié qui se perd à 3 mm.
Je pars là-dessus ?
```
