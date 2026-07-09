"""
Jalon 2 - Script d'INDEXATION (a lancer une seule fois, ou a chaque mise a jour
du corpus.json -- surtout pas a chaque lancement du programme, cf cours section 6).

Lit corpus.json (produit au Jalon 1), construit le texte a embedder pour
chaque article, et persiste tout dans une base ChromaDB sur disque.
"""
import json

from vector_db import VectorDB

CORPUS_PATH = "corpus.json"
VECTOR_DB_PATH = "my_vector_db"


def construire_texte_a_embedder(document):
	"""
	Ce qu'on encode doit maximiser la pertinence de la recherche.
	On met le numero d'article EN CLAIR dans le texte (en plus des metadonnees) :
	ca permet de retrouver un article via une requete du type "que dit L3121-1 ?"
	et ca reduit le risque que le LLM invente un numero, puisqu'il apparait
	explicitement dans le contexte qu'on lui donnera.
	"""
	return f"Article {document['num']} du Code du travail ({document['theme']}).\n{document['texte']}"


if __name__ == "__main__":
	with open(CORPUS_PATH, "r", encoding="utf-8") as f:
		corpus = json.load(f)

	print(f"{len(corpus)} documents charges depuis {CORPUS_PATH}.")

	ids = [document["id"] for document in corpus]
	textes_a_embedder = [construire_texte_a_embedder(document) for document in corpus]

	# Les metadonnees ChromaDB doivent etre des types simples (str/int/float/bool),
	# on ne garde donc que ce qui est utile pour le filtrage/l'affichage des sources.
	metadatas = [
		{
			"num": document["num"],
			"theme": document["theme"],
			"section": document["section"],
			"date_debut": document["date_debut"],
			"date_extraction": document["date_extraction"],
			"source": document["source"],
		}
		for document in corpus
	]

	print("Construction de la base vectorielle (peut prendre 1-2 minutes la premiere fois,"
		" le temps de telecharger le modele d'embedding)...")

	vector_db = VectorDB(vector_db_path=VECTOR_DB_PATH)
	vector_db.add_documents(ids=ids, documents=textes_a_embedder, metadatas=metadatas)

	print(f"Base construite et persistee dans ./{VECTOR_DB_PATH}")
	print(f"Nombre total de documents indexes : {vector_db.count()}")

	# Controle qualite rapide (cf cours : "affichez vos chunks et lisez-les")
	print("\n--- Apercu de 3 chunks indexes ---")
	for document in corpus[:3]:
		texte = construire_texte_a_embedder(document)
		print(f"[{document['num']}] {texte[:150]}...")
