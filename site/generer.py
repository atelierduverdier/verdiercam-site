#!/usr/bin/env python3
# =========================================================================
# generer.py — le site de VerdierCAM (verdiercam.fr)
# =========================================================================
# Une identité À PART de l'Atelier du Verdier (06/10/2026, Christophe :
# « plus moderne, ne suis pas ma charte, quelque chose de neuf, pas sombre,
# avec des captures d'écran et des explications »). Gabarit, feuille de
# style et script vivent ici, dans site/gabarits/ et site/style/.
#
# La règle de l'atelier tient toujours : rien n'est recopié à la main.
#
#   ce qui est affiché            lu à la génération dans
#   la version                    CMakeLists.txt de verdiercam-imgui
#   les familles d'opérations     src/cam/Operation.h (FamilyLabel, FamilyTip)
#   les captures et les clips     realisations/presentation-verdiercam
#   les pièces paramétriques      web/configurateur/pieces.json (écrit par outils/construire-wasm.sh)
#   le logo, l'oiseau animé       ressources/logo-verdiercam.svg
#   le tracé de l'accueil         le G-code d'une pièce, exporté par outils/exporter-trace.sh
#   les polices IBM Plex          site/polices/ (libres, OFL ; le style « plan », 20/11/2026)
#   la photo de la machine        site/photos/ (prise à l'atelier)
#
# Une clé absente, une famille sans groupe, une capture manquante, une
# marque {{…}} restée vide ARRÊTENT la génération : rien d'à moitié engendré
# ne part en ligne.
#
#   python3 site/generer.py       régénère site/public/
#   python3 site/publier.py       régénère, puis pousse sur gh-pages
# =========================================================================

import hashlib
import html
import io
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chemins  # noqa: E402

SITE = Path(__file__).resolve().parent
CONTENU = SITE / 'contenu'
GABARITS = SITE / 'gabarits'
STYLE = SITE / 'style'
PUBLIC = SITE / 'public'

DOMAINE = 'verdiercam.fr'
ANNEE = '2026'

# GoatCounter : le compte de l'atelier, commun à tous ses sites. Il
# n'enregistre PAS le nom d'hôte : sans préfixe, le « / » d'ici et celui du
# portail tomberaient dans le même seau.
PREFIXE_COMPTEUR = '/verdiercam'
COMPTEUR = ("<script>window.goatcounter = { path: function (p) { return '" + PREFIXE_COMPTEUR + "' + p } };</script>\n"
            '<script data-goatcounter="https://atelierduverdier.goatcounter.com/count" async src="//gc.zgo.at/count.js"></script>\n')

PAGES = [
    {
        'contenu': 'index.html',
        'sortie': 'index.html',
        # Le titre porte les mots qu'on tape dans un moteur de recherche (11/10/2026) ; le slogan
        # « du croquis au copeau » reste le grand titre de la page.
        'titre': "VerdierCAM — logiciel CAO/FAO pour CNC bois, Linux et Windows",
        'description': "Dessiner la pièce, calculer les parcours de la défonceuse CNC, simuler la "
                       "matière et envoyer le G-code à GRBL, grblHAL ou LinuxCNC, dans un seul "
                       "logiciel : croquis contraint, gravure en V, bols et vases en relief, usinage sur 4e axe, laser et "
                       "circuits imprimés, "
                       "{{verdiercam.familles}} familles d'opérations. Licence perpétuelle, sans "
                       "abonnement. Sortie prochaine.",
    },
    {
        'contenu': 'nouveautes.html',
        'sortie': 'nouveautes.html',
        'titre': "VerdierCAM — les nouveautés, version par version",
        'description': "Ce qui change dans VerdierCAM, jour après jour : les fonctions ajoutées, "
                       "les défauts corrigés, avec les numéros de version.",
    },
    # D'OÙ VIENT VERDIERCAM (21/11/2026) : le texte de Christophe, validé mot pour mot — la PrintNC, puis le logiciel.
    {
        'contenu': 'parcours.html',
        'sortie': 'parcours.html',
        'titre': "VerdierCAM — d'où il vient : une PrintNC, puis un an de travail",
        'description': "L'histoire de VerdierCAM racontée par Christophe, de l'Atelier du Verdier : la PrintNC construite "
                       "en 2026, la recherche d'un logiciel sous Linux, puis VerdierCAM, de septembre à la version 1.0.",
    },
    {
        'contenu': 'premiers-pas.html',
        'sortie': 'premiers-pas.html',
        'titre': "VerdierCAM — Premiers pas, une plaque du croquis au G-code",
        'description': "Onze étapes avec une capture du vrai logiciel : ouvrir VerdierCAM en "
                       "mode Débutant, tracer une plaque percée, la coter, choisir les "
                       "opérations et la fraise, simuler, puis exporter le G-code.",
    },
    {
        'contenu': 'pieces.html',
        'sortie': 'pieces.html',
        'titre': "VerdierCAM — les pièces paramétriques, en images",
        'description': "Les {{verdiercam.pieces}} pièces paramétriques livrées avec VerdierCAM, chacune usinée dans la "
                       "simulation du logiciel : jeux, rangement, gabarits d'atelier, mécanique, cuisine, décoration, "
                       "électronique. À ouvrir et régler dans le configurateur.",
    },
    {
        'contenu': 'installer.html',
        'sortie': 'installer.html',
        'titre': "VerdierCAM — installer sur Linux, Windows et Raspberry Pi 5",
        'description': "Installer VerdierCAM : une AppImage sous Linux, un dossier sous Windows, une AppImage ARM64 "
                       "sur Raspberry Pi 5 — y compris un Pi sous Debian 12 ou l'image LinuxCNC.",
    },
    # MON ORDINATEUR EST-IL COMPATIBLE ? (15/12/2026, Christophe : « on pourrait mettre ce test sur le site ? ») : un premier
    # avis dans le navigateur (WebGL, rien n'est envoyé), et le diagnostic du paquet Windows qui fait foi.
    {
        'contenu': 'compatible.html',
        'sortie': 'compatible.html',
        'titre': "VerdierCAM — mon ordinateur est-il compatible ?",
        'description': "Un premier avis en une seconde : la carte graphique de votre ordinateur connaît-elle Vulkan, "
                       "qu'il faut à VerdierCAM ? Rien n'est envoyé. Puis le diagnostic du poste, qui fait foi.",
    },
    # LE MONTEUR VERDIERCAM (23/11/2026, Christophe : « mettre à jour le site internet ») : le monteur vidéo donné
    # avec VerdierCAM. Comme les pages de vente, il ne part en ligne que si editeur.json le dit (« monteur_publie ») :
    # tant que son dépôt est privé et sa Release absente, ses liens de téléchargement ne mèneraient nulle part.
    # VCAM_APERCU_MONTEUR=1 le montre dans l'aperçu (generer.py seul : publier.py refuse cette variable).
    {
        'contenu': 'monteur.html',
        'sortie': 'monteur.html',
        'monteur': True,
        'titre': "Monteur VerdierCAM — le monteur vidéo gratuit pour filmer VerdierCAM",
        'description': "Le Monteur VerdierCAM filme VerdierCAM pendant qu'on s'en sert et prépare tout seul le "
                       "montage : zooms sur les clics, nom des réglages, temps morts coupés, sous-titres. Gratuit et "
                       "libre, pour Linux et Windows.",
    },
    # LE JEU D'ÉCHECS (23/12/2026, Christophe : « j'aimerais bien le distribuer pour tout le monde », puis « prépare-moi la
    # page ») : offert à ses abonnés, Facebook n'acceptant ni .zip ni .tar.gz. Publiée seulement si editeur.json dit
    # « echecs_publie ». VCAM_APERCU_ECHECS=1 la montre dans l'aperçu (generer.py seul : publier.py refuse cette variable).
    {
        'contenu': 'echecs.html',
        'sortie': 'echecs.html',
        'jeu': 'echecs',
        'titre': "Échecs — un jeu d'échecs gratuit, offert par VerdierCAM",
        'description': "Un jeu d'échecs gratuit pour Android, Windows et Linux : huit niveaux, du débutant au professionnel, "
                       "erreurs expliquées et petits problèmes. Sans publicité ni inscription.",
    },
    # LES BRIDES (24/12/2026, Christophe : « Oui, mets Les Brides sur le site ») : le deuxième jeu offert, même principe.
    {
        'contenu': 'brides.html',
        'sortie': 'brides.html',
        'jeu': 'brides',
        'titre': "Les Brides — un jeu de réflexion gratuit, offert par VerdierCAM",
        'description': "Avancez votre fraise, ou bridez le chemin de l'autre. Un jeu de réflexion gratuit pour Android, Windows et "
                       "Linux : six niveaux, erreurs expliquées, trente problèmes. Sans publicité ni inscription.",
    },
    # RECTO VERSO (24/12/2026, Christophe : « Ok, mets le jeu sur le site ») : le troisième jeu offert, même principe.
    {
        'contenu': 'rectoverso.html',
        'sortie': 'rectoverso.html',
        'jeu': 'rectoverso',
        'titre': "Recto Verso — un jeu de réflexion gratuit, offert par VerdierCAM",
        'description': "Coincez les pions de l'autre, ils se retournent et changent de camp. Un jeu de réflexion gratuit pour Android, "
                       "Windows et Linux : six niveaux, erreurs expliquées, trente problèmes. Sans publicité ni inscription.",
    },
    # LE LUTIN S'ÉVADE (25/12/2026, Christophe : « Oui, en ligne ») : le quatrième jeu offert, le premier en 3D.
    {
        'contenu': 'lutin.html',
        'sortie': 'lutin.html',
        'jeu': 'lutin',
        'titre': "Le lutin s'évade — un jeu d'aventure en 3D gratuit, offert par VerdierCAM",
        'description': "Un petit lutin court sur une planche pendant que la fraiseuse l'usine. Un jeu en 3D gratuit pour Android, "
                       "Windows et Linux : trois planches, neuf copains à libérer. Sans publicité ni inscription.",
    },
    # DUEL DE BULLES (25/12/2026, Christophe : « le jeu juste pour Android », « sur le site ») : le cinquième jeu offert, à deux.
    {
        'contenu': 'bulles.html',
        'sortie': 'bulles.html',
        'jeu': 'bulles',
        'titre': "Duel de bulles — un jeu gratuit à deux, sur Android, offert par VerdierCAM",
        'description': "Chacun sa tablette ou son téléphone Android, le même Wi-Fi, et le premier qui déborde a perdu. Un jeu de bulles "
                       "gratuit, à deux ou seul contre l'ordinateur. Sans publicité ni inscription.",
    },
    # LE PALET (25/12/2026, Christophe : « Oui, mets-le en ligne. ») : le sixième jeu offert, à deux lui aussi, Android seulement.
    {
        'contenu': 'palet.html',
        'sortie': 'palet.html',
        'jeu': 'palet',
        'titre': "Le Palet — un jeu gratuit à deux tablettes, sur Android, offert par VerdierCAM",
        'description': "Deux tablettes ou téléphones Android posés tête contre tête forment une seule table de palet. Un jeu gratuit, à deux "
                       "sur le même Wi-Fi ou seul contre l'ordinateur. Sans publicité ni inscription.",
    },
    # DUEL DE CATAPULTES (25/12/2026, Christophe : « J'aime bien, tu peux mettre sur le site. ») : le septième, à deux aussi, Android seulement.
    {
        'contenu': 'catapultes.html',
        'sortie': 'catapultes.html',
        'jeu': 'catapultes',
        'titre': "Duel de catapultes — un jeu gratuit à deux tablettes, sur Android, offert par VerdierCAM",
        'description': "Un château et une catapulte sur chaque tablette ou téléphone Android : le boulet sort d'un écran et retombe sur l'autre. "
                       "Un jeu gratuit, à deux ou seul contre l'ordinateur. Sans publicité ni inscription.",
    },
    # LASER ET MIROIRS (26/12/2026, Christophe : « Oui, en ligne ») : le huitième, seul ou à deux appareils, Android seulement.
    {
        'contenu': 'miroirs.html',
        'sortie': 'miroirs.html',
        'jeu': 'miroirs',
        'titre': "Laser et miroirs — un jeu de réflexion gratuit, sur Android, offert par VerdierCAM",
        'description': "Tournez les miroirs du doigt pour amener la lumière dans les lanternes : quarante niveaux, seul ou à deux tablettes Android. "
                       "Un jeu gratuit, sans publicité ni inscription.",
    },
    # DUEL DE KARTS (27/12/2026, Christophe : « Mets les quatre jeux sur le site ») : le neuvième, à deux appareils ou seul, Android seulement.
    {
        'contenu': 'karts.html',
        'sortie': 'karts.html',
        'jeu': 'karts',
        'titre': "Duel de karts — un jeu de course gratuit à deux tablettes, sur Android, offert par VerdierCAM",
        'description': "Une course de karts entre lutins, à deux tablettes ou téléphones Android sur le même Wi-Fi, ou seul contre l'ordinateur. "
                       "Quatre circuits. Un jeu gratuit, sans publicité ni inscription.",
    },
    # LE BILLARD (27/12/2026, Christophe : « Mets le billard sur le site ») : le dixième, à deux appareils ou seul, Android seulement.
    {
        'contenu': 'billard.html',
        'sortie': 'billard.html',
        'jeu': 'billard',
        'titre': "Le Billard — un billard gratuit à deux tablettes, sur Android, offert par VerdierCAM",
        'description': "Deux tablettes ou téléphones Android posés tête contre tête, et c'est une table de billard. À deux sur le même Wi-Fi, "
                       "ou seul contre l'ordinateur. Un jeu gratuit, sans publicité ni inscription.",
    },
    # ABYSSE 9 (30/12/2026, Christophe : « met le jeux sur le site verdiercam.fr dans la liste », « met aussi la version html ») : le onzième,
    # Windows et Linux, et jouable dans le navigateur (abysse9-jouer.html, copié du projet du jeu par publier_jeu).
    {
        'contenu': 'abysse9.html',
        'sortie': 'abysse9.html',
        'jeu': 'abysse9',
        'titre': "Abysse 9 — un jeu de tir gratuit à l'ancienne, offert par VerdierCAM",
        'description': "Un château englouti, douze niveaux, sept armes et des monstres. À jouer tout de suite dans le navigateur, ou à télécharger "
                       "pour Windows et Linux. Gratuit, sans publicité ni inscription.",
    },
    # TOUS LES JEUX (01/01/2027, Christophe : « Crée la page ») : verdiercam.fr/jeux, Abysse 9 en grand et les autres en dessous.
    # Un sous-domaine a été écarté : les jeux sont là pour amener du monde à VerdierCAM.
    {
        'contenu': 'jeux.html',
        'sortie': 'jeux.html',
        'jeux': True,
        'titre': "Les jeux gratuits de l'atelier, offerts par VerdierCAM",
        'description': "Abysse 9, un jeu de tir à l'ancienne à jouer dans le navigateur, et aussi échecs, karts, billard, jeux de réflexion : "
                       "des jeux gratuits pour ordinateur et Android. Sans publicité ni inscription.",
    },
    # Les pages légales. Celles marquées « vente » ne partent en ligne que si
    # editeur.json dit « vente_ouverte » : publier des conditions de vente et un
    # bouton d'achat pour un logiciel qu'on ne vend pas encore serait trompeur.
    {
        'contenu': 'mentions-legales.html',
        'sortie': 'mentions-legales.html',
        'titre': "VerdierCAM — mentions légales",
        'description': "Éditeur, hébergeur et informations légales du site verdiercam.fr.",
    },
    {
        'contenu': 'confidentialite.html',
        'sortie': 'confidentialite.html',
        'titre': "VerdierCAM — confidentialité",
        'description': "Ce que verdiercam.fr sait de ses visiteurs et de ses clients : aucun cookie, "
                       "une mesure d'audience sans cookie, les données d'une commande, et l'outil "
                       "qui met nos vidéos sur YouTube.",
    },
    # Exigée par l'audit des services API YouTube (24/10/2026) : renvoie aux
    # conditions de YouTube. Rien à voir avec la vente, donc toujours en ligne.
    {
        'contenu': 'conditions-utilisation.html',
        'sortie': 'conditions-utilisation.html',
        'titre': "VerdierCAM — conditions d'utilisation",
        'description': "Conditions d'utilisation de verdiercam.fr, de nos vidéos YouTube et de l'outil "
                       "interne qui les met en ligne par les services API YouTube.",
    },
    {
        'contenu': 'cgv.html',
        'sortie': 'cgv.html',
        'vente': True,
        'titre': "VerdierCAM — conditions générales de vente",
        'description': "Conditions de vente de la licence VerdierCAM : licence perpétuelle, mises à "
                       "jour, droit de rétractation, garanties, médiation.",
    },
    {
        'contenu': 'licence.html',
        'sortie': 'licence.html',
        'vente': True,
        'titre': "VerdierCAM — licence d'utilisation",
        'description': "La licence d'utilisation de VerdierCAM : ce qu'elle permet, ce qu'elle interdit.",
    },
    {
        'contenu': 'acheter.html',
        'sortie': 'acheter.html',
        'vente': True,
        'titre': "VerdierCAM — acheter une licence",
        'description': "Acheter une licence VerdierCAM : licence perpétuelle à votre nom, un an de "
                       "mises à jour compris.",
    },
    {
        'contenu': '404.html',
        'sortie': '404.html',
        'titre': "VerdierCAM — page introuvable",
        'description': "Cette adresse ne mène à aucune page de verdiercam.fr.",
    },
]

