# verdiercam.fr — le site de VerdierCAM

Site statique de VerdierCAM, la CAO/FAO de la défonceuse de l'Atelier du Verdier.
Engendré par un script Python, servi par GitHub Pages sur **<https://verdiercam.fr>**.

```bash
python3 site/generer.py        # régénère site/public/
python3 site/publier.py        # régénère, puis force-push sur gh-pages
python3 site/chemins.py        # dit ce qui manque, d'un coup
```

`site/public/` est reconstruit à chaque passage et n'est pas versionné.

## Rien n'est recopié à la main

| ce qui est affiché | lu à la génération dans |
|---|---|
| la version | `CMakeLists.txt` de `logiciels/verdiercam-imgui` |
| les familles d'opérations, leur nom, leur phrase | `src/cam/Operation.h` (`FamilyLabel`, `FamilyTip`, `FamilyIsImplemented`) |
| les captures et les clips | `realisations/presentation-verdiercam` (`captures/`, `clips/`) |
| le logo | `ressources/logo-verdiercam.svg` |
| la durée de l'essai | `src/scene/Licence.h` (`kJoursEssai`) |
| les numéros de version de la page Nouveautés | l'historique git du logiciel, jour par jour (le texte, lui, est écrit dans `site/nouveautes.json`) |
| le tracé de l'accueil (parcours de fraise, puis la pièce) | le G-code d'une pièce du catalogue (`TRACE_PIECE` dans `site/chemins.py`), exporté par le vrai logiciel : `outils/exporter-trace.sh`, dessiné par `site/trace_piece.py` |
| le mode d'emploi, sous `/mode-emploi/` | `realisations/manuel-verdiercam/sortie/web`, fabriqué là-bas par `python3 fabriquer.py --web` (sans le laser) |

Une famille d'opérations nouvelle que `GROUPES` ne range nulle part, une capture citée
par la page et que rien ne publie, une marque `{{…}}` restée vide : la génération
**s'arrête**. Rien d'à moitié engendré ne part en ligne.

**Les captures ne sont pas dans ce dépôt.** Elles se refont dans la présentation, en
rejouant des scénarios dans le vrai logiciel :

```bash
cd ~/Projets/realisations/presentation-verdiercam
VCAM_BIN=<binaire> VCAM_WCS_INI=<repere.ini> HOME=<jetable> XDG_CONFIG_HOME=<jetable>/config ./capturer.sh
```

Puis `python3 site/generer.py` ici. Les images sont publiées en WebP et **nommées par
l'empreinte de leur contenu** : une capture refaite change d'adresse, le cache ne sert
pas l'ancienne.

## L'identité

Le site a **sa propre identité**, à part de l'Atelier du Verdier (demandé le 06/10/2026 :
« plus moderne, ne suis pas ma charte, pas sombre »).

