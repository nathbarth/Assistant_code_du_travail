"""
Jalon 5 - Interface en ligne de commande.
Boucle interactive : saisie de la question, affichage de la reponse,
des articles sources et de l'avertissement juridique, sortie propre.
"""
from rag import Rag

VECTOR_DB_PATH = "my_vector_db"
COMMANDES_SORTIE = {"quit", "exit", "q", "quitter"}


def afficher_intro():
	print("=" * 60)
	print("Assistant Code du travail")
	print("Posez vos questions sur le droit du travail francais.")
	print("Tapez 'quit' (ou 'exit', 'q') pour quitter.")
	print("=" * 60)
	print()


def afficher_reponse(rag_response, metadatas):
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

	while True:
		question = input("Votre question : ").strip()

		if question.lower() in COMMANDES_SORTIE:
			print("\nAu revoir !")
			break

		if not question:
			continue

		try:
			rag_response, documents, metadatas = rag_object.ask_rag(question)
			afficher_reponse(rag_response, metadatas)
		except Exception as erreur:
			print(f"\nUne erreur est survenue : {erreur}")
			print("Reessayez avec une autre question.\n")