# Les ancres sont précédées de RACINE : seule la page d'accueil vit à la
# racine du site, donc elle seule porte les sections #parcours, #usinage…
# Toutes les autres pages (« Premiers pas », la 404, qui peut être servie à
# n'importe quelle profondeur) y renvoient par un chemin ABSOLU.
# 02/12/2026 (Christophe : « la barre du haut est beaucoup trop chargée ») : cinq entrées et le bouton. Les sections
# de l'accueil (Le parcours, Opérations, Modes) se voient en descendant la page ; « Installer » est la page du bouton
# « Télécharger » ; « Premiers pas », « Installer » et « Questions » sont dans le pied de page (LIENS_PIED).
NAV = [
    ('mode-emploi/', 'Mode d’emploi'),
    ('pieces.html', 'Pièces'),
    ('configurateur/', 'Configurateur'),
    ('nouveautes.html', 'Nouveautés'),
    ('#sortie', 'Sortie'),
]

LIENS_PIED = [
    ('mailto:contact@verdiercam.fr', 'contact@verdiercam.fr'),
    ('https://www.youtube.com/@VerdierCAM', 'YouTube'),
    ('{{RACINE}}premiers-pas.html', 'Premiers pas'),
    ('{{RACINE}}installer.html', 'Installer'),
    ('{{RACINE}}#questions', 'Questions'),
    ('{{RACINE}}nouveautes.html', 'Nouveautés'),
    ('{{RACINE}}parcours.html', 'D’où vient VerdierCAM'),
    ('https://atelierduverdier.fr', 'Atelier du Verdier'),
    ('{{RACINE}}mentions-legales.html', 'Mentions légales'),
    ('{{RACINE}}confidentialite.html', 'Confidentialité'),
    ('{{RACINE}}conditions-utilisation.html', 'Conditions d’utilisation'),
]
# LES RÉSEAUX, EN HAUT (04/12/2026, Christophe : « il manque les petites icônes pour les réseaux sociaux, comme Instagram
# et Facebook […] en haut, bien en évidence ») : des icônes dans la barre de chaque page, à côté du bouton. Une adresse
# vide n'affiche pas son icône (la génération le dit). Les dessins sont au trait, comme le reste de la page.
RESEAUX = [
    ('https://www.instagram.com/atelierduverdier/', 'Instagram',
     '<rect x="3.5" y="3.5" width="17" height="17" rx="4.5"/><circle cx="12" cy="12" r="3.8"/>'
     '<circle cx="17.2" cy="6.8" r=".9" class="plein"/>'),
    ('https://www.facebook.com/verdiercam', 'Facebook',
     '<path d="M13.5 21v-7.6h2.6l.4-3h-3V8.6c0-.9.3-1.5 1.5-1.5h1.6V4.4a21 21 0 0 0-2.3-.1c-2.3 0-3.8 1.4-3.8 3.9v2.2'
     'H7.9v3h2.6V21"/>'),
    ('https://www.youtube.com/@VerdierCAM', 'YouTube',
     '<rect x="2.5" y="5.5" width="19" height="13" rx="3.5"/><path d="M10 9.2v5.6l4.8-2.8z" class="plein"/>'),
]

# Seulement quand le Monteur est publié (editeur.json, « monteur_publie »).
LIENS_PIED_MONTEUR = [
    ('{{RACINE}}monteur.html', 'Le Monteur, gratuit'),
]
# LE MENU DES JEUX, au pied de chaque page (25/12/2026, Christophe : « je commence à faire une sacrée liste. On va peut-être faire un menu
# déroulant »). Seuls les jeux publiés y sont (editeur.json, « <clé>_publie ») ; le même nom sert à les citer sur les pages des autres jeux.
NOMS_JEUX = {
    'echecs': 'Les échecs',
    'brides': 'Les Brides',
    'rectoverso': 'Recto Verso',
    'lutin': 'Le lutin s’évade',
    'bulles': 'Duel de bulles',
    'palet': 'Le Palet',
    'catapultes': 'Duel de catapultes',
    'miroirs': 'Laser et miroirs',
    'karts': 'Duel de karts',
    'billard': 'Le Billard',
    'abysse9': 'Abysse 9',
}


def groupes_jeux(publies) -> list:
    """Les jeux publiés, en deux groupes : à deux appareils (Android seulement), puis les autres."""
    a_deux = [c for c in publies if JEUX[c].get('systemes') == ('android',)]
    pc = [c for c in publies if JEUX[c].get('systemes', ())[:2] == ('windows', 'linux') and 'android' not in JEUX[c]['systemes']]
    return [(t, g) for t, g in (('À deux, sur Android', a_deux), ('Sur ordinateur et Android', [c for c in publies if c not in a_deux + pc]), ('Sur ordinateur', pc)) if g]


# La phrase de chaque jeu sur la page /jeux. Un jeu publié sans la sienne arrête la génération.
RESUMES_JEUX = {
    'echecs': "Huit niveaux, du débutant au professionnel. Vos erreurs sont expliquées.",
    'brides': "Avancez votre fraise, ou bridez le chemin de l'autre. Une minute pour apprendre les règles.",
    'rectoverso': "Coincez les pions de l'autre : ils se retournent et changent de camp.",
    'lutin': "Un petit lutin court sur une planche pendant que la fraiseuse l'usine. En 3D.",
    'bulles': "Éclatez vos bulles pour en envoyer chez l'autre. Le premier qui déborde a perdu.",
    'palet': "Deux tablettes tête contre tête, et le palet passe d'un écran à l'autre.",
    'catapultes': "Un château sur chaque écran. Le boulet sort de l'un et retombe sur l'autre.",
    'miroirs': "Tournez les miroirs, amenez la lumière dans les lanternes. Quarante niveaux, seul ou à deux.",
    'karts': "Une course entre lutins, chacun sur son écran. Des tremplins, et des bananes.",
    'billard': "Une seule table sur deux tablettes. Les billes passent d'un écran à l'autre.",
}


def cartes_jeux_page(publies) -> str:
    """Les cases de la page /jeux, groupées comme le menu du pied ; Abysse 9 a sa grande place en haut de la page."""
    notes = {'À deux, sur Android': "Deux téléphones ou deux tablettes, le même Wi-Fi, et c'est parti. Ils se jouent aussi seul.",
             'Sur ordinateur et Android': "Pour Windows, Linux, et les téléphones et tablettes Android."}
    o = []
    for k, (titre, cles) in enumerate(sorted(groupes_jeux([c for c in publies if c != 'abysse9']), key=lambda g: g[0] == 'À deux, sur Android')):
        sans = [c for c in cles if c not in RESUMES_JEUX]
        if sans:
            sys.exit(f"generer : pas de phrase pour {', '.join(sans)} dans RESUMES_JEUX (page des jeux)")
        cases = ''.join(f'''
      <a class="carte-jeu" href="{{{{RACINE}}}}{c}.html">
        <img src="{{{{RACINE}}}}captures/{c}-jeu.webp" alt="" loading="lazy">
        <b>{html.escape(NOMS_JEUX[c])}</b>
        <span>{html.escape(RESUMES_JEUX[c], quote=False)}</span>
      </a>''' for c in cles)
        o.append(f'''<section class="pp-etape{' teinte' if k % 2 == 0 else ''}">
  <div class="cadre">
    <h2>{titre}</h2>
    <p class="jeux-note">{notes.get(titre, '')}</p>
    <div class="galerie-jeux{' a-deux' if titre.startswith('À deux') else ''}">{cases}
    </div>
  </div>
</section>''')
    return '\n\n'.join(o)


def menu_jeux(publies, ici: str, racine: str) -> str:
    if not publies:
        return ''
    o = '<details class="pied-jeux">\n        <summary>Jeux gratuits</summary>\n        <div class="pied-jeux-liste">'
    if 'abysse9' in publies:
        o += f'\n          <a href="{racine}jeux.html"' + (' aria-current="page"' if ici == 'tous' else '') + '>Tous les jeux, en images</a>'
    for titre, cles in groupes_jeux(publies):
        o += f'\n          <p>{titre}</p>' + ''.join(
            f'\n          <a href="{racine}{c}.html"' + (' aria-current="page"' if c == ici else '') + f'>{html.escape(NOMS_JEUX[c])}</a>' for c in cles)
    return o + '\n        </div>\n      </details>'


