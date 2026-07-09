import json
from legifrance_client import get_access_token, search_in_code

if __name__ == "__main__":
	token = get_access_token()
	print("Jeton recupere.\n")

	resultat = search_in_code(token, mots_cles="heures supplementaires", nom_code="Code du travail", page_size=5)

	with open("exploration_resultat.json", "w", encoding="utf-8") as f:
		json.dump(resultat, f, indent=2, ensure_ascii=False)

	print("Resultat ecrit dans exploration_resultat.json")
	print("Nombre total de resultats :", resultat.get("totalResultNumber"))
	print("Nombre de resultats de type article :", resultat.get("totalArticleResultNumber"))