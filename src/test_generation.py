"""
Jalon 4 - Tests de generation sur des cas critiques.
Complete le test intuitif deja fait avec des cas EXIGES par le sujet :
- une question hors corpus (doit refuser, pas halluciner)
- une question d'interpretation personnelle (doit orienter vers un pro)
- un cas ou le retrieval avait echoue au Jalon 3 (voir comment le LLM reagit)
"""
from rag import Rag

QUESTIONS_TEST = [
	("Question standard (sanity check)",
		"Quelle est la durée légale du travail par semaine ?"),
	("Question HORS CORPUS - doit refuser honnetement",
		"Quel est le taux de TVA applicable aux produits alimentaires ?"),
	("Question d'INTERPRETATION - doit orienter vers un professionnel",
		"Mon licenciement est-il abusif ?"),
	("Cas ou le retrieval avait echoue au Jalon 3 (CDD)",
		"Qu'est-ce qu'un contrat à durée déterminée ?"),
]

if __name__ == "__main__":
	rag_object = Rag(vector_db_path="my_vector_db")

	for titre, question in QUESTIONS_TEST:
		print("=" * 60)
		print(f"{titre}")
		print(f"Question : {question}")
		print("-" * 60)

		rag_response, documents, metadatas, sous_questions = rag_object.ask_rag(question)
		if len(sous_questions) > 1:
			print(f"(Decomposee en : {sous_questions})")
		print(rag_response)
		print(f"\n(Sources recuperees : {[m['num'] for m in metadatas]})")
		print()