def autres_jeux(publies, ici: str, racine: str) -> str:
    """La phrase des pages de jeux qui cite les autres, d'abord ceux du même groupe."""
    phrases = []
    for titre, cles in sorted(groupes_jeux(publies), key=lambda g: ici not in g[1]):
        noms = [f'<a href="{racine}{c}.html">{html.escape(NOMS_JEUX[c])}</a>' for c in cles if c != ici]
        if noms:
            phrases.append(f"{titre[0].lower() + titre[1:]} : " + (', '.join(noms[:-1]) + ' et ' if len(noms) > 1 else '') + noms[-1])
    tous = f'Il y a <a href="{racine}jeux.html">d’autres jeux gratuits</a>. ' if 'abysse9' in publies else 'Il y a d’autres jeux gratuits. '
    return tous + ' '.join(p[0].upper() + p[1:] + '.' for p in phrases) if phrases else ''


# Seulement quand la vente est ouverte.
LIENS_PIED_VENTE = [
    ('{{RACINE}}cgv.html', 'Conditions de vente'),
    ('{{RACINE}}licence.html', 'Licence'),
]


# --- L'éditeur : les informations que seul Christophe peut donner ---------
# Lues dans site/editeur.json. Un champ vide n'arrête PAS la génération —
# l'aperçu doit rester possible pendant qu'on le remplit — mais il s'affiche
# en rouge « À REMPLIR », et publier.py refuse d'envoyer une page qui en porte.
EDITEUR = SITE / 'editeur.json'
A_REMPLIR = 'class="a-remplir"'


def lire_editeur() -> dict:
    import json
    return json.loads(EDITEUR.read_text(encoding='utf-8'))


def injecter_editeur(texte: str, editeur: dict, nom: str) -> str:
    def remplacer(m):
        cle = m.group(1)
        if cle not in editeur:
            sys.exit(f"generer : {nom} — clé « editeur.{cle} » absente de {EDITEUR.name}")
        valeur = str(editeur[cle]).strip()
        return (html.escape(valeur, quote=True) if valeur
                else f'<mark {A_REMPLIR}>À REMPLIR : {cle}</mark>')
    return re.sub(r'\{\{editeur\.(\w+)\}\}', remplacer, texte)


def blocs_de_vente(texte: str, ouverte: bool) -> str:
    """Garde ou retire les passages entre <!--vente--> et <!--/vente-->, et leurs contraires entre
    <!--hors-vente--> et <!--/hors-vente--> (15/10/2026 : ce que la page dit tant qu'on ne vend pas —
    « le lien arrive par courriel » — et qui deviendrait faux à l'ouverture)."""
    garder, retirer = ('vente', 'hors-vente') if ouverte else ('hors-vente', 'vente')
    texte = re.sub(rf'<!--{retirer}-->.*?<!--/{retirer}-->', '', texte, flags=re.S)
    return texte.replace(f'<!--{garder}-->', '').replace(f'<!--/{garder}-->', '')


def blocs_du_monteur(texte: str, publie: bool) -> str:
    """Garde ou retire les passages entre <!--monteur--> et <!--/monteur--> (23/11/2026, Christophe : « ajoute un lien
    vers le Monteur sur l'accueil ») : ce qui mène à monteur.html n'existe que si la page part en ligne."""
    if publie:
        return texte.replace('<!--monteur-->', '').replace('<!--/monteur-->', '')
    return re.sub(r'<!--monteur-->.*?<!--/monteur-->', '', texte, flags=re.S)


def empreinte(donnees: bytes) -> str:
    """Huit caractères du contenu. **Un nom qui ne change pas est un mensonge
    que le cache répète** : contenu différent, adresse différente."""
    return hashlib.sha256(donnees).hexdigest()[:8]


def servir(donnees: bytes, dossier: Path, nom: str, ext: str) -> str:
    """Écrit `donnees` sous `nom.<empreinte>.ext` ; rend le chemin depuis public/."""
    dossier.mkdir(parents=True, exist_ok=True)
    final = f'{nom}.{empreinte(donnees)}.{ext}'
    (dossier / final).write_bytes(donnees)
    return (dossier / final).relative_to(PUBLIC).as_posix()


# --- Les polices ---------------------------------------------------------
# IBM Plex, libre (OFL), servie D'ICI : pas de Google Fonts, donc rien n'est demandé à un tiers au chargement de la
# page. Réduites au latin (accents français, guillemets, flèches) et passées en WOFF2.
# LE STYLE « PLAN » (20/11/2026, Christophe : le site ressemblait à ceux faits par une IA, « je cherche quelque chose
# de professionnel, design, léger […] qui me ressemble ») : la grotesque étroite des cartouches pour les titres, la
# même en largeur normale pour le texte, la mono pour les cotes et les repères. Plus Inter ni JetBrains Mono, celles
# du logiciel : c'était justement l'air de toutes les pages de logiciel.
POLICES_SITE = SITE / 'polices'
POLICES = {
    'POLICE_TEXTE': 'IBMPlexSans-Regular.ttf',
    'POLICE_GRAS': 'IBMPlexSans-SemiBold.ttf',
    'POLICE_TITRE': 'IBMPlexSansCondensed-SemiBold.ttf',
    'POLICE_MONO': 'IBMPlexMono-Regular.ttf',
    'POLICE_MONO_GRAS': 'IBMPlexMono-Medium.ttf',
}
JEU = ('U+0020-007E,U+00A0-00FF,U+0152-0153,U+0178,U+02C6,U+2009,U+2013-2014,'
       'U+2018-201E,U+2022,U+2026,U+202F,U+2190-2193,U+2713')


def publier_polices() -> dict:
    from fontTools import subset
    servies = {}
    for marque, fichier in POLICES.items():
        opts = subset.Options()
        opts.flavor = 'woff2'
        opts.layout_features = ['kern', 'liga', 'calt', 'tnum']
        police = subset.load_font(str(POLICES_SITE / fichier), opts)
        sub = subset.Subsetter(opts)
        sub.populate(unicodes=subset.parse_unicodes(JEU))
        sub.subset(police)
        tampon = io.BytesIO()
        subset.save_font(police, tampon, opts)
        servies[marque] = servir(tampon.getvalue(), PUBLIC / 'polices',
                                 Path(fichier).stem, 'woff2')
    shutil.copy2(POLICES_SITE / 'OFL-IBMPlex.txt', PUBLIC / 'polices' / 'OFL-IBMPlex.txt')
    poids = sum((PUBLIC / c).stat().st_size for c in servies.values())
    print(f"  {len(servies)} police(s) en WOFF2 — {poids // 1024} Ko")
    return servies


# --- Les captures --------------------------------------------------------
# nom dans la présentation -> nom servi. Les PNG font 2880 × 1620 : ramenés
# à 1920 de large, le texte de l'interface ne perd rien à l'écran.
IMAGES = {
    'floral_heros': 'floral',
    'boite_couvercle_bois': 'boite',
    'cadre_parcours': 'cadre-parcours',
    'levier_croquis': 'levier',
    'accueil_trois_modes': 'trois-modes',
    'debutant_profondeurs': 'debutant-profondeurs',
    'debutant_vcarve': 'debutant-vcarve',
    'pilotage_pupitre': 'pupitre',
    'pedalier_script': 'pedalier',
    # Graver une image (13/10/2026) : un insigne de démonstration, jamais une pièce de client.
    'graver_image': 'graver-image',
    'graver_fraise': 'graver-fraise',
    'relief_usine': 'relief-paliers',
    # Le Relief repensé (24/11/2026, la 1.1) : l'accueil par la pièce et trois exemples de ressources/demo ; l'ancien atelier
    # en quatre étapes (25d-schema, 25d-bois) n'est plus montré.
    'relief_accueil': 'relief-accueil',
    'relief_vase': 'relief-vase',
    'relief_bol': 'relief-bol',
    'relief_usinage': 'relief-usinage',
    # Le laser et le circuit imprimé (25/11/2026, la 1.1) : la Simulation laser, le perçage du clavier d'exemple.
    'laser_simulation': 'laser-simulation',
    'circuit_percage': 'circuit-percage',
    # Le 4e axe (21/11/2026) : deux pièces tournées sur le diviseur, rejouées depuis les documents d'essai du logiciel.
    'axe_manche': 'axe-manche',
    'axe_cavalier': 'axe-cavalier',
    # L'image d'attente de la vidéo « Filetage » (21/10/2026) : la coupe d'un trou fileté, en simulation.
    'filetage_coupe': 'filetage',
    # L'éclairage de la vue 3D (24/10/2026, 0.99.189) : le même crâne, avant et après. Une image composée une fois
    # (presentation-verdiercam/sources/eclairage-avant-apres.sh) : l'avant ne se refait qu'avec un binaire d'avant la 0.99.189.
    'eclairage_avant_apres': 'eclairage',
    # La page « Premiers pas » : onze étapes, une plaque percée du croquis au G-code.
    'pp_01_accueil': 'pp-accueil',
    'pp_02_brut': 'pp-brut',
    'pp_03_tracer': 'pp-tracer',
    'pp_04_trous': 'pp-trous',
    'pp_05_cotes': 'pp-cotes',
    'pp_06_usinage': 'pp-usinage',
    'pp_07_fraise': 'pp-fraise',
    'pp_08_profondeurs': 'pp-profondeurs',
    'pp_09_parcours': 'pp-parcours',
    'pp_10_simulation': 'pp-simulation',
    'pp_11_export': 'pp-export',
}
LARGEUR = 1920

# La carte de partage montre la pièce seule, sans l'interface autour
# (06/10/2026, Christophe : « une assiette c'est pas terrible, met le
# drakkar » ; 21/10/2026 : la gravure florale à sa place — la carte de relief
# du drakkar, refaite le 18/10, est presque plate). Boîte en pixels de la
# capture 2880 × 1620.
RECADRAGE_CARTE = ('floral_heros', (640, 300, 2200, 1340))

# Des DÉTAILS tirés des captures : une loupe posée sur le relief floral,
# en tête de page. Boîte en pixels de la capture 2880 × 1620, et largeur
# servie. On lit toujours la source dans chemins.CAPTURES, jamais une copie.
RECADRAGES = {
    'floral-detail': ('floral_heros', (900, 520, 1700, 970), 1200),
}

# LES PHOTOS DE L'ATELIER (20/11/2026) : prises à l'atelier, pas refaites par un scénario — elles vivent donc ICI,
# dans site/photos/, et sortent avec les captures (même WebP, même nom par empreinte).
PHOTOS = {
    'machine-atelier.jpg': 'machine-atelier',
}

CLIPS = {
    'croquis_cote_tapee': 'clip-cote',
    'simulation_creuse': 'clip-simulation',
}


def publier_captures() -> dict:
    """Écrit les captures dans public/captures/ ; rend {nom.ext : servi}.

    Le WebP est essayé sans perte ET à q92, et le plus petit est gardé —
    sans perte gagne sur les aplats de l'interface, q92 sur les vues 3D.
    """
    from PIL import Image

    cible = PUBLIC / 'captures'
    servies, manquants = {}, []

    def en_webp(image, nom):
        sans_perte, q92 = io.BytesIO(), io.BytesIO()
        image.save(sans_perte, 'WEBP', lossless=True, method=6)
        image.save(q92, 'WEBP', quality=92, method=6)
        meilleur = min(sans_perte.getvalue(), q92.getvalue(), key=len)
        servies[f'{nom}.webp'] = servir(meilleur, cible, nom, 'webp')

    for src, nom in IMAGES.items():
        f = chemins.CAPTURES / f'{src}.png'
        if not f.is_file():
            manquants.append(f)
            continue
        im = Image.open(f).convert('RGB')
        if im.width > LARGEUR:
            im = im.resize((LARGEUR, round(im.height * LARGEUR / im.width)), Image.LANCZOS)
        en_webp(im, nom)

    for nom, (src, boite, largeur) in RECADRAGES.items():
        f = chemins.CAPTURES / f'{src}.png'
        if not f.is_file():
            manquants.append(f)
            continue
        im = Image.open(f).convert('RGB').crop(boite)
        if im.width > largeur:
            im = im.resize((largeur, round(im.height * largeur / im.width)), Image.LANCZOS)
        en_webp(im, nom)

    for src, nom in PHOTOS.items():
        f = SITE / 'photos' / src
        if not f.is_file():
            manquants.append(f)
            continue
        im = Image.open(f).convert('RGB')
        if im.width > LARGEUR:
            im = im.resize((LARGEUR, round(im.height * LARGEUR / im.width)), Image.LANCZOS)
        en_webp(im, nom)

    for src, nom in CLIPS.items():
        video, affiche = chemins.CLIPS / f'{src}.mp4', chemins.CLIPS / f'{src}.png'
        if not video.is_file() or not affiche.is_file():
            manquants.append(video)
            continue
        servies[f'{nom}.mp4'] = servir(video.read_bytes(), cible, nom, 'mp4')
        en_webp(Image.open(affiche).convert('RGB'), nom)

    if manquants:
        sys.exit("generer : captures absentes — relancer capturer.sh dans "
                 f"{chemins.PRESENTATION} :\n  " + '\n  '.join(map(str, manquants)))
    poids = sum(f.stat().st_size for f in cible.iterdir())
    print(f"  {len(servies)} capture(s) et clip(s) — {poids // 1024} Ko")
    return servies


