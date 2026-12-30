#!/usr/bin/env python3
# =========================================================================
# chemins.py — où vit ce dont le site de VerdierCAM tire sa matière
# =========================================================================
# UN SEUL ENDROIT, comme pour le portail atelierduverdier.fr : au prochain
# rangement de ~/Projets, c'est ce fichier qu'on corrige, et lui seul.
#
#   python3 site/chemins.py      dit ce qui manque, d'un coup
# =========================================================================

import os
from pathlib import Path

PROJETS = Path.home() / 'Projets'

# Le logiciel : la version dans le CMakeLists, les familles d'opérations
# dans le noyau, le logo dans les ressources. Lus, jamais recopiés.
# VERDIERCAM_DEPOT (15/10/2026) : le minuteur de republication y met son propre clone, propre et remis sur GitHub à chaque
# passage — le dossier de travail, lui, porte souvent le travail en cours d'autres sessions.
VERDIERCAM = Path(os.environ['VERDIERCAM_DEPOT']) if os.environ.get('VERDIERCAM_DEPOT') else PROJETS / 'logiciels' / 'verdiercam-imgui'
VERDIERCAM_CMAKE = VERDIERCAM / 'CMakeLists.txt'
VERDIERCAM_OPERATION = VERDIERCAM / 'src' / 'cam' / 'Operation.h'
VERDIERCAM_LOGO = VERDIERCAM / 'ressources' / 'logo-verdiercam.svg'
# La durée de l'essai (kJoursEssai) : le site l'annonce, le logiciel la tient.
VERDIERCAM_LICENCE = VERDIERCAM / 'src' / 'scene' / 'Licence.h'
# La liste signée des versions (23/11/2026, la mise à jour en un clic) : vérifiée à la génération par l'outil du logiciel,
# avec la clé publique de son dépôt (ressources/licence/cle-versions.txt).
VERDIERCAM_VERSIONS = VERDIERCAM / 'outils' / 'versions.py'
# Les polices du site (IBM Plex) ne sont plus celles du logiciel depuis le style « plan » (20/11/2026) : elles
# vivent dans site/polices/.
# Le configurateur de pièces (10/10/2026) : la page et le cœur WebAssembly, construit par outils/construire-wasm.sh
# du logiciel (le .wasm n'est pas versionné : il se construit, puis le site le recopie).
CONFIGURATEUR = VERDIERCAM / 'web' / 'configurateur'
# Le banc d'essai des trois machines de l'atelier (26/10/2026) : docs/performances.json, écrit par
# outils/banc/resumer.py du logiciel à partir des relevés de outils/banc/banc.sh et banc.ps1.
VERDIERCAM_PERFORMANCES = VERDIERCAM / 'docs' / 'performances.json'

# Les captures et les clips : refaits par capturer.sh, dans le vrai logiciel.
PRESENTATION = PROJETS / 'realisations' / 'presentation-verdiercam'
CAPTURES = PRESENTATION / 'captures'
CLIPS = PRESENTATION / 'clips'
# Une capture par pièce du catalogue (16/10/2026), refaite par outils/capturer-pieces.sh dans le vrai logiciel. Pas dans
# TOUT : une pièce sans capture est signalée à la génération, elle ne l'arrête pas (une pièce poussée hier soir n'a pas
# encore la sienne quand le minuteur republie).
CAPTURES_PIECES = PRESENTATION / 'pieces'
# Le tracé de l'accueil (21/10/2026) : le G-code d'une pièce du catalogue, exporté par le vrai logiciel
# (outils/exporter-trace.sh), dont la page dessine le parcours de fraise (site/trace_piece.py).
TRACE_PIECE = 'engrenage'
TRACE_GCODE = PRESENTATION / 'trace' / f'{TRACE_PIECE}.ngc'

# Le mode d'emploi complet (21/10/2026) : sa version web, fabriquée dans son dossier par « python3 fabriquer.py --web »
# (une page et ses images WebP nommées par leur empreinte, sans les passages laser), recopiée telle quelle sous
# /mode-emploi/.
MODE_EMPLOI = PROJETS / 'realisations' / 'manuel-verdiercam' / 'sortie' / 'web'
# Sa vignette de partage (Facebook…) part d'une de ses captures d'écran, refaites par son capturer.sh.
MODE_EMPLOI_VIGNETTE = PROJETS / 'realisations' / 'manuel-verdiercam' / 'captures' / '00-atelier-simulation.png'

