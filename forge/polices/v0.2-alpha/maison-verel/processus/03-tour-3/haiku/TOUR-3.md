# Tour 3 — Valider — Maison Vérel

## 0. Vérification de ta lecture des codes de lettres

Ta lecture est juste. J'ai relu `verel_variantes_burin.png` colonne par colonne : chaque chiffre désigne la colonne (1 = forme par défaut en premier, 2 = la seconde).

| Code | Colonne | Forme sur la planche | Concordance |
|---|---|---|---|
| a1 | 1 (défaut) | deux étages | oui |
| g1 | 1 (défaut) | simple | oui |
| y2 | 2 | queue courbe | oui |
| 01 | 1 (défaut) | plein | oui |
| 72 | 2 | barré | oui |
| t2 | 2 | droit | oui |
| R2 | 2 | queue | oui |
| 42 | 2 | ouvert | oui |
| 12 | 2 | bec | oui |

Rien à corriger. La planche ne montre ni l, I ni le V ; le V est traité en signature (§ 2).

**Points de sa réponse à noter** : elle a écrit « A » en tête, sans question précise. Je le lis comme le choix de la direction A (délié qui disparaît), c'est-à-dire la version poussée, sur les courbes comme sur les pointes. C'est une lecture, pas une réponse explicite à la question 1 : je la signale à la personne. Les questions 2 (V) et 3 (fin des traits) restent sans réponse, et la question 4 n'a pas répondu sur les capitales.

## 1. Fiche DA complète

```
FICHE DA — Maison Vérel — Burin

0. Ses mots        : « précis, lumineux, retenu » ; à éviter : « clinquant, froid, rétro » ;
                     aimé : « les didones de mode et la gravure sur verre » ; détesté : « les scripts dorés,
                     l'Art déco trop géométrique, les polices faire-part de mariage » ;
                     le geste : « le burin sur cristal : un trait qui s'affine jusqu'à disparaître » ;
                     la lettre : « le V de Vérel : pointe basse très aiguë, délié gauche presque invisible,
                     plein droit épais ».
                     Réponses du tour 2 : « A » (direction, lue comme la version poussée) ;
                     lettres : a1 g1 y2 01 72 t2 R2 42 12.
1. Projet          : parfumerie parisienne fondée en 1927 ; flacons en cristal épais taillé à facettes,
                     bouchon en laiton ; peu de parfums, tous gravés à la main sur le verre ; jamais de logo imprimé. (donné)
2. Usage           : logo, gravure sur flacon, étiquettes, coffrets ; de 3 mm (gravé) à 2 m (enseigne).
                     → titrage pour le logo et la gravure ; petit corps pour les étiquettes et les coffrets.
                     Une seule police, deux graisses : pas deux styles. (donné, puis choisi)
3. Mots            : « Maison Vérel » ; « N° 5 » ; « 120 € » ; « Parfum & cristal ». (donné : N°, &, accents, chiffres)
4. Personnalité    : précis, lumineux, retenu. Curseurs : sobre↔expressif → sobre ; chaleureux↔technique → technique ;
                     classique↔contemporain → contemporain (didone de mode) ; géométrique↔fait main → fait main (burin) ;
                     calme↔énergique → calme ; léger↔massif → léger au régulier, massif seulement à la graisse forte ;
                     étroit↔large → normal. (déduit de ses mots)
5. Références      : didones de mode ; gravure sur verre ; burin sur cristal. aimé : ces trois-là.
                     détesté : scripts dorés, Art déco géométrique, faire-part. (donné)
6. DA retenue      : didone de mode gravée au burin — A · burin. (donné : « A » au tour 2 ; délié qui disparaît au tour 1)
                     Écartées : B · verre (fil visible, plus sûr en petit : repli si le 3 mm ne tient pas) ;
                     C · gravure (contraste doux du XVIIIᵉ, trop éloigné du burin sur cristal).
                     Idée forte : le délié qui tend vers zéro sur toutes les courbes et sur le V ; poussée jusqu'au bout,
                     comme demandé (A). (donné, lu depuis « A »)
7. Outil / base    : plume à contraste → base serif (faste.json) ; je m'en écarte par hair_k 0.0, stress 0.0,
                     xh 470, serif_k 0.05, ball_k 0.0 (bouts nets). (choisi, sur la direction retenue)
8. Signatures      : 1) le V : pointe basse aiguë qui descend légèrement sous la ligne, délié gauche qui disparaît,
                        plein droit épais — V (et A : même pointe) — (choisi : « pointe basse très aiguë » du tour 1 ;
                        écartée : pointe posée sur la ligne, plus sage, moins « burin »)
                     2) fin des traits : bouts pleins coupés net ; déliés qui finissent en pointe fine qui disparaît —
                        c e r t a — (choisi : « un trait qui s'affine jusqu'à disparaître » ; écartée : goutte,
                        boule, trop « rétro » ou trop doux)
                     3) le délié qui disparaît sur les courbes — o c e a — (donné : réponse « A » au tour 2)
9. Réglages        : largeur normale ; hauteur d'x 470 (titrage) ; contraste maximal (hair_k 0.0, stress 0.0) ;
                     graisses : 400 pour le petit corps, la plus grasse plafonnée selon `check.py --limite` ;
                     pas de pente. (choisi)
10. Formes choisies : a deux étages (a1) ; g simple (g1) ; y queue courbe (y2) ; 0 plein (01) ; 7 barré (72) ;
                     t droit (t2) ; R à queue (R2) ; 4 ouvert (42) ; 1 à bec (12). (donné : codes du tour 2)
                     Points : ronds (choisi : l'esquisse A les montre ronds, et ils tiennent le contraste ; écartée :
                     losanges, trop géométrique). Hors planche, à dessiner : pointe du V (signature 1).
11. Contraintes    : caractères : É È Ê, accents, N°, &, €, chiffres ; langue : français (donné) ;
                     chiffres alignés : oui pour les prix et N° (choisi : étiquettes et prix ont besoin d'aligner ;
                     à faire vérifier par la personne) ; italique : non (choisi : rien dit, et pas de pente en luxe calme).
12. À éviter       : clinquant (dorure, volutes, ornements) ; froid (géométrie sèche) ; rétro (Art déco, faire-part,
                     scripts) ; un délié qui se perd à 3 mm sans version de repli (B) ; un O et un E confondus.
13. Nom            : « Burin » (nom de travail ; ni le nom de la maison, ni une police existante,
                     `forge/polices/` ne contient que alpha-test et v0.1-alpha). (choisi, à valider)
```