# LES JEUX OFFERTS : les échecs (23/12/2026), Les Brides et Recto Verso (24/12/2026), Le lutin s'évade, Duel de bulles, Le Palet et Duel de catapultes (25/12/2026), Laser et miroirs (26/12/2026), Duel de karts et Le Billard (27/12/2026), Abysse 9 (30/12/2026). Une page « <clé>.html » chacun, publiée si
# editeur.json dit « <clé>_publie » ; version, paquets (dist/) et captures sont lus dans le projet du jeu.
# « systemes » : ceux pour lesquels il est donné, quand ce ne sont pas les trois (les jeux à deux appareils : Android seulement).
# « navigateur » : le jeu en une seule page, dans son projet, servi sous « <clé>-jouer.html ».
JEUX = {
    'echecs': {
        'nom': "jeu d'échecs", 'depot': chemins.ECHECS, 'version': r'^project\(echecs VERSION ([\d.]+)', 'paquet': 'Echecs',
        'captures': chemins.ECHECS / 'captures', 'images': ('jeu', 'niveaux', 'erreur', 'probleme'),
        'carte': ((0, 90, 1920, 912), "· Échecs", "Jeu d'échecs gratuit, Android, Windows et Linux  ·  verdiercam.fr/echecs"),
    },
    'brides': {
        'nom': 'Les Brides', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_BRIDES ([\d.]+)\)', 'paquet': 'LesBrides',
        'captures': chemins.JEUX_ATELIER / 'captures' / 'brides', 'images': ('jeu', 'regles', 'erreur', 'probleme'),
        'carte': ((0, 94, 1920, 916), "· Les Brides", "Jeu de réflexion gratuit, Android, Windows, Linux  ·  verdiercam.fr/brides"),
    },
    'rectoverso': {
        'nom': 'Recto Verso', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_OTHELLO ([\d.]+)\)', 'paquet': 'RectoVerso',
        'captures': chemins.JEUX_ATELIER / 'captures' / 'othello', 'images': ('jeu', 'regles', 'erreur', 'probleme'),
        'carte': ((0, 94, 1920, 916), "· Recto Verso", "Jeu gratuit, Android, Windows, Linux  ·  verdiercam.fr/rectoverso"),
    },
    'lutin': {
        'nom': "Le lutin s'évade", 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_LUTIN ([\d.]+)\)', 'paquet': 'LeLutinSEvade',
        'captures': chemins.JEUX_ATELIER / 'captures' / 'lutin', 'images': ('jeu', 'mur', 'bride', 'tasse'),
        'carte': ((0, 94, 1920, 916), "· Le lutin s'évade", "Jeu en 3D gratuit, Android, Windows, Linux  ·  verdiercam.fr/lutin"),
    },
    'bulles': {
        'nom': 'Duel de bulles', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_BULLES ([\d.]+)\)', 'paquet': 'DuelDeBulles',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'bulles', 'images': ('jeu', 'deux', 'viser'),
        'carte': ((0, 0, 1920, 822), "· Duel de bulles", "Jeu gratuit à deux, pour Android  ·  verdiercam.fr/bulles"),
    },
    'palet': {
        'nom': 'Le Palet', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_PALET ([\d.]+)\)', 'paquet': 'LePalet',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'palet', 'images': ('jeu', 'seul'),
        'carte': ((0, 0, 1920, 822), "· Le Palet", "Jeu gratuit à deux, pour Android  ·  verdiercam.fr/palet"),
    },
    'catapultes': {
        'nom': 'Duel de catapultes', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_CATAPULTES ([\d.]+)\)', 'paquet': 'DuelDeCatapultes',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'catapultes', 'images': ('jeu', 'viser', 'ange'),
        'carte': ((0, 0, 1920, 822), "· Duel de catapultes", "Jeu gratuit à deux, pour Android  ·  verdiercam.fr/catapultes"),
    },
    'miroirs': {
        'nom': 'Laser et miroirs', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_LASER ([\d.]+)\)', 'paquet': 'LaserEtMiroirs',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'laser', 'images': ('jeu', 'doigt', 'ensemble'),
        'carte': ((0, 94, 1920, 916), "· Laser et miroirs", "Jeu gratuit, pour Android  ·  verdiercam.fr/miroirs"),
    },
    'karts': {
        'nom': 'Duel de karts', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_KARTS ([\d.]+)\)', 'paquet': 'DuelDeKarts',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'karts', 'images': ('jeu', 'plage', 'neige', 'nuit'),
        'carte': ((0, 0, 1920, 822), "· Duel de karts", "Jeu gratuit à deux, pour Android  ·  verdiercam.fr/karts"),
    },
    'billard': {
        'nom': 'Le Billard', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_BILLARD ([\d.]+)\)', 'paquet': 'LeBillard',
        'systemes': ('android',), 'captures': chemins.JEUX_ATELIER / 'captures' / 'billard', 'images': ('jeu', 'seul'),
        'carte': ((0, 0, 1920, 822), "· Le Billard", "Jeu gratuit à deux, pour Android  ·  verdiercam.fr/billard"),
    },
    'abysse9': {
        'nom': 'Abysse 9', 'depot': chemins.JEUX_ATELIER, 'version': r'^set\(VERSION_ABYSSE9 ([\d.]+)\)', 'paquet': 'Abysse9',
        'systemes': ('windows', 'linux', 'raspberry'), 'navigateur': 'abysse9/abysse9.html',
        'captures': chemins.JEUX_ATELIER / 'captures' / 'abysse9', 'images': ('jeu', 'nuit', 'foudre', 'bete', 'bidon', 'vitraux', 'affiche'),
        'carte': ((0, 110, 1280, 658), "· Abysse 9", "Jeu de tir gratuit, navigateur, Windows, Linux  ·  verdiercam.fr/abysse9"),
    },
}


# LE DON (01/01/2027, Christophe : « j'ai un lien pour faire un don […] tu peux les rajouter sur tous les jeux ») : la page Ko-fi de
# l'atelier, la même que dans Chutier. Un seul endroit ; {{DON}} dans les pages de jeux.
DON = ('<p>Le jeu vous a plu ? Vous pouvez m\'offrir un café. Rien d\'obligatoire : il reste gratuit.</p>\n'
       '      <p><a class="bouton bouton-plein" href="https://ko-fi.com/atelierduverdier" target="_blank" rel="noopener">☕ Faire un don sur Ko-fi</a></p>')


def jeu_publie(cle: str, editeur: dict) -> bool:
    return bool(editeur.get(f'{cle}_publie')) or os.environ.get(f'VCAM_APERCU_{cle.upper()}') == '1'


def compter_telechargements(texte: str, cle: str, nom: str) -> str:
    """Chaque lien de paquet d'une page de jeu devient un évènement GoatCounter, sans numéro de version : le total d'un
    jeu se poursuit d'une version à l'autre. Un paquet dont le système est inconnu arrête la génération."""
    def marquer(m):
        s = next((t for bout, t in (('-windows-', 'Windows'), ('-linux-', 'Linux'), ('-raspberry-', 'Raspberry Pi'),
                                    ('-android', 'Android')) if bout in m.group(1)), None)
        if not s:
            sys.exit(f"generer : {nom} — système inconnu pour compter {m.group(1)}")
        return (f'{m.group(0)} data-goatcounter-click="verdiercam/telechargement/{cle}/{s.split()[0].lower()}"'
                f' data-goatcounter-title="{html.escape(f"Téléchargement {nom}, {s}")}"')
    return re.sub(r'href="[^"]*/telechargements/([^"]+)"', marquer, texte)


def publier_jeu(cle: str, captures: dict, faits: dict) -> str:
    """Les captures et les paquets d'un jeu offert (JEUX) ; rend sa vignette de partage. Les paquets sont servis d'ici
    (11 Mo pour le plus gros), sous /telechargements/. Un paquet ou une capture qui manque arrête la génération."""
    from PIL import Image
    jeu = JEUX[cle]
    cmake = jeu['depot'] / 'CMakeLists.txt'
    m = re.search(jeu['version'], cmake.read_text(encoding='utf-8'), re.M)
    if not m:
        sys.exit(f"generer : pas de version pour {jeu['nom']} dans {cmake}")
    v = faits[cle] = m.group(1)
    paquets = {f'{cle}_windows': f"{jeu['paquet']}-{v}-windows-x64.zip", f'{cle}_linux': f"{jeu['paquet']}-{v}-linux-x86_64.tar.gz",
               f'{cle}_android': f"{jeu['paquet']}-{v}-android.apk", f'{cle}_raspberry': f"{jeu['paquet']}-{v}-raspberry-arm64.tar.gz"}
    # Un système resté à une version d'avant (« versions » dans JEUX) : son paquet garde son vrai numéro, et la page le dit.
    for s, avant in jeu.get('versions', {}).items():
        paquets[f'{cle}_{s}'] = paquets[f'{cle}_{s}'].replace(f'-{v}-', f'-{avant}-')
        faits[f'{cle}_{s}_version'] = avant
    paquets = {c: nom for c, nom in paquets.items() if c.rsplit('_', 1)[1] in jeu.get('systemes', ('windows', 'linux', 'android'))}
    manquants = [f for f in [jeu['depot'] / 'dist' / p for p in paquets.values()]
                 + [jeu['captures'] / f'{i}.png' for i in jeu['images']]
                 + [jeu['depot'] / n for n in [jeu.get('navigateur')] if n] if not f.is_file()]
    if manquants:
        sys.exit(f"generer : {jeu['nom']} — fichiers absents (README.md, « Les jeux offerts ») :\n  "
                 + '\n  '.join(map(str, manquants)))
    dest = PUBLIC / 'telechargements'
    dest.mkdir(exist_ok=True)
    for c, nom in paquets.items():
        shutil.copyfile(jeu['depot'] / 'dist' / nom, dest / nom)
        faits[c] = nom
        faits[c + '_poids'] = f'{(dest / nom).stat().st_size / 1e6:.1f}'.replace('.', ',') + ' Mo'
    if jeu.get('navigateur'):
        page = PUBLIC / f'{cle}-jouer.html'
        # La copie en ligne compte ses ouvertures ; celle du dépôt du jeu, qui marche sans internet, n'appelle personne.
        texte = (jeu['depot'] / jeu['navigateur']).read_text(encoding='utf-8')
        if texte.count('</body>') != 1:
            sys.exit(f"generer : {jeu['nom']} — la page du navigateur n'a plus une seule fin </body>, où mettre le compteur")
        page.write_text(texte.replace('</body>', COMPTEUR + '</body>'), encoding='utf-8')
        faits[f'{cle}_navigateur_poids'] = f'{page.stat().st_size / 1e6:.1f}'.replace('.', ',') + ' Mo'
    for src in jeu['images']:
        tampon = io.BytesIO()
        Image.open(jeu['captures'] / f'{src}.png').convert('RGB').save(tampon, 'WEBP', quality=90, method=6)
        captures[f'{cle}-{src}.webp'] = servir(tampon.getvalue(), PUBLIC / 'captures', f'{cle}-{src}', 'webp')
    return carte_partage(jeu['captures'] / 'jeu.png', *jeu['carte'], cle)


def empreinter(corps: str, servies: dict, nom: str, racine: str) -> str:
    """Remplace `{{RACINE}}captures/x.webp` par l'adresse empreinte.

    Une capture citée par la page et que rien n'a publiée ARRÊTE la
    génération : une image cassée ne se voit qu'une fois en ligne.
    """
    def remplacer(m):
        if m.group(1) not in servies:
            sys.exit(f"generer : {nom} cite captures/{m.group(1)}, que rien ne publie "
                     f"— l'ajouter à IMAGES ou CLIPS.")
        return racine + servies[m.group(1)]
    return re.sub(r'\{\{RACINE\}\}captures/([\w.-]+\.(?:webp|mp4))', remplacer, corps)


