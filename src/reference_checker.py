"""
Jalon 6 - Agent recuperateur de reference.
Une fois que le LLM a produit une reponse citant des numeros d'articles,
cet agent repart interroger l'API Legifrance EN DIRECT (pas la copie stockee
dans la base vectorielle au moment de l'indexation) pour confirmer que
chaque article cite est TOUJOURS en vigueur au moment precis ou la
question est posee.

C'est la reponse concrete au probleme de fraicheur souleve en cours :
la base vectorielle est une photo prise a un instant T (le jour de
l'indexation), alors que le droit du travail peut changer entre-temps.
Cet agent revient a la source officielle a chaque question.
"""
import re

from legifrance_client import get_access_token, search_article_by_number, get_article

PATTERN_NUMERO_ARTICLE = r"\bL\d{3,4}(?:-\d+)+\b"


def extraire_numeros_articles(texte_reponse):
	"""Trouve tous les numeros d'articles cites dans un texte (ex: L3121-1)."""
	return sorted(set(re.findall(PATTERN_NUMERO_ARTICLE, texte_reponse)))


def trouver_id_en_vigueur(resultat_recherche):
	"""Meme logique que dans build_corpus.py : ne garder que la version VIGUEUR."""
	if not resultat_recherche["results"]:
		return None
	for section in resultat_recherche["results"][0].get("sections", []):
		for extrait in section.get("extracts", []):
			if extrait.get("legalStatus") == "VIGUEUR":
				return extrait["id"]
	return None


def verifier_references_en_direct(texte_reponse):
	"""
	Pour chaque numero d'article cite dans la reponse, revient interroger
	Legifrance en direct. Retourne une liste de dicts avec le statut de
	chaque verification -- ne bloque jamais le programme en cas d'erreur
	reseau (l'API Legifrance sandbox n'est pas garantie 100% disponible).
	"""
	numeros = extraire_numeros_articles(texte_reponse)
	if not numeros:
		return []

	try:
		token = get_access_token()
	except Exception as erreur:
		return [{"num": num, "statut": "ERREUR_AUTHENTIFICATION", "detail": str(erreur)} for num in numeros]

	verifications = []
	for num in numeros:
		try:
			resultat_recherche = search_article_by_number(token, num)
			legiarti_id = trouver_id_en_vigueur(resultat_recherche)

			if legiarti_id is None:
				verifications.append({"num": num, "statut": "INTROUVABLE_OU_ABROGE"})
				continue

			article_officiel = get_article(token, legiarti_id)["article"]
			verifications.append({
				"num": num,
				"statut": "CONFIRME_EN_VIGUEUR",
				"texte_officiel_actuel": article_officiel["texte"],
			})
		except Exception as erreur:
			verifications.append({"num": num, "statut": "ERREUR_VERIFICATION", "detail": str(erreur)})

	return verifications


def afficher_verifications(verifications):
	if not verifications:
		return
	print("\nVerification en direct aupres de Legifrance :")
	for verification in verifications:
		if verification["statut"] == "CONFIRME_EN_VIGUEUR":
			print(f"  - Article {verification['num']} : confirme en vigueur (verifie en direct)")
		elif verification["statut"] == "INTROUVABLE_OU_ABROGE":
			print(f"  - Article {verification['num']} : ATTENTION, introuvable ou abroge -- a verifier manuellement")
		else:
			print(f"  - Article {verification['num']} : verification impossible ({verification['statut']})")
