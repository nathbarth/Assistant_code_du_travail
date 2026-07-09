"""
Jalon 3 - Validation du retrieval.
Pour chaque question, on connait l'article qui DOIT remonter. On verifie qu'il
est bien present dans le top-k retourne par la base vectorielle.

Regle de diagnostic du cours : si l'article attendu ne remonte pas ici,
le probleme est dans le chunking/l'embedding/le corpus -- pas dans le prompt
ou le LLM, qu'on n'a pas encore branche a ce stade.
"""
from vector_db import VectorDB

VECTOR_DB_PATH = "my_vector_db"
K = 5

# Jeu de test : (question, article attendu, theme)
# Ce jeu sera reutilise et enrichi plus tard comme jeu d'evaluation (Jalon 6 / 7.5 du cours).
QUESTIONS_TEST = [
	("Quelle est la durée légale du travail par semaine ?", "L3121-27", "Duree du travail"),
	("Comment fonctionne la rupture conventionnelle ?", "L1237-11", "Rupture conventionnelle"),
	("Quelle est la majoration de salaire pour les heures supplémentaires ?", "L3121-36", "Duree du travail"),
	("Combien de temps dure la période d'essai pour un cadre en CDI ?", "L1221-19", "Contrat de travail"),
	("Quel est le délai de préavis en cas de licenciement ?", "L1234-1", "Licenciement"),
	("Qu'est-ce que le SMIC ?", "L3231-2", "SMIC"),
	("Un salarié peut-il prendre ses congés dès son embauche ?", "L3141-12", "Conges payes"),
	("Qu'est-ce qu'un contrat à durée déterminée ?", "L1242-1", "Contrat de travail"),
]


def tester_une_question(vector_db, question, article_attendu):
	documents, metadatas, distances = vector_db.retrieve(question, k=K)
	numeros_trouves = [metadata["num"] for metadata in metadatas]

	if article_attendu in numeros_trouves:
		rang = numeros_trouves.index(article_attendu) + 1
		return True, rang, numeros_trouves
	else:
		return False, None, numeros_trouves


if __name__ == "__main__":
	vector_db = VectorDB(vector_db_path=VECTOR_DB_PATH)
	print(f"Base chargee ({vector_db.count()} documents). Test sur {len(QUESTIONS_TEST)} questions, k={K}.\n")

	reussites = 0

	for question, article_attendu, theme in QUESTIONS_TEST:
		trouve, rang, numeros_trouves = tester_une_question(vector_db, question, article_attendu)

		if trouve:
			reussites += 1
			print(f"[OK]    (rang {rang}) \"{question}\"")
			print(f"        attendu={article_attendu} | top-{K}={numeros_trouves}")
		else:
			print(f"[ECHEC]           \"{question}\"")
			print(f"        attendu={article_attendu} (absent) | top-{K}={numeros_trouves}")
		print()

	print("=" * 60)
	print(f"Score de rappel (retrieval) : {reussites}/{len(QUESTIONS_TEST)}")