# --- VerdierCAM : version et familles ------------------------------------
# LE RANGEMENT EN GROUPES est la seule chose écrite ici. Une famille nouvelle
# que ce tableau ne range nulle part ARRÊTE la génération : sinon elle
# manquerait à la page sans que personne ne le voie.
GROUPES = [
    ('Découper et évider', ['Profile', 'Pocket', 'Facing', 'Slot', 'Finish']),
    ('Percer et fileter', ['Drill', 'Helical', 'ThreadMill']),
    ('Graver', ['Engrave', 'VCarve', 'Deburr', 'PhotoV', 'Texture']),
    # Autour de l'axe (19/11/2026, le 4e axe dans la 1.0) : un volume tourné autour de l'axe A, comme la révolution.
    ('Volumes et reliefs', ['Roughing3D', 'Moulding', 'Revolution', 'AutourDeLAxe']),
    ('Usiner les deux faces', ['Dowels', 'Fence']),
]
# LES FAMILLES EXPÉRIMENTALES, tues par la page (15/10/2026, Christophe : « pas de laser », « pas d'expérimental pour
# le moment ») : le marquage et la découpe laser (cam/Operation.h, EstLaser) sont un chantier, pas ce qu'on vend. Elles
# ne comptent pas dans le nombre de familles. Une famille nouvelle qui n'est ni rangée ni tue arrête toujours tout.
# Elles se LISENT dans le corps de EstLaser (« OperationFamily::X ») : une famille laser ajoutée au logiciel (LaserFill,
# puis LaserTest le même jour) n'arrête plus la génération. Si EstLaser devient illisible, on retombe sur les trois connues.
MASQUEES_CONNUES = {'Laser', 'LaserCut', 'LaserFill'}


def familles_laser(texte: str) -> set:
    m = re.search(r'bool\s+EstLaser\s*\([^)]*\)\s*\{(.*?)\}', texte, re.S)
    return set(re.findall(r'OperationFamily::(\w+)', m.group(1))) if m else set(MASQUEES_CONNUES)


def faits_verdiercam() -> dict:
    """Version et familles d'opérations, lues dans le dépôt du logiciel."""
    m = re.search(r'project\(\s*\w+\s+VERSION\s+([\d.]+)',
                  chemins.VERDIERCAM_CMAKE.read_text(encoding='utf-8'))
    if not m:
        sys.exit(f"generer : pas de VERSION dans {chemins.VERDIERCAM_CMAKE}")

    texte = chemins.VERDIERCAM_OPERATION.read_text(encoding='utf-8')

    def corps_fonction(nom):
        debut = texte.index(nom)
        return texte[debut:texte.index('\n}\n', debut)]

    motif = r'case OperationFamily::(\w+):\s*return "([^"]+)";'
    noms = dict(re.findall(motif, corps_fonction('FamilyLabel(')))
    # Une bulle longue s'écrit en plusieurs morceaux (« … : "\n "… ») : ils se recollent (22/10/2026, Finitions).
    phrases = {f: ''.join(re.findall(r'"([^"]*)"', morceaux))
               for f, morceaux in re.findall(r'case OperationFamily::(\w+):\s*return\s*((?:"[^"]*"\s*)+);',
                                             corps_fonction('FamilyTip('))}
    faites = re.findall(r'OperationFamily::(\w+)', corps_fonction('FamilyIsImplemented('))
    if not noms or not faites:
        sys.exit(f"generer : familles illisibles dans {chemins.VERDIERCAM_OPERATION}")
    masquees = familles_laser(texte)
    faites = [f for f in faites if f not in masquees]

    oubliees = sorted(set(faites) - {f for _, fam in GROUPES for f in fam})
    if oubliees:
        sys.exit(f"generer : famille(s) sans groupe : {', '.join(oubliees)} "
                 f"— les ranger dans GROUPES.")

    # Trois phrases commencent par le nom de leur famille (« Moulure : deux
    # formes… ») : sous ce même nom en gras, il se lirait deux fois.
    for f, nom_f in noms.items():
        if f in phrases and phrases[f].startswith(nom_f):
            reste = phrases[f][len(nom_f):].lstrip(' :')
            phrases[f] = reste[:1].upper() + reste[1:]

    blocs = []
    for titre, familles in GROUPES:
        lignes = [f'<li><b>{html.escape(noms[f], quote=False)}</b>'
                  f'{html.escape(phrases[f], quote=False)}.</li>'
                  for f in familles if f in faites]
        if lignes:
            blocs.append(f'<div class="groupe">\n  <h3>{html.escape(titre)}</h3>\n'
                         '  <ul>\n    ' + '\n    '.join(lignes) + '\n  </ul>\n</div>')
    essai = re.search(r'kJoursEssai\s*=\s*(\d+)', chemins.VERDIERCAM_LICENCE.read_text(encoding='utf-8'))
    if not essai:
        sys.exit(f"generer : pas de kJoursEssai dans {chemins.VERDIERCAM_LICENCE}")
    return {'version': m.group(1), 'familles': str(len(set(faites))),
            'liste_familles': '\n'.join(blocs), 'essai': essai.group(1),
            **pieces_en_html(), **nouveautes_en_html(), **performances_en_html()}


# --- Les performances ------------------------------------------------------
# LE BANC D'ESSAI DES TROIS MACHINES DE L'ATELIER (26/10/2026, Christophe : « on pourra mettre ça sur le site internet,
# avec les 3 configurations différentes ») : docs/performances.json du logiciel, écrit par outils/banc/resumer.py — les
# machines, les essais et leurs médianes. Rien n'est recopié ici : le tableau, la version et le jour se lisent là.
def en_mots_fr(nombre: float, unite: str) -> str:
    """« 0,12 s », « 4,5 s », « 15 s », « 35 ms » : deux chiffres qui comptent, la virgule française."""
    if unite == 'ms':
        texte = f'{nombre:.0f}'
    elif nombre < 1:
        texte = f'{nombre:.2f}'
    elif nombre < 10:
        texte = f'{nombre:.1f}'
    else:
        texte = f'{nombre:.0f}'
    return texte.replace('.', ',') + '\u202f' + unite


def duree_usinage_fr(secondes: float) -> str:
    """« 5 min », « 29 min », « 2 h 03 », « 8 h 25 » : la durée d'usinage d'un essai du banc."""
    minutes = round(secondes / 60)
    if minutes < 60:
        return f'{max(minutes, 1)}\u00a0min'
    return f'{minutes // 60}\u00a0h\u00a0{minutes % 60:02d}'


def performances_en_html() -> dict:
    banc = json.loads(chemins.VERDIERCAM_PERFORMANCES.read_text(encoding='utf-8'))
    machines, essais = banc.get('machines', []), banc.get('essais', [])
    if not machines or not essais:
        sys.exit(f"generer : {chemins.VERDIERCAM_PERFORMANCES} sans machine ou sans essai — relancer outils/banc/resumer.py")
    # UNE MACHINE D'AVANT (18/11/2026, Christophe : « met à jour le site […] avec les nouvelles performances sur raspberry
    # pi 5 ») : le même Pi mesuré par une version plus ancienne, en gris à côté ; un essai qu'il n'avait pas est « — ».
    classe = lambda m: ' class="avant"' if m.get('avant') else ''
    tete = ''.join(f'<th scope="col"{classe(m)}>{html.escape(m["nom"])}</th>' for m in machines)
    lignes = []
    for e in essais:
        valeur = lambda v: '—' if v is None else en_mots_fr(v, e['unite'])
        cases = ''.join(f'<td{classe(m)}>{valeur(e["valeurs"].get(m["id"]))}</td>' for m in machines)
        # LA DURÉE D'USINAGE À CÔTÉ (18/11/2026, Christophe : « on a des chiffres, mais on ne sait pas trop à quoi ça
        # correspond ») : ce que la machine met à usiner ce que chaque machine vient de calculer.
        usinage = f' — la machine l\'usine en {duree_usinage_fr(e["usinage_s"])}' if e.get('usinage_s') else ''
        lignes.append(f'<tr><th scope="row">{html.escape(e["nom"])}<span>{html.escape(e["detail"])}{usinage}</span></th>{cases}</tr>')
    tableau = ('<div class="banc"><table>\n  <thead><tr><th scope="col">Essai</th>' + tete + '</tr></thead>\n  <tbody>\n    '
               + '\n    '.join(lignes) + '\n  </tbody>\n</table></div>')
    fiches = '\n'.join(f'<li{classe(m)}><b>{html.escape(m["nom"])}</b>{html.escape(m["description"])}</li>' for m in machines)
    a, mo, j = (int(x) for x in banc['date'].split('-'))
    return {'tableau_performances': tableau, 'machines_performances': f'<ul class="banc-machines">\n{fiches}\n</ul>',
            'version_banc': html.escape(banc['version']), 'date_banc': f'{j}{"er" if j == 1 else ""} {MOIS_FR[mo - 1]} {a}'}


# --- Les pièces paramétriques --------------------------------------------
# Le catalogue du configurateur (15/10/2026) : pieces.json, écrit par la construction du cœur WebAssembly
# (outils/construire-wasm.sh du logiciel) — les pièces COMMITÉES de ressources/pieces, nom, description et thème lus
# par le logiciel lui-même, dans l'ordre de sa galerie. Rien n'est recopié ici : ni le nombre, ni les thèmes, ni les noms.
# LA PAGE « PIÈCES » (16/10/2026, Christophe : « un screenshot de chaque pièce […] avec le nom de la pièce ; ça me
# permettra aussi de la voir pour valider ») : la capture de chaque pièce finie, simulée dans le vrai logiciel par
# outils/capturer-pieces.sh, rangée par thème dans l'ordre de la galerie. Une pièce sans capture est dite, pas cachée.
LARGEUR_PIECE = 720


def images_des_pieces(pieces: list) -> dict:
    """Écrit les captures des pièces dans public/captures/pieces/ ; rend {id : chemin servi}."""
    from PIL import Image

    cible = PUBLIC / 'captures' / 'pieces'
    servies, manquantes = {}, []
    for p in pieces:
        f = chemins.CAPTURES_PIECES / f"{p['id']}.png"
        if not f.is_file():
            manquantes.append(p['id'])
            continue
        im = Image.open(f).convert('RGB')
        if im.width > LARGEUR_PIECE:
            im = im.resize((LARGEUR_PIECE, round(im.height * LARGEUR_PIECE / im.width)), Image.LANCZOS)
        tampon = io.BytesIO()
        im.save(tampon, 'WEBP', quality=86, method=6)
        servies[p['id']] = (servir(tampon.getvalue(), cible, p['id'], 'webp'), im.width, im.height)
    if manquantes:
        print(f"  ! {len(manquantes)} pièce(s) sans capture — relancer outils/capturer-pieces.sh : {', '.join(manquantes)}")
    return servies


def galerie_des_pieces(pieces: list, themes: list) -> str:
    images = images_des_pieces(pieces)
    sections = []
    for t in themes:
        cartes = []
        for p in (p for p in pieces if p['theme'] == t):
            nom, lien = html.escape(p['nom'], quote=False), f'{{{{RACINE}}}}configurateur/#{html.escape(p["id"])}'
            if p['id'] in images:
                src, l, h = images[p['id']]
                vue = (f'<img src="{{{{RACINE}}}}{src}" alt="{html.escape(p["nom"])}, usinée dans la simulation de VerdierCAM" '
                       f'width="{l}" height="{h}" loading="lazy">')
            else:
                vue = '<span class="sans-capture">capture à venir</span>'
            cartes.append(f'<figure class="carte-piece" id="{html.escape(p["id"])}">\n'
                          f'      <a class="vue-piece" href="{lien}">{vue}</a>\n'
                          f'      <figcaption><b>{nom}</b><span>{html.escape(p["description"], quote=False)}</span>\n'
                          f'        <a href="{lien}">Régler dans le configurateur →</a></figcaption>\n'
                          f'    </figure>')
        ancre = re.sub(r'[^a-z0-9]+', '-', t.lower().translate(str.maketrans('àâçéèêëîïôûùü', 'aaceeeeiiouuu'))).strip('-')
        sections.append(f'<section class="theme-pieces" id="{ancre}">\n  <h2>{html.escape(t)} '
                        f'<span>{sum(1 for p in pieces if p["theme"] == t)}</span></h2>\n  <div class="galerie-pieces">\n    '
                        + '\n    '.join(cartes) + '\n  </div>\n</section>')
    return '\n'.join(sections)


def pieces_en_html() -> dict:
    pieces = json.loads((chemins.CONFIGURATEUR / 'pieces.json').read_text(encoding='utf-8'))['pieces']
    if not pieces:
        sys.exit("generer : pieces.json du configurateur sans pièce — relancer outils/construire-wasm.sh")
    themes = []
    for p in pieces:
        if p['theme'] not in themes:
            themes.append(p['theme'])
    blocs = []
    for t in themes:
        lignes = [f'<li><a href="{{{{RACINE}}}}configurateur/#{html.escape(p["id"])}" '
                  f'title="{html.escape(p["description"])}">{html.escape(p["nom"], quote=False)}</a></li>'
                  for p in pieces if p['theme'] == t]
        blocs.append(f'<div class="groupe">\n  <h3>{html.escape(t)}</h3>\n  <ul>\n    '
                     + '\n    '.join(lignes) + '\n  </ul>\n</div>')
    # Les thèmes en toutes lettres, séparés par des virgules seules : « décoration et cadeaux et électronique… » se lirait mal.
    nommes = [t for t in themes if t != 'Autres']
    return {'pieces': str(len(pieces)), 'themes_pieces': str(len(nommes)),
            'themes_pieces_en_mots': ', '.join(t[:1].lower() + t[1:] for t in nommes),
            'liste_pieces': '\n'.join(blocs), 'galerie_pieces': galerie_des_pieces(pieces, themes),
            'sommaire_pieces': ' · '.join(
                f'<a href="#{re.sub(r"[^a-z0-9]+", "-", t.lower().translate(str.maketrans("àâçéèêëîïôûùü", "aaceeeeiiouuu"))).strip("-")}">'
                f'{html.escape(t)}</a>' for t in themes)}


