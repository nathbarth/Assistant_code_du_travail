"""
Client pour l'API Legifrance (portail PISTE).
Regroupe les deux operations de base : obtenir un jeton, et interroger l'API.
"""
from dotenv import load_dotenv
import os
import requests

load_dotenv()

CLIENT_ID = os.environ["LEGIFRANCE_CLIENT_ID"]
CLIENT_SECRET = os.environ["LEGIFRANCE_CLIENT_SECRET"]

TOKEN_URL = "https://sandbox-oauth.piste.gouv.fr/api/oauth/token"
API_BASE_URL = "https://sandbox-api.piste.gouv.fr/dila/legifrance/lf-engine-app"


def get_access_token():
	"""Recupere un jeton OAuth2 (flux client_credentials). Valable ~1h."""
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


def search_in_code(token, mots_cles, nom_code="Code du travail", page_size=10):
	"""
	Recherche une expression dans un code juridique donne.
	Retourne la reponse BRUTE de l'API (dict), sans parsing.
	"""
	body = {
		"recherche": {
			"champs": [
				{
					"typeChamp": "ALL",
					"criteres": [
						{
							"typeRecherche": "UN_DES_MOTS",
							"valeur": mots_cles,
							"operateur": "ET",
						}
					],
					"operateur": "ET",
				}
			],
			"filtres": [
				{"facette": "NOM_CODE", "valeurs": [nom_code]}
			],
			"pageNumber": 1,
			"pageSize": page_size,
			"operateur": "ET",
			"sort": "PERTINENCE",
			"typePagination": "DEFAUT",
		},
		"fond": "CODE_DATE",
	}

	response = requests.post(
		f"{API_BASE_URL}/search",
		json=body,
		headers={
			"Authorization": f"Bearer {token}",
			"Content-Type": "application/json",
		},
	)
	response.raise_for_status()
	return response.json()


def search_article_by_number(token, num_article, nom_code="Code du travail"):
	"""
	Recherche un article par son numero EXACT (ex: "L3121-1") dans le code actuel.
	"""
	body = {
		"recherche": {
			"champs": [
				{
					"typeChamp": "NUM_ARTICLE",
					"criteres": [
						{
							"typeRecherche": "EXACTE",
							"valeur": num_article,
							"operateur": "ET",
						}
					],
					"operateur": "ET",
				}
			],
			"filtres": [
				{"facette": "NOM_CODE", "valeurs": [nom_code]}
			],
			"pageNumber": 1,
			"pageSize": 5,
			"operateur": "ET",
			"sort": "PERTINENCE",
			"typePagination": "DEFAUT",
		},
		"fond": "CODE_DATE",
	}

	response = requests.post(
		f"{API_BASE_URL}/search",
		json=body,
		headers={
			"Authorization": f"Bearer {token}",
			"Content-Type": "application/json",
		},
	)
	response.raise_for_status()
	return response.json()


def get_article(token, legiarti_id):
	"""Recupere le contenu complet d'un article a partir de son identifiant LEGIARTI."""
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