# LE MONTEUR VERDIERCAM (23/11/2026) : le monteur vidéo donné avec VerdierCAM, dépôt à part (GPL). Sa page,
# monteur.html, lit sa version dans le Cargo.toml de son programme.
MONTEUR = Path(os.environ['MONTEUR_DEPOT']) if os.environ.get('MONTEUR_DEPOT') else PROJETS / 'logiciels' / 'monteur-rs'
MONTEUR_CARGO = MONTEUR / 'crates' / 'appli' / 'Cargo.toml'

# LE JEU D'ÉCHECS (23/12/2026) : offert, projet à part. Sa page, echecs.html, lit sa version dans son CMakeLists ; ses
# paquets sont dans dist/ (paquets/construire-*.sh) et ses captures dans captures/ (tests/capturer-site.sh). Pas dans
# TOUT : rien n'est lu tant que la page n'est pas publiée.
ECHECS = Path(os.environ['ECHECS_DEPOT']) if os.environ.get('ECHECS_DEPOT') else PROJETS / 'logiciels' / 'echecs'

# LES BRIDES (24/12/2026) : le deuxième jeu offert, brides.html, lu de la même façon dans le projet des jeux de l'atelier
# (captures : tests/capturer-site-brides.sh). Recto Verso aussi, le troisième (rectoverso.html, tests/capturer-site-othello.sh),
# Le lutin s'évade, le quatrième (lutin.html, tests/capturer-site-lutin.sh), et Duel de bulles, le cinquième, pour Android
# seulement (bulles.html, tests/capturer-site-bulles.sh), comme Le Palet, le sixième (palet.html, tests/capturer-site-palet.sh),
# Duel de catapultes, le septième (catapultes.html, tests/capturer-site-catapultes.sh), Laser et miroirs, le huitième
# (miroirs.html, tests/capturer-site-laser.sh), Duel de karts, le neuvième (karts.html, tests/capturer-site-karts.sh),
# Le Billard, le dixième (billard.html, tests/capturer-site-billard.sh), et Abysse 9, le onzième (abysse9.html ; captures/abysse9).
JEUX_ATELIER = Path(os.environ['JEUX_DEPOT']) if os.environ.get('JEUX_DEPOT') else PROJETS / 'logiciels' / 'jeux-atelier'

TOUT = {
    'CMakeLists (version)': VERDIERCAM_CMAKE,
    'Operation.h (familles)': VERDIERCAM_OPERATION,
    'logo VerdierCAM': VERDIERCAM_LOGO,
    'Licence.h (durée de l\'essai)': VERDIERCAM_LICENCE,
    'versions.py (liste signée des versions)': VERDIERCAM_VERSIONS,
    "performances.json (banc d'essai : outils/banc/resumer.py)": VERDIERCAM_PERFORMANCES,
    'captures': CAPTURES,
    'clips': CLIPS,
    "G-code du tracé de l'accueil (outils/exporter-trace.sh)": TRACE_GCODE,
    'configurateur (page)': CONFIGURATEUR / 'index.html',
    'configurateur (cœur WebAssembly, outils/construire-wasm.sh)': CONFIGURATEUR / 'verdiercam-coeur.wasm',
    'configurateur (liste des pièces, outils/construire-wasm.sh)': CONFIGURATEUR / 'pieces.json',
    "mode d'emploi (manuel-verdiercam : python3 fabriquer.py --web)": MODE_EMPLOI / 'index.html',
    "mode d'emploi (capture de sa vignette)": MODE_EMPLOI_VIGNETTE,
    'Cargo.toml du Monteur (version)': MONTEUR_CARGO,
}


def verifier() -> list:
    """Rend la liste des (nom, chemin) qui n'existent pas."""
    return [(nom, c) for nom, c in TOUT.items() if not c.exists()]


if __name__ == '__main__':
    manquants = verifier()
    for nom, chemin in TOUT.items():
        print(f"  {'OK    ' if chemin.exists() else 'ABSENT'}  {nom:<24} {chemin}")
    print(f"\n{len(TOUT) - len(manquants)}/{len(TOUT)} présents")
    if manquants:
        raise SystemExit(f"{len(manquants)} chemin(s) à corriger dans ce fichier.")