# --- Les nouveautés ------------------------------------------------------
# Le TEXTE est écrit à la main dans site/nouveautes.json (raconté pour qui usine) ;
# les NUMÉROS DE VERSION de chaque jour se lisent dans l'historique du logiciel :
# chaque commit y monte le dernier chiffre du CMakeLists. Un jour annoncé que
# l'historique ne connaît pas arrête tout ; un jour de l'historique, postérieur au
# premier raconté et sans entrée, est seulement signalé.
JOURS_FR = ['lundi', 'mardi', 'mercredi', 'jeudi', 'vendredi', 'samedi', 'dimanche']
MOIS_FR = ['janvier', 'février', 'mars', 'avril', 'mai', 'juin', 'juillet', 'août',
           'septembre', 'octobre', 'novembre', 'décembre']


def versions_par_jour() -> dict:
    """{'2026-10-11': ['0.9.270', …]} — les versions posées ce jour-là dans le CMakeLists."""
    sortie = subprocess.run(
        ['git', '-C', str(chemins.VERDIERCAM), 'log', '-p', '--date=short', '--format=JOUR %ad',
         '--', 'CMakeLists.txt'], capture_output=True, text=True, check=True).stdout
    jours, jour = {}, None
    for ligne in sortie.splitlines():
        if ligne.startswith('JOUR '):
            jour = ligne[5:]
            continue
        v = re.match(r'\+project\(\s*\w+\s+VERSION\s+([\d.]+)', ligne)
        if v and jour:
            jours.setdefault(jour, set()).add(v.group(1))
    cle = lambda v: tuple(int(x) for x in v.split('.'))
    return {j: sorted(vs, key=cle) for j, vs in jours.items()}


def nouveautes_en_html() -> dict:
    from datetime import date
    entrees = json.loads((SITE / 'nouveautes.json').read_text(encoding='utf-8'))['jours']
    versions = versions_par_jour()
    racontes = {e['date'] for e in entrees}
    inconnus = sorted(racontes - set(versions))
    if inconnus:
        sys.exit(f"generer : nouveautes.json — jour(s) sans version dans l'historique : {', '.join(inconnus)}")
    oublies = sorted(j for j in versions if j > min(racontes) and j not in racontes)
    if oublies:
        print(f"  ! nouveautés : {len(oublies)} jour(s) de travail non raconté(s) dans "
              f"site/nouveautes.json : {', '.join(oublies)}")
    blocs, recents = [], []
    for e in sorted(entrees, key=lambda e: e['date'], reverse=True):
        d = date.fromisoformat(e['date'])
        vs = versions[e['date']]
        plage = vs[0] if len(vs) == 1 else f'{vs[0]} à {vs[-1]}'
        points = '\n'.join(f'      <li>{html.escape(p, quote=False)}</li>' for p in e['points'])
        # Des captures, en fin de journée (clé « images » : [[capture, légende], …]) — rien d'autre que des captures publiées.
        figures = ''.join(
            f'\n    <figure class="capture journee-capture"><div class="fenetre"><img src="{{{{RACINE}}}}captures/{c}" '
            f'width="1920" height="1080" loading="lazy" alt="{html.escape(l)}"></div>'
            f'<figcaption>{html.escape(l, quote=False)}</figcaption></figure>' for c, l in e.get('images', []))
        # … ET UNE VIDÉO YOUTUBE (clé « video » : [identifiant, capture, titre] — 21/10/2026, le filetage) : comme sur
        # l'accueil, une capture d'ici et un bouton ; YouTube ne se charge qu'au clic (verdiercam.js).
        if e.get('video'):
            ident, capture, titre = e['video']
            figures += (f'\n    <div class="video-yt journee-video" data-youtube="{html.escape(ident)}">'
                        f'<a class="video-yt-lien" href="https://youtu.be/{html.escape(ident)}">'
                        f'<img src="{{{{RACINE}}}}captures/{capture}" width="1920" height="1080" loading="lazy" '
                        f'alt="Image d\'attente de la vidéo « {html.escape(titre)} », capture de VerdierCAM">'
                        f'<span class="video-yt-lecture" aria-hidden="true"></span>'
                        f'<span class="video-yt-titre">{html.escape(titre, quote=False)} <small>— lire la vidéo</small></span>'
                        f'</a></div>')
        blocs.append(
            f'<article class="journee apparait" id="j{e["date"]}">\n'
            f'  <div class="journee-quand">\n'
            f'    <time datetime="{e["date"]}">{JOURS_FR[d.weekday()]} {d.day} {MOIS_FR[d.month - 1]}</time>\n'
            f'    <span class="journee-version">{plage}</span>\n'
            f'  </div>\n'
            f'  <div class="journee-texte">\n'
            f'    <h2>{html.escape(e["titre"], quote=False)}</h2>\n'
            f'    <ul>\n{points}\n    </ul>{figures}\n'
            f'  </div>\n'
            f'</article>')
        if len(recents) < 3:
            recents.append(
                f'<li><a href="{{{{RACINE}}}}nouveautes.html#j{e["date"]}">'
                f'<time datetime="{e["date"]}">{d.day} {MOIS_FR[d.month - 1]}</time>'
                f'<span class="recent-version">{plage}</span>'
                f'<b>{html.escape(e["titre"], quote=False)}</b></a></li>')
    # L'avancement en un chiffre : les versions posées depuis le premier jour raconté.
    depuis = min(racontes)
    nb = sum(len(vs) for j, vs in versions.items() if j >= depuis)
    d0 = date.fromisoformat(depuis)
    return {'nouveautes': '\n'.join(blocs),
            'nouveautes_recentes': '\n'.join(recents),
            'versions_depuis': str(nb),
            'depuis': f'{d0.day}{"er" if d0.day == 1 else ""} {MOIS_FR[d0.month - 1]}'}


def injecter_verdiercam(texte: str, faits: dict, nom: str) -> str:
    """Remplace les {{verdiercam.xxx}}. Une clé inconnue arrête tout."""
    inconnues = sorted(set(re.findall(r'\{\{verdiercam\.(\w+)\}\}', texte)) - set(faits))
    if inconnues:
        sys.exit(f"generer : {nom} — clé(s) verdiercam inconnue(s) : {', '.join(inconnues)}")
    return re.sub(r'\{\{verdiercam\.(\w+)\}\}', lambda m: faits[m.group(1)], texte)


# --- L'oiseau qui se dessine ---------------------------------------------
# Le logo, LU dans les ressources du logiciel et collé dans la page : ses
# traits deviennent le parcours d'une fraise (style/verdiercam.js). Sans
# script, ou quand le visiteur a demandé moins d'animations, il s'affiche
# simplement entier : l'animation n'est posée que par le script.
def oiseau_en_ligne() -> str:
    s = chemins.VERDIERCAM_LOGO.read_text(encoding='utf-8')
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    m = re.search(r'<svg[^>]*viewBox="([^"]+)"[^>]*>(.*)</svg>', s, re.S)
    if not m or '<path' not in m.group(2):
        sys.exit(f"generer : logo illisible — {chemins.VERDIERCAM_LOGO}")
    vue, dedans = m.group(1), m.group(2).strip()
    # Les traits deviennent des passes ; le plein se pose à la fin.
    dedans = re.sub(r'<path (d="[^"]*"/>)', r'<path class="passe" \1', dedans)
    dedans = re.sub(r'<path (d="[^"]*" fill=)', r'<path class="plein" \1', dedans)
    # La fraise et ses rapides vivent DANS le groupe transformé : mêmes
    # coordonnées que les traits, getPointAtLength les y place sans calcul.
    # r="20" (17/12/2026, nouveau logo de Christophe) : l'échelle du repère intérieur passe de 0,39 à
    # 0,26 (traits plus grands dans la boîte de 256), donc un même rayon y paraîtrait plus petit à
    # l'écran ; 20 rend la fraise à la même taille affichée qu'avec l'ancien logo (r="13").
    dernier = dedans.rfind('</g>')
    dedans = (dedans[:dernier] + '<path class="rapide" d="M0 0"/>'
              '<circle class="fraise" r="20" cx="0" cy="0"/>' + dedans[dernier:])
    return (f'<svg class="oiseau" viewBox="{vue}" role="img" '
            f'aria-label="L\'oiseau de VerdierCAM">{dedans}</svg>')


# --- Le tracé de la pièce ------------------------------------------------
# 21/10/2026 : en tête de l'accueil, le parcours de fraise d'une pièce du catalogue (chemins.TRACE_PIECE), dessiné
# depuis SON G-code exporté par le vrai logiciel (outils/exporter-trace.sh), puis la pièce découpée (site/trace_piece.py).
# Le nom de la pièce se lit dans le catalogue du configurateur, la version et le nombre de lignes dans le G-code.
DUREE_TRACE = 7.0   # secondes, du premier coup de fraise à la pièce


def trace_en_ligne(version_site: str) -> str:
    import trace_piece as tracer
    pieces = json.loads((chemins.CONFIGURATEUR / 'pieces.json').read_text(encoding='utf-8'))['pieces']
    piece = next((p for p in pieces if p['id'] == chemins.TRACE_PIECE), None)
    if not piece:
        sys.exit(f"generer : la pièce du tracé « {chemins.TRACE_PIECE} » n'est plus au catalogue — chemins.TRACE_PIECE")
    nom = piece['nom'][:1].lower() + piece['nom'][1:]
    try:
        r = tracer.svg(chemins.TRACE_GCODE.read_text(encoding='utf-8'), DUREE_TRACE,
                       f"Le parcours de la fraise sur un {nom}, tiré du G-code réel, puis la pièce découpée")
    except ValueError as e:
        sys.exit(f"generer : tracé illisible ({e}) — {chemins.TRACE_GCODE}")
    if r['version'] != version_site:
        nombres = lambda v: tuple(int(x) for x in v.split('.')) if v else ()
        print(f"  ! tracé : G-code écrit par la {r['version'] or '?'}, le site annonce la {version_site}"
              + (" — relancer outils/exporter-trace.sh" if nombres(r['version']) < nombres(version_site) else ""))
    lignes = f"{r['lignes']:,}".replace(',', '\u202f')
    print(f"  tracé          {chemins.TRACE_GCODE.name}, {r['lignes']} lignes, {len(r['svg']) // 1024} Ko")
    return (f'<figure class="trace">\n{r["svg"]}\n'
            f'  <figcaption>Le vrai parcours de la fraise : un {html.escape(nom, quote=False)} du catalogue, '
            f'{lignes} lignes de G-code. <a href="{{{{RACINE}}}}configurateur/#{html.escape(piece["id"])}">'
            f'Le régler →</a></figcaption>\n</figure>')


# --- La carte de partage -------------------------------------------------
# 1200 × 630, ce que Facebook, Mastodon et LinkedIn attendent. En JPEG : le
# robot de Facebook ne lit pas le WebP.
def carte_partage(image: Path = None, boite: tuple = None, titre: str = '', ligne: str = '', nom: str = 'carte') -> str:
    """La vignette 1200 × 630 qu'affichent Facebook et les autres au partage d'un lien : une capture, un bandeau
    clair, « VerdierCAM » et une ligne. Sans argument : celle du site ; le mode d'emploi a la sienne."""
    from PIL import Image, ImageDraw, ImageFont
    L, H, bandeau = 1200, 630, 116
    if image is None:
        src, boite = RECADRAGE_CARTE
        image = chemins.CAPTURES / f'{src}.png'
    carte = Image.new('RGB', (L, H), (255, 255, 255))
    im = Image.open(image).convert('RGB').crop(boite)
    im = im.resize((L, round(im.height * L / im.width)), Image.LANCZOS)
    haut = (im.height - (H - bandeau)) // 2
    carte.paste(im.crop((0, haut, L, haut + H - bandeau)), (0, 0))
    d = ImageDraw.Draw(carte)
    # Le style « plan » (20/11/2026) : un cartouche blanc sous un filet noir, le titre en Plex étroite.
    d.rectangle([(0, H - bandeau), (L, H)], fill=(255, 255, 255))
    d.line([(0, H - bandeau), (L, H - bandeau)], fill=(17, 17, 17), width=2)
    gras = ImageFont.truetype(str(POLICES_SITE / 'IBMPlexSansCondensed-SemiBold.ttf'), 50)
    texte = ImageFont.truetype(str(POLICES_SITE / 'IBMPlexMono-Regular.ttf'), 22)
    d.text((44, H - bandeau + 12), "Verdier", font=gras, fill=(17, 17, 17))
    x = 44 + d.textlength("Verdier", font=gras)
    d.text((x, H - bandeau + 12), "CAM", font=gras, fill=(181, 74, 0))
    if titre:
        d.text((x + d.textlength("CAM", font=gras) + 18, H - bandeau + 12), titre, font=gras, fill=(17, 17, 17))
    d.text((46, H - bandeau + 76), ligne or "CAO/FAO pour défonceuse CNC  ·  verdiercam.fr",
           font=texte, fill=(94, 94, 94))
    tampon = io.BytesIO()
    carte.save(tampon, 'JPEG', quality=88, optimize=True)
    return servir(tampon.getvalue(), PUBLIC / 'partage', nom, 'jpg')


