#!/usr/bin/env python3
"""Génère une démo de site d'artisan à partir de modele.html.

Exemples :
  python3 generer_demo.py --nom "Goya" --metier plombier --ville Bordeaux \
      --tel "09 73 23 90 52" --email goyaplomb.oj@hotmail.fr

  python3 generer_demo.py --exemples      # régénère les 3 modèles d'exemple

Le fichier créé s'appelle <nom-ville>.html, à côté de ce script.
"""
import argparse, html, re, unicodedata
from pathlib import Path

ICI = Path(__file__).parent

METIERS = {
    "plombier": {
        "libelle": "Plombier",
        "accent": "#1F5FAF", "accent_fonce": "#174A8A", "sur_accent": "#FFFFFF",
        "promesse": "Fuite, panne ou rénovation de salle de bains : un travail soigné, un devis clair, un chantier laissé propre.",
        "accroche": "Dépannage, installation et rénovation, chez les particuliers comme chez les professionnels.",
        "citation": "Un bon plombier, c'est celui qu'on n'a pas besoin de rappeler.",
        "heros": "photo-1749532125405-70950966b0e5", "devis": "photo-1584622650111-993a426fbf0a",
        "galerie": ["photo-1584622650111-993a426fbf0a", "photo-1676210134190-3f2c0d5cf58d",
                    "photo-1542013936693-884638332954", "photo-1620653713380-7a34b773fef8",
                    "photo-1676210134188-4c05dd172f89"],
        "services": [
            ("Recherche et réparation de fuites", "Diagnostic précis, réparation durable et remise en état, y compris pour les fuites encastrées.", "photo-1676210134188-4c05dd172f89"),
            ("Salle de bains", "Remplacement de sanitaires, douche à l'italienne, robinetterie : une salle de bains refaite sans stress.", "photo-1584622650111-993a426fbf0a"),
            ("Chauffe-eau et ballons", "Remplacement, détartrage et mise en service de chauffe-eau électriques et thermodynamiques.", "photo-1676210134190-3f2c0d5cf58d"),
            ("Débouchage", "", None),
            ("Installation neuve", "", None),
            ("Robinetterie", "", None),
        ],
    },
    "chauffagiste": {
        "libelle": "Chauffagiste",
        "accent": "#C2410C", "accent_fonce": "#9A3412", "sur_accent": "#FFFFFF",
        "promesse": "Un logement chaud tout l'hiver et des factures maîtrisées, grâce à une installation bien choisie et bien entretenue.",
        "accroche": "Installation, entretien et dépannage de votre chauffage, de la chaudière à la pompe à chaleur.",
        "citation": "Le meilleur chauffage est celui qu'on oublie, parce qu'il fonctionne.",
        "heros": "photo-1776860155275-eee24bfb1dee", "devis": "photo-1613063457061-eecde6f4b20d",
        "galerie": ["photo-1776860150272-653efc74193c", "photo-1613063457061-eecde6f4b20d",
                    "photo-1761758674188-2b8e4c89c5e2", "photo-1676210134190-3f2c0d5cf58d",
                    "photo-1776860150305-108ed577d7d4"],
        "services": [
            ("Pompes à chaleur", "Étude, pose et mise en service de pompes à chaleur air-eau et air-air, avec des conseils sur les aides existantes.", "photo-1776860150272-653efc74193c"),
            ("Chaudières gaz", "Installation, remplacement et entretien annuel obligatoire de votre chaudière.", "photo-1761758674188-2b8e4c89c5e2"),
            ("Radiateurs et plancher chauffant", "Ajout, remplacement et équilibrage pour une chaleur homogène dans chaque pièce.", "photo-1613063457061-eecde6f4b20d"),
            ("Dépannage chauffage", "", None),
            ("Entretien annuel", "", None),
            ("Conseil en rénovation énergétique", "", None),
        ],
    },
    "electricien": {
        "libelle": "Électricien",
        "accent": "#E0A800", "accent_fonce": "#B98900", "sur_accent": "#122033",
        "promesse": "Une installation électrique sûre, aux normes et pensée pour votre quotidien, réalisée par un professionnel.",
        "accroche": "Mise aux normes, dépannage, rénovation et éclairage, dans le respect des règles de sécurité.",
        "citation": "En électricité, le travail bien fait est celui qui ne se remarque pas.",
        "heros": "photo-1621905251189-08b45d6a269e", "devis": "photo-1544724569-5f546fd6f2b5",
        "galerie": ["photo-1758101755915-462eddc23f57", "photo-1544724569-5f546fd6f2b5",
                    "photo-1553873002-785d775854c9", "photo-1682345262055-8f95f3c513ea",
                    "photo-1621905252507-b35492cc74b4"],
        "services": [
            ("Mise aux normes", "Tableau électrique, mise à la terre, mise en sécurité avant une vente ou une location.", "photo-1758101755915-462eddc23f57"),
            ("Dépannage électrique", "Coupure, disjoncteur qui saute, prise ou éclairage en panne : nous trouvons la cause.", "photo-1553873002-785d775854c9"),
            ("Rénovation électrique", "Reprise complète ou partielle de l'installation d'un logement, proprement et dans les délais.", "photo-1682345262055-8f95f3c513ea"),
            ("Éclairage intérieur et extérieur", "", None),
            ("Bornes de recharge", "", None),
            ("Domotique", "", None),
        ],
    },
}

