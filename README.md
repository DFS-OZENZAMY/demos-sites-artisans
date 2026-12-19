# Démos de sites pour artisans

Modèles de sites vitrines d'une page pour artisans (plombier, chauffagiste, électricien), utilisés pour montrer à un prospect à quoi pourrait ressembler son site avant qu'il achète.

## Les fichiers

| Fichier | Rôle |
| --- | --- |
| `modele.html` | Le modèle, avec des champs `{{NOM}}`, `{{VILLE}}`, `{{TEL}}`… |
| `generer_demo.py` | Crée une démo pour un prospect à partir du modèle |
| `exemple-plombier.html` | Exemple avec une entreprise fictive (bleu) |
| `exemple-chauffagiste.html` | Exemple avec une entreprise fictive (rouge) |
| `exemple-electricien.html` | Exemple avec une entreprise fictive (jaune) |
| `robots.txt` | Empêche Google d'indexer les démos |

## Créer une démo pour un prospect

```bash
python3 generer_demo.py --nom "Goya" --metier plombier --ville Bordeaux \
  --tel "09 73 23 90 52" --email goyaplomb.oj@hotmail.fr \
  --zone "Bordeaux, Mérignac, Pessac et Talence."
```

Le fichier `goya-bordeaux.html` est créé. Métiers disponibles : `plombier`, `chauffagiste`, `electricien`. Les textes de chaque métier se modifient dans `generer_demo.py` (dictionnaire `METIERS`).

Pour régénérer les trois exemples : `python3 generer_demo.py --exemples`.

## Mettre une démo en ligne

Avec GitHub Pages (dépôt public ou offre payante) : Settings > Pages > Deploy from a branch > `main`. Chaque démo est alors visible à l'adresse `https://<utilisateur>.github.io/<depot>/<fichier>.html`.

## Règles à respecter

- Chaque démo affiche en haut qu'il s'agit d'une maquette et pas du site officiel de l'entreprise : ne pas retirer ce bandeau.
- Pas de faux avis clients, pas de fausses photos de chantiers présentées comme celles de l'entreprise.
- Supprimer la démo si le prospect n'est pas intéressé ou le demande.