# --- Les pages -----------------------------------------------------------
def remplir(gabarit: str, valeurs: dict, nom: str) -> str:
    for cle, valeur in valeurs.items():
        gabarit = gabarit.replace('{{' + cle + '}}', valeur)
    reste = re.findall(r'\{\{[^}]*\}\}', gabarit)
    if reste:
        sys.exit(f"generer : {nom} — marque(s) non remplie(s) : {', '.join(sorted(set(reste)))}")
    return gabarit



def surcouche(nom: str, polices: dict) -> str:
    """LES SURCOUCHES « PLAN » (20/11/2026) : le mode d'emploi et le configurateur viennent d'ailleurs avec leur propre
    feuille ; le site pose après elle style/<nom>.css — les polices du site (adresses depuis la racine : les deux vivent
    dans un sous-dossier), l'encre noire, les cadres au trait. Rend l'adresse servie, depuis la racine."""
    css = (STYLE / f'{nom}.css').read_text(encoding='utf-8')
    for marque, chemin in polices.items():
        css = css.replace('{{' + marque + '}}', '/' + chemin)
    reste = re.findall(r'\{\{[^}]*\}\}', css)
    if reste:
        sys.exit(f"generer : style/{nom}.css — marque(s) non remplie(s) : {', '.join(sorted(set(reste)))}")
    return servir(css.encode('utf-8'), PUBLIC / 'style', nom, 'css')


def bandeau_autre_langue() -> str:
    """LE BANDEAU DES AUTRES LANGUES, HORS GABARIT (02/12/2026, Christophe : « Oui, ajoute-le ») : le mode d'emploi et
    le configurateur ne passent pas par gabarits/page.html et ne chargent ni la feuille ni le script du site. Les deux
    phrases se LISENT dans le gabarit (une seule écriture), et partent avec leur style et leur script, posés sur place.
    Même règle que verdiercam.js : la première langue du navigateur décide ; en français, rien."""
    gabarit = (GABARITS / 'page.html').read_text(encoding='utf-8')
    m = re.search(r'<div class="autre-langue" hidden>.*?</div>', gabarit, re.S)
    if not m:
        sys.exit("generer : le bandeau « autre-langue » n'est plus dans gabarits/page.html")
    bloc = blocs_de_vente(m.group(0), bool(lire_editeur().get('vente_ouverte'))).replace('{{RACINE}}', '/')
    if '{{' in bloc:
        sys.exit("generer : le bandeau « autre-langue » porte une marque que les pages hors gabarit ne remplissent pas")
    return ('<style>.autre-langue{background:#111111;color:#ffffff}'
            '.autre-langue p{margin:0;padding:10px 20px;font-size:.95rem;line-height:1.45}'
            '.autre-langue b{font-weight:600}'
            '.autre-langue a{color:#ff8a2b;font-weight:600;white-space:nowrap}</style>\n'
            + bloc + '\n'
            "<script>(function(){var b=document.querySelector('.autre-langue');if(!b)return;"
            "var l=String((navigator.languages&&navigator.languages[0])||navigator.language||'').slice(0,2).toLowerCase();"
            "var p=/^[a-z]{2}$/.test(l)&&l!=='fr'?b.querySelector('p[lang=\"'+l+'\"]'):null;"
            "if(p){p.hidden=false;b.hidden=false;}})();</script>")


def publier_mode_emploi(favicon: str, plan: str) -> None:
    """LE MODE D'EMPLOI (21/10/2026) : la version web du manuel (chemins.MODE_EMPLOI), recopiée sous /mode-emploi/. Sa
    page garde son propre habit ; on y ajoute seulement le chemin du retour vers le site, l'adresse canonique,
    l'oiseau de l'onglet et le compteur de l'atelier. Une marque introuvable arrête la génération : le gabarit du manuel a changé."""
    dest = PUBLIC / 'mode-emploi'
    shutil.copytree(chemins.MODE_EMPLOI, dest)
    page = dest / 'index.html'
    texte = page.read_text(encoding='utf-8')
    # LA VIGNETTE DE PARTAGE (21/10/2026, Christophe : « fais en sorte que l'on ait une vignette sur le post ») : sans
    # og:image, Facebook montrait un lien sans image. La description reprend celle du manuel (sa version y est).
    m = re.search(r'<meta name="description" content="([^"]*)">', texte)
    if not m:
        sys.exit(f"generer : mode d'emploi — pas de <meta name=\"description\"> dans {page}")
    carte = carte_partage(chemins.MODE_EMPLOI_VIGNETTE, (0, 0, 2160, 925), "· Mode d’emploi",
                          "Chaque atelier, chaque bouton, chaque réglage  ·  verdiercam.fr", 'mode-emploi')
    url = f"https://{DOMAINE}/mode-emploi/"
    partage = ''.join(f'\n<meta property="{k}" content="{html.escape(v)}">' for k, v in (
        ('og:type', 'website'), ('og:site_name', 'VerdierCAM'), ('og:locale', 'fr_FR'),
        ('og:title', "VerdierCAM — le mode d’emploi complet"), ('og:description', html.unescape(m.group(1))),
        ('og:url', url), ('og:image', f"https://{DOMAINE}/{carte}"), ('og:image:type', 'image/jpeg'),
        ('og:image:width', '1200'), ('og:image:height', '630'),
        ('og:image:alt', "VerdierCAM, mode d’emploi : l’écran du logiciel en simulation"))) \
        + '\n<meta name="twitter:card" content="summary_large_image">'
    ajouts = [
        ('<span class="doc">Mode d’emploi complet</span>',
         '<span class="doc"><a href="/">verdiercam.fr</a> › Mode d’emploi</span>'),
        ('</title>', f'</title>\n<link rel="canonical" href="https://{DOMAINE}/mode-emploi/">'
                     f'\n<link rel="icon" href="/{favicon}" type="image/svg+xml">' + partage),
        # Le style « plan » du site (20/11/2026), posé après la feuille du manuel.
        ('</head>', f'<link rel="stylesheet" href="/{plan}">\n</head>'),
        # Le bandeau des autres langues, sous la barre du manuel (qui reste collée en haut quand on descend).
        ('</header>\n<div class="voile" id="voile"></div>',
         '</header>\n' + bandeau_autre_langue() + '\n<div class="voile" id="voile"></div>'),
        ('</body>', COMPTEUR + '</body>'),
    ]
    for avant, apres in ajouts:
        if texte.count(avant) != 1:
            sys.exit(f"generer : mode d'emploi — marque « {avant} » introuvable ou multiple dans {page}")
        texte = texte.replace(avant, apres)
    page.write_text(texte, encoding='utf-8')
    images = len(list((dest / 'images').glob('*.webp')))
    print(f"  mode-emploi/   {page.stat().st_size // 1024} Ko + {images} images")


def empreinte_configurateur(dossier: Path, plan: str, barre: str, script: str) -> None:
    """L'EMPREINTE DU CONFIGURATEUR (16/10/2026, Christophe : « je ne vois pas la 3D sur mon navigateur » — GitHub Pages
    laisse le navigateur garder un fichier 10 minutes : la page neuve tournait avec l'ancien configurateur.js). Comme
    les images, nommées par l'empreinte de leur contenu : les adresses de index.html (style.css, configurateur.js,
    vue3d.js…) reçoivent « ?v=<empreinte> », calculée sur TOUT le dossier ; configurateur.js la reporte sur ce qu'il
    charge ensuite (le travailleur, le cœur WebAssembly, la liste et les pièces). Une version neuve change toutes les
    adresses : le cache ne sert plus l'ancienne. Une page sans aucune adresse à marquer arrête la génération."""
    h = hashlib.sha256()
    for f in sorted(p for p in dossier.rglob('*') if p.is_file() and p.name != 'index.html'):
        h.update(str(f.relative_to(dossier)).encode('utf-8'))
        h.update(f.read_bytes())
    v = h.hexdigest()[:12]
    page = dossier / 'index.html'
    texte = page.read_text(encoding='utf-8')
    marque, n = re.subn(r'((?:src|href)=")([\w.-]+\.(?:js|css))(")', rf'\g<1>\g<2>?v={v}\g<3>', texte)
    if n == 0 or 'configurateur.js?v=' not in marque:
        sys.exit("generer : configurateur/index.html sans script à marquer de son empreinte — la page a changé ?")
    # Le style « plan » du site (20/11/2026), posé après la feuille du configurateur.
    if marque.count('</head>') != 1:
        sys.exit("generer : configurateur/index.html — « </head> » introuvable ou multiple")
    marque = marque.replace('</head>', f'<link rel="stylesheet" href="/{plan}">\n</head>')
    # Le bandeau des autres langues, sous l'en-tête.
    if marque.count('</header>') != 1:
        sys.exit("generer : configurateur/index.html — « </header> » introuvable ou multiple")
    marque = marque.replace('</header>', '</header>\n' + bandeau_autre_langue())
    # LA BARRE DU SITE (22/12/2026, Christophe : « je n'ai plus le menu du haut ») : on arrive au configurateur par la
    # barre du site, et on y perdait le menu. Son en-tête à lui (le logo et le titre) cède la place à la barre du site ;
    # le titre reste pour les lecteurs d'écran. Le script du site la fait se replier en « Menu » sous 900 px.
    entete = re.findall(r'<header class="entete">.*?</header>', marque, re.S)
    if len(entete) != 1:
        sys.exit("generer : configurateur/index.html — « <header class=\"entete\"> » introuvable ou multiple")
    titre = re.search(r'<h1>(.*?)</h1>', entete[0], re.S)
    if not titre:
        sys.exit("generer : configurateur/index.html — pas de <h1> dans son en-tête")
    marque = marque.replace(entete[0], barre + f'\n<h1 class="titre-cache">{titre.group(1)}</h1>')
    marque = marque.replace('</body>', f'<script src="/{script}" defer></script>\n</body>')
    page.write_text(marque, encoding='utf-8')


def verifier_versions_signees(fichier: Path, version_publiee: str) -> str:
    """Le texte de la liste signée, vérifié par outils/versions.py du logiciel (la clé publique de son dépôt) ; arrête la
    génération si la signature ne se vérifie pas, ou si sa version la plus récente n'est pas celle du manifeste (la boîte
    du logiciel proposerait autre chose que le numéro rouge)."""
    import re
    import subprocess
    r = subprocess.run([sys.executable, str(chemins.VERDIERCAM_VERSIONS), 'verifier', str(fichier)],
                       capture_output=True, text=True)
    if r.returncode != 0:
        sys.exit(f"generer : site/versions-signees.txt refusée — {(r.stderr or r.stdout).strip()} ; rien n'est publié")
    texte = fichier.read_text(encoding='utf-8')
    versions = re.findall(r'^v:\s*(\S+)', texte, flags=re.M)
    cle = lambda v: tuple(int(x) for x in re.findall(r'\d+', v))
    plus_recente = max(versions, key=cle) if versions else ''
    # Le logiciel n'installe que d'une adresse https (file:// seulement pour ses contrôles, d'un manifeste local).
    for ligne in re.findall(r'^p:.*$', texte, flags=re.M):
        if not ligne.split()[-1].startswith('https://'):
            sys.exit(f"generer : un paquet de la liste signée n'est pas en https ({ligne.split()[-1]}) — rien n'est publié")
    if plus_recente != version_publiee:
        sys.exit(f"generer : la liste signée finit à la {plus_recente or '(aucune)'}, le manifeste annonce la "
                 f"{version_publiee} — rien n'est publié")
    return texte


