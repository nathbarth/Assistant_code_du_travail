"""
Jalon 6 - Agent formateur de question.
Prepare la question AVANT qu'elle parte dans la Vector DB :
- retire les mots parasites (politesse, remplissage) sans changer le sens
- decompose une question complexe/comparative en sous-questions atomiques
  (cf cours section 7.3 : "Decomposition des questions complexes")

Reponds toujours par une LISTE de sous-questions (une seule si la question
etait deja simple), pour que le reste du pipeline garde une interface stable.
"""
import json

from agent import Agent
from config import LLM_MODEL

PROMPT_FORMATION = """Tu es un assistant qui prepare une question avant une recherche documentaire dans le Code du travail.

Tes taches :
1. Retire les mots parasites (formules de politesse, remplissage : "bonjour", "dites-moi", "s'il vous plait"...) sans changer le sens de la question.
2. Si la question contient PLUSIEURS questions distinctes, ou compare plusieurs notions (par exemple "quelle difference entre X et Y ?"), decompose-la en 2 a 4 sous-questions atomiques, chacune ne portant que sur UNE seule idee precise.
3. Si la question est deja simple et unique, renvoie-la telle quelle (juste nettoyee), sans la decouper inutilement.

Reponds UNIQUEMENT avec un objet JSON valide, sans aucun texte avant ou apres, au format exact :
{"sous_questions": ["question 1", "question 2"]}
"""


class QuestionFormer(Agent):
	def former(self, question):
		"""Retourne toujours une liste non vide de sous-questions."""
		chat_completion = self.client.chat.completions.create(
			messages=[
				{"role": "system", "content": PROMPT_FORMATION},
				{"role": "user", "content": question},
			],
			temperature=0,
			model=LLM_MODEL,
		)

		contenu = chat_completion.choices[0].message.content

		try:
			resultat = json.loads(contenu)
			sous_questions = resultat.get("sous_questions", [])
			if not sous_questions:
				return [question]
			return sous_questions
		except json.JSONDecodeError:
			# Securite : si le LLM ne repond pas en JSON propre, on ne bloque
			# jamais le pipeline -- on retombe sur la question d'origine.
			return [question]