**Le style « plan »** (20/11/2026). Christophe avait vu le site d'un autre logiciel du même domaine au même dessin que
le nôtre — fond crème, un seul orange, grotesque serrée, cartes arrondies à ombre douce, pastilles, bande de chiffres,
coches : le gabarit des pages faites par une IA (« je cherche quelque chose de professionnel, design, léger et qui ne
ressemble pas à de l'IA […] qui me ressemble »). Des quatre directions dessinées (catalogue d'outillage, planche
gravée, plan, carnet d'atelier), il a pris **le plan, avec la photo de l'atelier**. La page se lit comme un **dessin
technique d'atelier** : blanc franc, encre noire, une grille fine là où l'on dessine, des cadres au trait, **aucun
arrondi, aucune ombre, aucun dégradé**, les repères de section dans une petite case en mono, et l'orange de l'oiseau
— c'est aussi celui de la machine — pour ce qui est parcours ou action. Polices : **IBM Plex** (libre, OFL), l'étroite
pour les titres, la normale pour le texte, la mono pour les cotes ; dans `site/polices/`, réduites au latin et servies
d'ici en WOFF2 : la page ne demande rien à Google.

La page d'accueil : une **feuille** et ses repères de colonnes — à gauche le titre, à droite la **vue de dessus** d'une
vraie pièce, **le tracé** (le parcours de fraise de l'engrenage du catalogue, lu dans son G-code, qui se dessine en
sept secondes puis laisse la roue découpée ; CSS seul, d'emblée fini si le visiteur a demandé moins d'animations), et
sous elle le **cartouche**, signé par l'oiseau qui se dessine. Puis la capture de la gravure florale et sa **loupe**
(`RECADRAGES` dans `generer.py`), **la photo de la machine** de l'atelier (`site/photos/`, `PHOTOS`) avec l'histoire
de Christophe, la présentation en vidéo, **le parcours** — quatre jalons fixés à gauche pendant que les quatre vues
défilent à droite (croquis, usinage, simulation, pilotage) — et les sections de détail, la sortie, les questions.

Le mode d'emploi et le configurateur viennent d'ailleurs avec leur propre feuille : le site pose après elle une
**surcouche « plan »** (`site/style/mode-emploi.css`, `site/style/configurateur.css`, fonction `surcouche` de
`generer.py`) — mêmes polices, encre noire, cadres au trait. Ni le manuel (son PDF, les fiches F1) ni le dépôt du
logiciel ne changent.

| fichier | rôle |
|---|---|
| `site/gabarits/page.html` | le squelette de chaque page : barre, pied, visionneuse |
| `site/style/verdiercam.css` | toute la mise en page |
| `site/style/verdiercam.js` | l'oiseau qui se dessine, l'apparition des blocs, les vidéos, la visionneuse |

**L'orange n'écrit pas de texte courant** : sur fond clair il ne fait que 2,9:1. Le texte
orange prend `--orange-encre`, et le bouton plein met une encre sombre sur l'orange.

Tout est facultatif côté script : sans lui, l'oiseau est dessiné, les blocs sont visibles,
les vidéos ont leurs boutons, les quatre jalons sont en encre pleine. L'apparition au
défilement se mesure au `scroll` (pas d'IntersectionObserver, qui laissait des blocs
invisibles après un saut d'ancre) et, passé deux secondes, tout se montre quoi qu'il arrive.

## Le Monteur

`monteur.html` présente le **Monteur VerdierCAM**, le monteur vidéo donné avec VerdierCAM. L'accueil y mène par sa section `#monteur`, entre `<!--monteur-->` et `<!--/monteur-->`. C'est un logiciel libre
(GPL), dans son propre dépôt (`~/Projets/logiciels/monteur-rs`). Sa version est lue dans `crates/appli/Cargo.toml` :
c'est `{{verdiercam.monteur}}`. Ses boutons visent les paquets de la Release `v<version>` de
`atelierduverdier/monteur-verdiercam` (le dépôt public, renommé le 26/11/2026 ; le dossier local garde le nom `monteur-rs`).

La page, la section de l'accueil et le lien en pied de page ne partent en ligne que si `site/editeur.json` dit `"monteur_publie": true`.
Tant que le dépôt n'a pas de Release, ses liens ne mèneraient nulle part. Pour la voir dans l'aperçu sans la publier :

```bash
VCAM_APERCU_MONTEUR=1 python3 site/generer.py
```

`publier.py` refuse de pousser tant que cette variable est posée.

Le jour où on le donne :
1. Construire ses paquets, dans son dépôt : `outils/construire-windows.sh` et `outils/construire-linux.sh`.
2. Créer sa Release avec les deux paquets (le dépôt est public depuis le 26/11/2026) :
   `gh release create v<version> dist/Monteur-VerdierCAM-<version>-windows-x64.zip dist/Monteur-VerdierCAM-<version>-linux-x86_64.AppImage --repo atelierduverdier/monteur-verdiercam`.
3. Mettre `"monteur_publie": true` dans `site/editeur.json`, puis `python3 site/publier.py`.

## Les jeux offerts

`echecs.html` (**verdiercam.fr/echecs**), `brides.html` (**verdiercam.fr/brides**),
`rectoverso.html` (**verdiercam.fr/rectoverso**), `lutin.html` (**verdiercam.fr/lutin**),
`bulles.html` (**verdiercam.fr/bulles**), `palet.html` (**verdiercam.fr/palet**), `catapultes.html` (**verdiercam.fr/catapultes**), `miroirs.html` (**verdiercam.fr/miroirs**), `karts.html` (**verdiercam.fr/karts**) et `billard.html` (**verdiercam.fr/billard**, tous six Android seulement : `systemes` dans `JEUX`), et `abysse9.html` (**verdiercam.fr/abysse9**, Windows, Linux, Raspberry Pi et navigateur : `navigateur` dans `JEUX`, servi sous **verdiercam.fr/abysse9-jouer**) offrent les jeux faits pour les abonnés.
Projets à part : `~/Projets/logiciels/echecs` et `~/Projets/logiciels/jeux-atelier`. La génération (`JEUX` dans `generer.py`) y
lit la version (`CMakeLists.txt`), les paquets (`dist/`), servis d'ici sous `/telechargements/`, et les captures
(`captures/`). Chaque page a sa propre vignette de partage.

La page, les paquets et le lien en pied de page ne partent en ligne que si `site/editeur.json` dit `"echecs_publie": true`,
`"brides_publie": true`, `"rectoverso_publie": true`, `"lutin_publie": true`, `"bulles_publie": true`, `"palet_publie": true`, `"catapultes_publie": true`, `"miroirs_publie": true`, `"karts_publie": true`, `"billard_publie": true` ou `"abysse9_publie": true`. Pour les voir sans les publier : `VCAM_APERCU_ECHECS=1` (ou `_BRIDES`, `_RECTOVERSO`, `_LUTIN`, `_BULLES`, `_PALET`, `_CATAPULTES`, `_MIROIRS`, `_KARTS`, `_BILLARD`, `_ABYSSE9`) devant
`python3 site/generer.py` (`publier.py` refuse ces variables). Les autres jeux de l'atelier ne sont pas publiés.

`jeux.html` (**verdiercam.fr/jeux**) les montre tous, Abysse 9 en grand ; un nouveau jeu y demande sa phrase dans `RESUMES_JEUX`.
Les jeux publiés se rangent tout seuls dans le menu « Jeux gratuits » du pied de page (`NOMS_JEUX` et `menu_jeux` dans `generer.py`),
et la phrase `{{AUTRES_JEUX}}` de chaque page de jeu cite les autres.

Nouvelle version d'un jeu, dans son projet : `paquets/construire-windows.sh`, `paquets/construire-linux.sh`,
`paquets/construire-android.sh` (suivis de `brides`, `othello`, `lutin`, `bulles`, `palet`, `catapultes`, `laser`, `karts` ou `billard` dans jeux-atelier), `tests/capturer-site.sh` ou
`tests/capturer-site-brides.sh` ou `tests/capturer-site-othello.sh` ou `tests/capturer-site-lutin.sh` ou `tests/capturer-site-bulles.sh` ou `tests/capturer-site-palet.sh` ou `tests/capturer-site-catapultes.sh` ou `tests/capturer-site-laser.sh` ou `tests/capturer-site-karts.sh` ou `tests/capturer-site-billard.sh`, puis `python3 site/publier.py` ici.

Abysse 9 a ses propres scripts, dans jeux-atelier : `abysse9/pc/construire-windows.sh`, `abysse9/pc/construire-linux.sh`, `abysse9/pi/construire.sh` (compile sur le Raspberry Pi, allumé) et `abysse9/web/construire.sh`.

## Le domaine

`verdiercam.fr` et `verdiercam.com`, pris chez OVH le 06/10/2026. Le `CNAME` est écrit
dans `site/public/` à chaque génération. La fréquentation remonte au GoatCounter de
l'atelier, préfixée `/verdiercam`. Les téléchargements des jeux y sont des évènements,
`verdiercam/telechargement/JEU/SYSTEME` (`compter_telechargements`, dans `generer.py`), et
Abysse 9 joué dans le navigateur une page, `/verdiercam/abysse9-jouer.html`.