EXEMPLES = [
    dict(nom="Plomberie Martin (exemple)", metier="plombier", ville="Bordeaux", tel="05 00 00 00 01",
         email="contact@exemple.fr", zone="Bordeaux, Mérignac, Pessac, Talence, Bègles, Le Bouscat et Cenon."),
    dict(nom="Thermi Confort (exemple)", metier="chauffagiste", ville="Lyon", tel="04 00 00 00 02",
         email="contact@exemple.fr", zone="Lyon, Villeurbanne, Vénissieux, Bron, Caluire-et-Cuire et Écully."),
    dict(nom="Élec Durand (exemple)", metier="electricien", ville="Nantes", tel="02 00 00 00 03",
         email="contact@exemple.fr", zone="Nantes, Rezé, Saint-Herblain, Orvault, Carquefou et Vertou."),
]


def slug(texte):
    t = unicodedata.normalize("NFKD", texte).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")


def generer(nom, metier, ville, tel, email, zone=None, sortie=None):
    if metier not in METIERS:
        raise SystemExit(f"Métier inconnu : {metier}. Choix : {', '.join(METIERS)}")
    m = METIERS[metier]
    e = html.escape
    rangs = []
    for titre, texte, image in m["services"]:
        if image:
            rangs.append(
                f'      <article class="presta">\n'
                f'        <div class="photo"><img src="https://images.unsplash.com/{image}?auto=format&fit=crop&w=1100&q=75" alt="" loading="lazy"></div>\n'
                f'        <div><h3>{e(titre)}</h3><p>{e(texte)}</p><a href="#devis">Demander un devis</a></div>\n'
                f'      </article>')
    autres = "".join(f"<span>{e(t)}</span>" for t, _, img in m["services"] if not img)
    options = "".join(f"<option>{e(t)}</option>" for t, _, _ in m["services"])
    chiffres = re.sub(r"\D", "", tel)
    tel_lien = "+33" + chiffres[1:] if chiffres.startswith("0") else "+" + chiffres
    valeurs = {
        "NOM": e(nom), "INITIALE": e(nom.strip()[:1].upper()), "METIER": e(m["libelle"]), "VILLE": e(ville),
        "TEL": e(tel), "TEL_LIEN": tel_lien, "EMAIL": e(email),
        "ACCENT": m["accent"], "ACCENT_FONCE": m["accent_fonce"], "SUR_ACCENT": m["sur_accent"],
        "PROMESSE": e(m["promesse"]), "ACCROCHE": e(m["accroche"]), "CITATION": e(m["citation"]),
        "PRESTATIONS": "\n".join(rangs), "AUTRES": autres, "OPTIONS": options,
        "IMG_HEROS": m["heros"], "IMG_DEVIS": m["devis"],
        "ZONE": e(zone or f"{ville} et les communes voisines."),
    }
    for i, img in enumerate(m["galerie"], 1):
        valeurs[f"G{i}"] = img
    page = (ICI / "modele.html").read_text(encoding="utf-8")
    for cle, val in valeurs.items():
        page = page.replace("{{" + cle + "}}", val)
    reste = re.findall(r"{{[A-Z0-9_]+}}", page)
    if reste:
        raise SystemExit(f"Champs non remplis : {reste}")
    fichier = ICI / (sortie or f"{slug(nom + ' ' + ville)}.html")
    fichier.write_text(page, encoding="utf-8")
    return fichier


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--nom"); p.add_argument("--metier", choices=METIERS)
    p.add_argument("--ville"); p.add_argument("--tel"); p.add_argument("--email", default="")
    p.add_argument("--zone", help="Communes desservies, en une phrase")
    p.add_argument("--exemples", action="store_true", help="Régénère les 3 modèles d'exemple")
    a = p.parse_args()
    if a.exemples:
        for ex, nomfic in zip(EXEMPLES, ["exemple-plombier.html", "exemple-chauffagiste.html", "exemple-electricien.html"]):
            print(generer(**ex, sortie=nomfic))
    else:
        if not all([a.nom, a.metier, a.ville, a.tel]):
            p.error("--nom, --metier, --ville et --tel sont obligatoires")
        print(generer(a.nom, a.metier, a.ville, a.tel, a.email, a.zone))
