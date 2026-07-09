"""
Jalon 5 - Interface en ligne de commande.
Boucle interactive : saisie de la question, affichage de la reponse,
des articles sources et de l'avertissement juridique, sortie propre.
"""
from rag import Rag
from reference_checker import verifier_references_en_direct, afficher_verifications

VECTOR_DB_PATH = "my_vector_db"
COMMANDES_SORTIE = {"quit", "exit", "q", "quitter"}


def afficher_intro():
	print("=" * 60)
	print("Assistant Code du travail")
	print("Posez vos questions sur le droit du travail francais.")
	print("Tapez 'quit' (ou 'exit', 'q') pour quitter.")
	print("=" * 60)
	print()


def afficher_reponse(rag_response, metadatas, sous_questions):
	if len(sous_questions) > 1:
		print("\n(Question decomposee en sous-questions par l'agent formateur :)")
		for sous_question in sous_questions:
			print(f"  - {sous_question}")

	print("\nReponse :")
	print(rag_response)
	print("\nSources consultees :")
	for metadata in metadatas:
		print(f"  - Article {metadata['num']} ({metadata['theme']})")
	print()


if __name__ == "__main__":
	afficher_intro()

	print("Chargement de la base de connaissances...")
	rag_object = Rag(vector_db_path=VECTOR_DB_PATH)
	print("Pret.\n")

	reponse_activation = input(
		"Activer la verification en direct des articles cites aupres de Legifrance ? "
		"(ralentit un peu chaque reponse) [o/N] : "
	).strip().lower()
	verification_activee = reponse_activation in {"o", "oui", "y", "yes"}
	print()

	while True:
		question = input("Votre question : ").strip()

		if question.lower() in COMMANDES_SORTIE:
			print("\nAu revoir !")
			break

		if not question:
			continue

		try:
			rag_response, documents, metadatas, sous_questions = rag_object.ask_rag(question)
			afficher_reponse(rag_response, metadatas, sous_questions)

			if verification_activee:
				verifications = verifier_references_en_direct(rag_response)
				afficher_verifications(verifications)
				print()
		except Exception as erreur:
			print(f"\nUne erreur est survenue : {erreur}")
			print("Reessayez avec une autre question.\n")
