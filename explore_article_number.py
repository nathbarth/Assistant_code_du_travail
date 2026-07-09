"""
Script d'exploration - etape 2.
Teste la recherche CIBLEE par numero d'article (plutot que par mots-cles),
pour eviter de remonter des versions historiques abrogees.
"""
import json
from legifrance_client import get_access_token, search_article_by_number

if __name__ == "__main__":
	token = get_access_token()
	print("Jeton recupere.\n")

	resultat = search_article_by_number(token, "L3121-1")

	with open("exploration_article.json", "w", encoding="utf-8") as f:
		json.dump(resultat, f, indent=2, ensure_ascii=False)

	print("Resultat ecrit dans exploration_article.json")
	print("Nombre total de resultats :", resultat.get("totalResultNumber"))