## 2. Ce que j'ai choisi à sa place

**Le V (question 2, sans réponse).** Son mot du tour 1 : « pointe basse très aiguë ». J'ai pris « basse » au sens propre :
la pointe descend légèrement sous la ligne de base, comme la pointe d'un burin qui termine son trait. Le délié gauche
disparaît (« presque invisible » devient « invisible »), le plein droit reste épais. Alternative écartée : pointe posée
sur la ligne de base. Elle est plus sage et ne dit pas « burin ». Ce n'est pas un réglage : c'est une signature à dessiner
avec la forge, et elle ne figure pas sur la planche des variantes.

**La fin des traits (question 3, sans réponse).** Son mot : « un trait qui s'affine jusqu'à disparaître ». Le rendu que
j'en tire : les parties pleines finissent coupées net, comme un burin qui s'arrête ; les déliés finissent en pointe fine
qui disparaît. Alternatives écartées : la goutte et la boule (rétro, « faire-part »), la coupe nette sur les déliés (cela
ferait un trait qui s'arrête, pas un trait qui disparaît).

**Les capitales (question 4, sans réponse).** Je n'ai pas de réponse, donc je prends la didone de mode : O large et rond,
E et S étroits, espacement modéré. Alternative écartée : toutes les capitales de même largeur, plus géométrique, donc
proche de l'Art déco qu'elle déteste.

**Les points.** Ronds, comme sur l'esquisse A. Les losanges sont écartés (géométrie).

## 3. Esquisse retenue

Image : `images/verel_retenue.png`

Commande : `python3 nuancier.py out_cadrage/verel_retenue.png "Maison Vérel N° 0 7 4 1 y R g t" "burin=serif:hair_k=0.0,stress=0.0,xh=470,serif_k=0.05,ball_k=0.0,a=deux-etages,g=simple,y=queue-courbe,0=plein,7=barre,t=droit,R=queue,4=ouvert,1=bec"`
Résultat : une direction, à la graisse par défaut puis à la plus grasse, sans erreur.

Ce que l'image montre : les formes choisies se lisent bien (N°, 0 plein, 7 barré, 4 ouvert, 1 à bec, R à queue, y à queue courbe). En graisse 400, les déliés sont très fins : c'est le risque à 3 mm que je signale. La graisse forte garde le contraste sans se fermer. Le V n'est pas dans l'image : il reste à dessiner.

## 4. Résumé (8 lignes)

```
Maison Vérel — pour le logo, la gravure, les étiquettes et les coffrets, en titrage et petit corps.
DA : didone de mode gravée au burin (plutôt que le verre ou la gravure ancienne).
Outil : plume à contraste, base serif, réglages A (hair_k 0.0, hauteur d'x 470).
Signatures : le V à pointe basse aiguë ; bouts pleins coupés net, déliés qui disparaissent ; le délié qui disparaît sur les courbes.
Proportions : contraste maximal ; hauteur d'x 470 ; graisses 400 (petit corps) à la plus grasse selon check.py --limite.
Mots de test : Maison Vérel · N° 5 · 120 € · Parfum & cristal.
À éviter : clinquant, froid, rétro, et un délié qui se perd à 3 mm (repli : B · verre).
Je pars là-dessus ?
```

Points à valider par la personne : la lecture de « A » comme version poussée (question 1), le V sous la ligne, les capitales, les chiffres alignés, et le nom « Burin ».
