"""
Script de test - Etape 0.5
Objectif : verifier que l'authentification OAuth2 a l'API Legifrance fonctionne,
AVANT d'ecrire le moindre code d'extraction du corpus.

Si ce script affiche un texte d'article a la fin, votre acces PISTE est bien configure.
"""
from dotenv import load_dotenv
import os
import requests

load_dotenv()

CLIENT_ID = os.environ["LEGIFRANCE_CLIENT_ID"]
CLIENT_SECRET = os.environ["LEGIFRANCE_CLIENT_SECRET"]

# Environnement sandbox = gratuit, suffisant pour tout le projet
TOKEN_URL = "https://sandbox-oauth.piste.gouv.fr/api/oauth/token"
API_BASE_URL = "https://sandbox-api.piste.gouv.fr/dila/legifrance/lf-engine-app"


def get_access_token():
	"""Recupere un jeton OAuth2 via le flux client_credentials."""
	response = requests.post(
		TOKEN_URL,
		data={
			"grant_type": "client_credentials",
			"client_id": CLIENT_ID,
			"client_secret": CLIENT_SECRET,
			"scope": "openid",
		},
	)
	response.raise_for_status()
	return response.json()["access_token"]


def get_article_by_id(token, legiarti_id):
	"""Recupere le contenu d'un article a partir de son identifiant LEGIARTI."""
	response = requests.post(
		f"{API_BASE_URL}/consult/getArticle",
		json={"id": legiarti_id},
		headers={
			"Authorization": f"Bearer {token}",
			"Content-Type": "application/json",
		},
	)
	response.raise_for_status()
	return response.json()


if __name__ == "__main__":
	print("1. Recuperation du jeton OAuth2...")
	token = get_access_token()
	print("   OK, jeton recu.")

	print("2. Test de recuperation d'un article...")
	# Identifiant d'exemple tire de la documentation officielle, juste pour valider la mecanique.
	# On remplacera par de vrais identifiants du Code du travail a l'etape suivante (via /search).
	result = get_article_by_id(token, "LEGIARTI000006307920")
	print("   Texte recu :")
	print("   ", result.get("article", {}).get("texte", "AUCUN TEXTE - verifier la reponse brute ci-dessous")[:200])
	print("\nReponse brute complete :")
	print(result)
