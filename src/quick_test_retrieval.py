"""
Verification rapide apres indexation.
IMPORTANT : ce script ne fait AUCUN appel a add_documents -- il se contente de
RECHARGER la base existante. C'est la preuve que la persistance fonctionne
(contrainte non-negociable du sujet : pas de reindexation au demarrage).
"""
from vector_db import VectorDB

VECTOR_DB_PATH = "my_vector_db"

if __name__ == "__main__":
	vector_db = VectorDB(vector_db_path=VECTOR_DB_PATH)
	print(f"Base rechargee sans reindexation. {vector_db.count()} documents presents.\n")

	questions_test = [
		"Quelle est la durée légale du travail par semaine ?",
		"Comment fonctionne la rupture conventionnelle ?",
		"Quel est le délai de préavis en cas de licenciement ?",
	]

	for question in questions_test:
		print(f"Question : {question}")
		documents, metadatas, distances = vector_db.retrieve(question, k=3)
		for document, metadata, distance in zip(documents, metadatas, distances):
			print(f"  - [{metadata['num']}] (distance={distance:.3f}) {document[:100]}...")
		print()
