"""
Jalon 2 - Base vectorielle.
Encapsule ChromaDB (persistance + stockage documents/metadonnees) et
sentence-transformers (embeddings multilingues normalises).
"""
import chromadb
from sentence_transformers import SentenceTransformer

from config import EMBEDDING_MODEL


class VectorDB:
	def __init__(self, vector_db_path, collection_name="code_du_travail"):
		self.client = chromadb.PersistentClient(path=vector_db_path)
		self.embedding_model = SentenceTransformer(EMBEDDING_MODEL)

		# On stocke le nom du modele dans les metadonnees de la collection :
		# regle d'or du cours, pour ne jamais melanger deux modeles d'embedding.
		self.collection = self.client.get_or_create_collection(
			name=collection_name,
			metadata={"embedding_model": EMBEDDING_MODEL},
		)

		self._verifier_coherence_modele()

	def _verifier_coherence_modele(self):
		"""Bloque si la collection existante a ete indexee avec un autre modele."""
		modele_enregistre = self.collection.metadata.get("embedding_model")
		if modele_enregistre and modele_enregistre != EMBEDDING_MODEL:
			raise ValueError(
				f"Incoherence : la base a ete indexee avec '{modele_enregistre}' "
				f"mais config.py utilise '{EMBEDDING_MODEL}'. "
				f"Reindexez ou corrigez EMBEDDING_MODEL."
			)

	def add_documents(self, ids, documents, metadatas):
		"""
		Encode et ajoute (ou met a jour si l'id existe deja) une liste de documents.
		normalize_embeddings=True : requis pour que la similarite cosinus soit fiable.
		"""
		embeddings = self.embedding_model.encode(
			documents,
			normalize_embeddings=True,
			show_progress_bar=True,
		).tolist()

		# upsert plutot que add : relancer le script d'indexation ne plante pas
		# et ne duplique pas les documents deja presents.
		self.collection.upsert(
			ids=ids,
			documents=documents,
			metadatas=metadatas,
			embeddings=embeddings,
		)

	def retrieve(self, question, k=5):
		"""Retourne les k chunks les plus proches de la question, avec leurs metadonnees."""
		question_embedding = self.embedding_model.encode(
			[question],
			normalize_embeddings=True,
		).tolist()

		resultats = self.collection.query(
			query_embeddings=question_embedding,
			n_results=k,
		)

		documents = resultats["documents"][0]
		metadatas = resultats["metadatas"][0]
		distances = resultats["distances"][0]

		return documents, metadatas, distances

	def count(self):
		"""Nombre de documents actuellement indexes."""
		return self.collection.count()
