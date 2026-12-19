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
        "accent": "#1C4F8C", "sur_accent": "#FFFFFF",
        "accroche": "Dépannage, installation et rénovation : nous intervenons chez les particuliers comme chez les professionnels.",
        "services": [
            ("Recherche et réparation de fuites", "Diagnostic, réparation et remise en état, y compris les fuites encastrées."),
            ("Débouchage", "Éviers, WC, douches et canalisations, avec le matériel adapté."),
            ("Chauffe-eau et ballons", "Remplacement, détartrage et mise en service de chauffe-eau électriques et thermodynamiques."),
            ("Salle de bains", "Remplacement de sanitaires, douche à l'italienne, robinetterie."),
            ("Installation neuve", "Alimentation et évacuation pour cuisine, buanderie ou extension."),
        ],
    },
    "chauffagiste": {
        "libelle": "Chauffagiste",
        "accent": "#9E2F1E", "sur_accent": "#FFFFFF",
        "accroche": "Installation, entretien et dépannage de votre chauffage, pour un logement confortable et des factures maîtrisées.",
        "services": [
            ("Chaudières gaz", "Installation, remplacement et entretien annuel obligatoire."),
            ("Pompes à chaleur", "Étude, pose et mise en service de pompes à chaleur air-eau et air-air."),
            ("Dépannage chauffage", "Panne, radiateur froid, perte de pression : intervention rapide."),
            ("Radiateurs et plancher chauffant", "Ajout, remplacement et équilibrage de votre installation."),
            ("Conseil en rénovation énergétique", "Choix de l'équipement adapté et informations sur les aides existantes."),
        ],
    },
    "electricien": {
        "libelle": "Électricien",
        "accent": "#E3B007", "sur_accent": "#15202B",
        "accroche": "Mise aux normes, dépannage et installation électrique, réalisés dans le respect des règles de sécurité.",
        "services": [
            ("Dépannage électrique", "Coupure, disjoncteur qui saute, prise ou éclairage en panne."),
            ("Mise aux normes", "Tableau électrique, mise à la terre, mise en sécurité avant vente ou location."),
            ("Rénovation électrique", "Reprise complète ou partielle de l'installation d'un logement."),
            ("Éclairage", "Pose de luminaires, spots, éclairage extérieur et détecteurs."),
            ("Bornes de recharge", "Installation de bornes pour véhicules électriques à domicile."),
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
    services = "\n".join(
        f'        <li><h3>{e(t)}</h3><p>{e(d)}</p></li>' for t, d in m["services"])
    options = "".join(f"<option>{e(t)}</option>" for t, _ in m["services"])
    tel_lien = "+33" + re.sub(r"\D", "", tel)[1:] if tel.strip().startswith("0") else re.sub(r"[^\d+]", "", tel)
    valeurs = {
        "NOM": e(nom), "METIER": e(m["libelle"]), "VILLE": e(ville),
        "TEL": e(tel), "TEL_LIEN": tel_lien, "EMAIL": e(email),
        "ACCENT": m["accent"], "SUR_ACCENT": m["sur_accent"],
        "ACCROCHE": e(m["accroche"]), "SERVICES": services, "OPTIONS": options,
        "ZONE": e(zone or f"{ville} et les communes voisines."),
    }
    page = (ICI / "modele.html").read_text(encoding="utf-8")
    for cle, val in valeurs.items():
        page = page.replace("{{" + cle + "}}", val)
    reste = re.findall(r"{{[A-Z_]+}}", page)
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