def main() -> None:
    manquants = chemins.verifier()
    if manquants:
        sys.exit("generer : chemins absents — voir site/chemins.py :\n  "
                 + '\n  '.join(f'{n} : {c}' for n, c in manquants))
    if PUBLIC.exists():
        shutil.rmtree(PUBLIC)
    PUBLIC.mkdir(parents=True)
    (PUBLIC / 'CNAME').write_text(DOMAINE + '\n', encoding='utf-8')
    # LE MANIFESTE DE VERSION (07/10/2026) : ce que le logiciel lit au lancement pour dire, en vert ou en rouge, s'il est
    # à jour (verdiercam-imgui, scene/VersionPubliee.h). Recopié tel quel de site/version-publiee.json — on le change À
    # LA MAIN quand un paquet est réellement téléchargeable : c'est l'interrupteur. Absent : pas de manifeste, le
    # logiciel reste en gris.
    publiee = SITE / 'version-publiee.json'
    if publiee.exists():
        manifeste = json.loads(publiee.read_text(encoding='utf-8'))
        if not str(manifeste.get('version', '')).strip()[:1].isdigit():
            sys.exit("generer : site/version-publiee.json sans « version » lisible")
        # LA DATE DU MANIFESTE, GARDÉE (09/11/2026, Christophe : « oui » à la garde) : le logiciel la RETIENT et ne revient
        # jamais en arrière (voir dans verdiercam-imgui la fonction RetenirJourDuManifeste) — c'est ce qui tient l'essai de
        # 30 jours face à une horloge reculée. Une date fausse (2027 au lieu de 2026, la date de sortie prévue mise trop tôt)
        # finirait l'essai de tous les postes d'un coup, et la corriger après ne rendrait rien. Écrite AAAA-MM-JJ, et jamais
        # après aujourd'hui : sinon rien ne se publie.
        if 'date' in manifeste:
            from datetime import date as jour
            texte = str(manifeste['date'])
            try:
                d = jour.fromisoformat(texte)
            except ValueError:
                d = None
            if d is None or len(texte) != 10 or texte != d.isoformat():
                sys.exit(f"generer : la « date » de site/version-publiee.json ({texte}) ne s'écrit pas AAAA-MM-JJ — rien n'est publié")
            if d > jour.today():
                sys.exit(f"generer : la « date » de site/version-publiee.json ({texte}) est après aujourd'hui "
                         f"({jour.today().isoformat()}) : les essais en cours s'arrêteraient — rien n'est publié")
        # LA LISTE SIGNÉE DES VERSIONS (23/11/2026, verdiercam-imgui, docs/chantiers/mise-a-jour-en-un-clic.md, étape 6) :
        # ce que la mise à jour en un clic installera. Elle vient de site/versions-signees.txt, écrit sur le poste de
        # l'Atelier par « python3 outils/versions.py signer liste.json -o … » (la clé privée n'est que là) ; elle va dans le
        # champ « versions » du manifeste, que la 1.0 ignore. Vérifiée ici avec la clé publique du logiciel, comme il le
        # fera : une liste mal signée, ou dont la dernière version n'est pas celle du manifeste, et rien n'est publié.
        signee = SITE / 'versions-signees.txt'
        if 'versions' in manifeste:
            sys.exit("generer : site/version-publiee.json porte déjà « versions » — la liste signée vient de "
                     "site/versions-signees.txt, rien n'est publié")
        if signee.exists():
            manifeste['versions'] = verifier_versions_signees(signee, str(manifeste['version']).strip())
        (PUBLIC / 'version.json').write_text(json.dumps(manifeste, ensure_ascii=False) + '\n', encoding='utf-8')

    polices = publier_polices()
    # La feuille vit dans style/ : elle cite les polices depuis là.
    css = (STYLE / 'verdiercam.css').read_text(encoding='utf-8')
    for marque, chemin in polices.items():
        css = css.replace('{{' + marque + '}}', '../' + chemin)
    css_servi = servir(css.encode('utf-8'), PUBLIC / 'style', 'verdiercam', 'css')
    js_servi = servir((STYLE / 'verdiercam.js').read_bytes(), PUBLIC / 'style', 'verdiercam', 'js')
    favicon = servir(chemins.VERDIERCAM_LOGO.read_bytes(), PUBLIC, 'oiseau', 'svg')

    # LE CONFIGURATEUR DE PIÈCES (10/10/2026) : la page du logiciel (web/configurateur), recopiée telle quelle sous
    # /configurateur/ — sa page, son script, son cœur WebAssembly, ses pièces .vcs. Pas la notice de construction.
    shutil.copytree(chemins.CONFIGURATEUR, PUBLIC / 'configurateur', ignore=shutil.ignore_patterns('README.md', '*.map'))
    plan_configurateur = surcouche('configurateur', polices)
    publier_mode_emploi(favicon, surcouche('mode-emploi', polices))
    captures = publier_captures()
    carte = carte_partage()
    faits = faits_verdiercam()
    # LA VERSION TÉLÉCHARGEABLE (15/10/2026) : {{verdiercam.publiee}}, celle du manifeste — les liens de la page
    # Installer visent ses paquets dans la Release « v<version> » du dépôt. Sans manifeste, la clé n'existe pas, et une
    # page qui la cite (vente ouverte) arrête la génération : pas de lien vers un paquet qui n'est pas publié.
    if publiee.exists():
        faits['publiee'] = str(manifeste['version']).strip()
    # LA VERSION DU MONTEUR (23/11/2026) : {{verdiercam.monteur}}, lue dans son Cargo.toml ; ses paquets sont dans la
    # Release « v<version> » de son dépôt (README.md, « Le Monteur »).
    m = re.search(r'^version = "([\d.]+)"', chemins.MONTEUR_CARGO.read_text(encoding='utf-8'), re.M)
    if not m:
        sys.exit(f"generer : pas de version dans {chemins.MONTEUR_CARGO}")
    faits['monteur'] = m.group(1)
    editeur = lire_editeur()
    cartes_jeux = {cle: publier_jeu(cle, captures, faits) for cle in JEUX if jeu_publie(cle, editeur)}
    carte_tous = carte_partage(JEUX['abysse9']['captures'] / 'jeu.png', JEUX['abysse9']['carte'][0], "· Les jeux gratuits",
                               "Sans publicité ni inscription  ·  verdiercam.fr/jeux", 'jeux') if 'abysse9' in cartes_jeux else carte
    gabarit = (GABARITS / 'page.html').read_text(encoding='utf-8')
    oiseau = oiseau_en_ligne()
    trace = trace_en_ligne(faits['version'])

    vente = bool(editeur.get('vente_ouverte'))
    monteur = bool(editeur.get('monteur_publie')) or os.environ.get('VCAM_APERCU_MONTEUR') == '1'
    liens_pied = LIENS_PIED + (LIENS_PIED_MONTEUR if monteur else []) + (LIENS_PIED_VENTE if vente else [])
    # La barre aussi change à l'ouverture (15/10/2026) : « Être prévenu » devient « Télécharger », et l'entrée
    # « Sortie » du menu, qui mène à la même section devenue celle de l'achat, « Acheter ».
    gabarit = blocs_de_vente(gabarit, vente)
    menu = [(h, 'Acheter' if vente and h == '#sortie' else t) for h, t in NAV]
    reseaux = '\n      '.join(
        f'<a class="{t.lower()}" href="{html.escape(h)}" aria-label="VerdierCAM sur {t}" title="{t}" rel="noopener">'
        f'<svg viewBox="0 0 24 24" aria-hidden="true">{dessin}</svg></a>'
        for h, t, dessin in RESEAUX if h)
    for h, t, _ in RESEAUX:
        if not h:
            print(f"  réseaux : pas d'adresse pour {t} (RESEAUX dans generer.py), son icône n'est pas affichée")
    a_remplir = []

    # La barre du site sur le configurateur (22/12/2026), lue dans le gabarit : une seule écriture. Son conteneur perd
    # la classe « cadre », qui est aussi celle du dessin du configurateur ; le lien « Configurateur » se dit la page en cours.
    m = re.search(r'<header class="barre">.*?</header>', gabarit, re.S)
    if not m:
        sys.exit("generer : la barre « <header class=\"barre\"> » n'est plus dans gabarits/page.html")
    nav_conf = '\n      '.join(f'<a href="/{h}"' + (' aria-current="page"' if h == 'configurateur/' else '')
                                 + f'>{html.escape(t)}</a>' for h, t in menu)
    barre_conf = remplir(m.group(0).replace('cadre large barre-dedans', 'barre-dedans'), {
        'RACINE': '/', 'FAVICON': favicon, 'NAV': nav_conf, 'RESEAUX': reseaux}, 'configurateur/index.html')
    empreinte_configurateur(PUBLIC / 'configurateur', plan_configurateur, barre_conf, js_servi)

    for page in PAGES:
        if page.get('vente') and not vente:
            continue
        if page.get('monteur') and not monteur:
            continue
        if page.get('jeu') and page['jeu'] not in cartes_jeux:
            continue
        if page.get('jeux') and 'abysse9' not in cartes_jeux:
            continue
        # Seule la page d'accueil vit à la racine : les autres (404, Premiers
        # pas) partent toujours de « / », où que le site les serve.
        racine = '' if page['sortie'] == 'index.html' else '/'
        corps = (CONTENU / page['contenu']).read_text(encoding='utf-8')
        corps = blocs_de_vente(corps, vente)
        corps = blocs_du_monteur(corps, monteur)
        corps = corps.replace('{{CLASSE_ACHAT}}', '' if editeur.get('lien_paiement') else 'sans-lien')
        if not editeur.get('lien_paiement'):
            corps = corps.replace('href="{{editeur.lien_paiement}}"', 'href="#"')
        corps = injecter_editeur(corps, editeur, page['contenu'])
        if A_REMPLIR in corps:
            a_remplir.append(page['sortie'])
        corps = injecter_verdiercam(corps, faits, page['contenu'])
        corps = corps.replace('{{OISEAU}}', oiseau).replace('{{TRACE}}', trace)
        if page.get('jeux'):
            corps = corps.replace('{{CARTES_JEUX}}', cartes_jeux_page(cartes_jeux)).replace('{{DON}}', DON.replace('Le jeu vous a plu', 'Un jeu vous a plu'))
        corps = empreinter(corps, captures, page['contenu'], racine)
        corps = corps.replace('{{RACINE}}', racine).replace('{{DON}}', DON).replace('{{AUTRES_JEUX}}', autres_jeux(cartes_jeux, page.get('jeu'), racine))
        url = f"https://{DOMAINE}/" + ('' if page['sortie'] == 'index.html' else page['sortie'])
        nav = '\n      '.join(f'<a href="{racine}{h}">{html.escape(t)}</a>' for h, t in menu)
        liens = '\n      '.join(f'<a href="{h.replace("{{RACINE}}", racine)}">{html.escape(t)}</a>'
                                 for h, t in liens_pied)
        texte = remplir(gabarit, {
            'TITRE': page['titre'],
            'DESCRIPTION': injecter_verdiercam(page['description'], faits, page['contenu']),
            'URL': url, 'RACINE': racine, 'FAVICON': favicon, 'CSS': css_servi,
            'JS': js_servi, 'POLICE_TEXTE': polices['POLICE_TEXTE'], 'POLICE_TITRE': polices['POLICE_TITRE'],
            'CARTE': f"https://{DOMAINE}/{carte_tous if page.get('jeux') else cartes_jeux.get(page.get('jeu'), carte)}", 'NAV': nav, 'RESEAUX': reseaux, 'LIENS': liens,
            'MENU_JEUX': menu_jeux(cartes_jeux, 'tous' if page.get('jeux') else page.get('jeu'), racine),
            'ANNEE': ANNEE, 'PREFIXE_COMPTEUR': PREFIXE_COMPTEUR, 'CORPS': corps,
        }, page['contenu'])
        # Sur la page du jeu, le bouton « Télécharger » de la barre donne le jeu, pas VerdierCAM.
        if page.get('jeu'):
            avant = '<a class="bouton bouton-plein petit" href="/installer.html#telecharger">'
            if vente and texte.count(avant) != 1:
                sys.exit(f"generer : {page['sortie']} — le bouton « Télécharger » de la barre n'est plus celui de gabarits/page.html")
            texte = texte.replace(avant, '<a class="bouton bouton-plein petit" href="#telecharger">')
            texte = compter_telechargements(texte, page['jeu'], JEUX[page['jeu']]['nom'])
        (PUBLIC / page['sortie']).write_text(texte, encoding='utf-8')
        print(f"  {page['sortie']:<14} {len(texte.encode()):>7} o")

    print(f"  vente {'OUVERTE' if vente else 'fermée (Acheter, CGV, Licence non publiées)'}")
    print(f"  Monteur {'publié' if monteur else 'non publié (monteur.html absente)'}"
          + (" — APERÇU seulement (VCAM_APERCU_MONTEUR)" if monteur and not editeur.get('monteur_publie') else ""))
    for cle, jeu in JEUX.items():
        print(f"  {jeu['nom']} : {'publié' if cle in cartes_jeux else f'non publié ({cle}.html absente)'}"
              + (f" — APERÇU seulement (VCAM_APERCU_{cle.upper()})" if cle in cartes_jeux and not editeur.get(f'{cle}_publie') else ""))
    if a_remplir:
        print(f"  ! À REMPLIR dans site/editeur.json — pages concernées : {', '.join(a_remplir)}"
              f" (publier.py refusera)")
    poids = sum(f.stat().st_size for f in PUBLIC.rglob('*') if f.is_file())
    print(f"\nVerdierCAM {faits['version']} · {faits['familles']} familles — "
          f"public/ pèse {poids // 1024} Ko")
    print(f"à ouvrir : {PUBLIC / 'index.html'}")


if __name__ == '__main__':
    main()
