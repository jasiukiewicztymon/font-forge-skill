# CADRAGE — Maison Vérel

## Ce que j'ai compris
- Maison de parfumerie de luxe parisienne ; la police sert au logo, au packaging et aux titres de campagne en très grand.
- Usage = TITRAGE pur (grands corps, peu de texte courant) : on peut pousser le contraste, la finesse et le dessin des détails.
- Le nom contient un accent (É/é) : l'accent fait partie du logo, il doit être dessiné avec soin.
- Entrée C (brief court, plusieurs DA de « luxe » possibles) : une question par ambiguïté, avec images.
- Inconnues : la scène du luxe (gravure classique / mode contemporaine / manuscrit), l'idée forte, majuscules ou bas de casse.

## Images à montrer (dans images/)
- images/pistes.png
  (A didone, B garalde, C linéale fine, D calligraphie ; « Maison Vérel » en fin et en gras)
- images/lettres.png
  (formes de a, g, y, 0, 7, t, R, 4, 1 en didone ; pour la question 4)

## Questions (tour unique)
1. **Quelle allure de luxe ?** (image pistes.png)
   - A *Didone* (recommandé : le luxe parisien de la mode et du parfum, contraste extrême, empattements filiformes, gouttes rondes ; très marquant en grand ; coût : les fins traits disparaissent en petit, donc réservé au titrage).
   - B *Garalde gravée* : contraste doux, plus chaude, classique, plus discrète.
   - C *Linéale fine, grandes capitales* : moderne, épurée, style maison de mode actuelle ; moins « parfum à l'ancienne ».
   - D *Calligraphie à plume plate* : élégante, manuscrite, plus intime ; moins monumentale.
2. **L'idée forte qui se verra à trois mètres** (audacieuse en dernier) :
   - (recommandé) *Contraste extrême + fins traits quasi filiformes + gouttes rondes aux terminaisons* : le dessin d'un flacon fin et d'une goutte de parfum.
   - *Capitales très larges, aérées, espacement généreux* (sobre, très « maison »).
   - *Un détail-signature unique* (ex. un E et un R à jambe longue, un V pointu) pour reconnaître la marque au premier regard.
   - *Audacieux* : une lettre-logo exagérée (le V de Vérel taillé en pointe ou à fin trait en biais), au risque de s'éloigner de la sobriété.
3. **Majuscules ou bas de casse dans le logo ?**
   - (recommandé) *Les deux, mais soigner les capitales* (« MAISON VÉREL » en capitales larges aérées pour le logo, bas de casse élégant pour les titres de campagne).
   - *Capitales seulement* : on concentre tout le dessin dessus, plus rapide, plus fort pour un logo.
   - *Bas de casse seulement*.
4. **Les formes des lettres-clés** (image lettres.png) : a, g, y, 0, 7, t, R.
   - (recommandé) *a à deux étages, g à deux étages (œil et boucle), y à queue courbe, R à queue, chiffres 0 plein et 1 à drapeau* : le plus classique et le plus « parfumerie ».
   - *Variantes plus modernes* : a un étage, g simple, y queue droite, R jambe droite.
   - *À mixer* (dis lesquelles) ou *je ne sais pas* : je choisis avec la recommandation.
   Contraintes en une ligne : besoin de chiffres (volume « 50 ml », N°…) et de « & », « € » ? oui par défaut.

## Fiche DA provisoire (si les réponses suivent mes recommandations)
```
FICHE DA — Maison Vérel — nom provisoire : Flaconne (à confirmer)
1. Projet       : maison de parfumerie de luxe parisienne. (donné)
2. Usage        : logo, packaging, titres de campagne en très grand → titrage. (donné)
3. Mots         : « Maison Vérel » ; « MAISON VÉREL — Eau de Parfum » ; « 50 ml · N° 5 · 129 € ».
4. Personnalité : raffinée, précieuse, monumentale ; sobre, classique, calme, léger, plutôt large.
5. Références   : mode et parfumerie parisienne, didones de magazines de mode ; détesté : le « luxe » doré
                  à fioritures, le script de pacotille.
6. DA retenue   : didone parisienne. Écartées : garalde (trop discrète/livresque), linéale (trop mode générique),
                  calligraphie (moins monumentale en grand).
                  Idée forte : contraste extrême, fins traits filiformes, gouttes rondes aux terminaisons.
7. Outil / base : plume à contraste, axe vertical → base serif ; écart : empattements filiformes (pas raccordés),
                  gouttes rondes aux terminaisons de a c f j r y.
8. Signatures   : 1) empattements filiformes droits, sans congé — H I M N E F L T B D P R etc.
                  2) gouttes rondes aux terminaisons — a c f j r y G S e 3 5
                  3) capitales très larges et aérées, V et M à fins pleins nets — V M N E A R O Q C G D
                  4) accent aigu en fine goutte oblique, soigné — é É è È ê Ê
                  5) chiffres élégants à contraste extrême, 1 à drapeau — 0-9
9. Réglages     : largeur large ; hauteur d'x basse (≈460) ; contraste extrême (hair_k 0) ; graisses de fine à grasse,
                  grasse plafonnée au `check.py --limite` ; pas de pente.
10. Formes      : a deux étages ; g deux étages ; y queue courbe ; R à queue ; 0 plein ; 1 à drapeau.
11. Contraintes : & € N° ° ’ « » ; chiffres alignés oui (prix, volumes) ; français ; pas d'italique.
12. À éviter    : fins traits qui cassent en petit (rester titrage) ; ornements dorés ; accent qui touche le V ou le E.
13. Nom         : Flaconne (à valider ; sinon Gouttelette, Sillage fin).
```
