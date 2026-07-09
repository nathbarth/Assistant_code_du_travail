from agent import Agent
from config import LLM_MODEL
from vector_db import VectorDB
from question_former import QuestionFormer

AVERTISSEMENT_JURIDIQUE = (
	"Cet assistant ne fournit pas de conseil juridique. "
	"Consultez un avocat ou l'inspection du travail pour votre situation personnelle."
)


class Rag(Agent):
	def __init__(self, vector_db_path):
		super().__init__()
		self.vector_db_object = VectorDB(vector_db_path=vector_db_path)
		self.question_former = QuestionFormer()

	def formater_contexte(self, documents, metadatas):
		"""
		Numerote chaque chunk et l'accompagne de ses metadonnees (article, theme,
		date, source) : le cours insiste sur un contexte source et tracable.
		"""
		blocs = []
		for index, (document, metadata) in enumerate(zip(documents, metadatas), start=1):
			bloc = (
				f"[{index}] Article {metadata['num']} - {metadata['theme']}\n"
				f"Source : {metadata['source']}, en vigueur depuis le {metadata['date_debut']}\n"
				f"Texte : {document}"
			)
			blocs.append(bloc)
		return "\n\n".join(blocs)

	def build_context(self, question):
		# Agent 1 : la question est nettoyee et, si besoin, decomposee en
		# sous-questions atomiques (cf cours 7.3, dilution semantique).
		sous_questions = self.question_former.former(question)

		# On cherche pour CHAQUE sous-question, puis on agrege en dedupliquant
		# par numero d'article (un meme article peut remonter pour plusieurs
		# sous-questions, on ne veut pas l'envoyer deux fois au LLM).
		documents_agreges = {}
		metadatas_agreges = {}

		for sous_question in sous_questions:
			documents, metadatas, distances = self.vector_db_object.retrieve(sous_question, k=5)
			for document, metadata in zip(documents, metadatas):
				documents_agreges[metadata["num"]] = document
				metadatas_agreges[metadata["num"]] = metadata

		documents_finaux = list(documents_agreges.values())
		metadatas_finaux = list(metadatas_agreges.values())

		prompt_system = Rag.read_file("rag_prompt_system.txt")
		contexte_formate = self.formater_contexte(documents_finaux, metadatas_finaux)
		prompt_system = prompt_system.replace("{{CHUNKS}}", contexte_formate)

		return prompt_system, documents_finaux, metadatas_finaux, sous_questions

	def ask_rag(self, question):
		prompt_system, documents, metadatas, sous_questions = self.build_context(question)

		chat_completion = self.client.chat.completions.create(
			messages=[
				{"role": "system", "content": prompt_system},
				{"role": "user", "content": question},
			],
			temperature=0,
			model=LLM_MODEL,
		)

		rag_response = chat_completion.choices[0].message.content

		# L'avertissement juridique est ajoute ICI, dans le code, pas seulement
		# demande dans le prompt : c'est la seule facon de le GARANTIR a 100%
		# des reponses, comme l'exige le sujet (contrainte non-negociable).
		rag_response_complete = f"{rag_response}\n\n{AVERTISSEMENT_JURIDIQUE}"

		return rag_response_complete, documents, metadatas, sous_questions


if __name__ == "__main__":
	vector_db_path = "my_vector_db"

	rag_object = Rag(vector_db_path=vector_db_path)

	question_initiale = "Quelle est la différence entre un licenciement et une rupture conventionnelle ?"

	rag_response, documents, metadatas, sous_questions = rag_object.ask_rag(
		question=question_initiale
	)

	print(f"Question posee : {question_initiale}\n")
	print("Sous-questions generees par l'agent formateur :")
	for sous_question in sous_questions:
		print(f"  - {sous_question}")
	print()
	print(rag_response)
	print("-" * 40)
	print("Sources utilisees :")
	for metadata in metadatas:
		print(f"  - Article {metadata['num']} ({metadata['theme']})")
