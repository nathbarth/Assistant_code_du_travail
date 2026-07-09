"""
Jalon 1 - Construction du corpus.
Extrait, pour chaque theme du sujet, les articles en vigueur du Code du travail,
et sauvegarde le tout dans corpus.json.

Important : la liste d'articles ci-dessous est un POINT DE DEPART.
Certains numeros peuvent avoir change (renumerotation, abrogation) : le script
signale ceux qui echouent, a vous de verifier/completer ensuite a la main
sur legifrance.gouv.fr si besoin (jalon 1 : "controle qualite").
"""
import json
import time
from datetime import datetime, timezone

from legifrance_client import get_access_token, search_article_by_number, get_article

# Liste de depart, par theme (cf. tableau du sujet, section 3).
# A COMPLETER / AJUSTER apres la premiere extraction.
ARTICLES_PAR_THEME = {
	"Duree du travail et heures supplementaires": [
		"L3121-1", "L3121-2", "L3121-27", "L3121-28",
		"L3121-33", "L3121-34", "L3121-35", "L3121-36",
	],
	"Conges payes": [
		"L3141-1", "L3141-3", "L3141-5", "L3141-9",
		"L3141-10", "L3141-12", "L3141-19",
	],
	"Contrat de travail (CDI, CDD)": [
		"L1221-1", "L1221-2", "L1221-19", "L1221-20",
		"L1242-1", "L1242-2", "L1242-8", "L1242-12",
	],
	"Licenciement": [
		"L1231-1", "L1232-1", "L1232-2", "L1232-6",
		"L1234-1", "L1234-5", "L1235-1", "L1235-3",
	],
	"Rupture conventionnelle": [
		"L1237-11", "L1237-12", "L1237-13", "L1237-14",
	],
	"Salaire minimum (SMIC)": [
		"L3231-2", "L3231-3", "L3231-4", "L3231-6",
	],
}


def epoch_ms_vers_date_lisible(epoch_ms):
	"""Convertit une date epoch en millisecondes en chaine lisible AAAA-MM-JJ."""
	try:
		return datetime.fromtimestamp(epoch_ms / 1000, tz=timezone.utc).strftime("%Y-%m-%d")
	except (OverflowError, OSError):
		# Les dates "sans fin" de Legifrance sont tres loin dans le futur (annee 2999)
		return "indeterminee"


def trouver_id_article_en_vigueur(resultat_recherche):
	"""Retourne l'identifiant LEGIARTI de l'extrait VIGUEUR, ou None si absent."""
	if not resultat_recherche["results"]:
		return None
	premier_instantane = resultat_recherche["results"][0]
	for section in premier_instantane.get("sections", []):
		for extrait in section.get("extracts", []):
			if extrait.get("legalStatus") == "VIGUEUR":
				return extrait["id"]
	return None


def extraire_article(token, num_article, theme):
	"""Recherche puis recupere un article complet. Retourne un dict document, ou None si echec."""
	resultat_recherche = search_article_by_number(token, num_article)
	legiarti_id = trouver_id_article_en_vigueur(resultat_recherche)

	if legiarti_id is None:
		print(f"  [ECHEC] {num_article} : aucune version en vigueur trouvee")
		return None

	article_complet = get_article(token, legiarti_id)["article"]

	document = {
		"id": legiarti_id,
		"num": article_complet["num"],
		"texte": article_complet["texte"],
		"theme": theme,
		"section": article_complet.get("fullSectionsTitre", ""),
		"date_debut": epoch_ms_vers_date_lisible(article_complet["dateDebut"]),
		"source": "Code du travail (Legifrance)",
		"date_extraction": datetime.now().strftime("%Y-%m-%d"),
	}
	print(f"  [OK] {num_article} : {len(document['texte'])} caracteres")
	return document


if __name__ == "__main__":
	token = get_access_token()
	print("Jeton recupere.\n")

	corpus = []
	echecs = []

	for theme, numeros in ARTICLES_PAR_THEME.items():
		print(f"Theme : {theme}")
		for num_article in numeros:
			document = extraire_article(token, num_article, theme)
			if document is not None:
				corpus.append(document)
			else:
				echecs.append((theme, num_article))
			time.sleep(0.3)  # on menage l'API, pas de rafale de requetes
		print()

	with open("corpus.json", "w", encoding="utf-8") as f:
		json.dump(corpus, f, indent=2, ensure_ascii=False)

	print("=" * 50)
	print(f"Corpus construit : {len(corpus)} articles extraits, {len(echecs)} echecs.")
	if echecs:
		print("Articles a verifier manuellement :")
		for theme, num_article in echecs:
			print(f"  - {num_article} ({theme})")
	print("Fichier ecrit : corpus.json")
