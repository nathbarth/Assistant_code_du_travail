"""
Script d'exploration - etape 3.
Objectif : trouver la version EN VIGUEUR d'un article (filtrage legalStatus),
puis recuperer son texte complet via getArticle, et inspecter la structure.
"""
import json
from legifrance_client import get_access_token, search_article_by_number, get_article


def trouver_id_article_en_vigueur(resultat_recherche):
	"""
	Parcourt le premier resultat (un instantane du code) et retourne
	l'identifiant LEGIARTI de l'extrait dont le statut est VIGUEUR.
	Retourne None si aucun n'est trouve.
	"""
	if not resultat_recherche["results"]:
		return None

	premier_instantane = resultat_recherche["results"][0]

	for section in premier_instantane.get("sections", []):
		for extrait in section.get("extracts", []):
			if extrait.get("legalStatus") == "VIGUEUR":
				return extrait["id"]

	return None


if __name__ == "__main__":
	token = get_access_token()
	print("Jeton recupere.")

	resultat_recherche = search_article_by_number(token, "L3121-1")
	legiarti_id = trouver_id_article_en_vigueur(resultat_recherche)

	if legiarti_id is None:
		print("Aucune version en vigueur trouvee pour cet article.")
	else:
		print(f"Identifiant de la version en vigueur : {legiarti_id}")

		article_complet = get_article(token, legiarti_id)

		with open("exploration_article_complet.json", "w", encoding="utf-8") as f:
			json.dump(article_complet, f, indent=2, ensure_ascii=False)

		print("Texte complet ecrit dans exploration_article_complet.json")
