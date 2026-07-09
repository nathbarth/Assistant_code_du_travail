# Assistant Code du travail (RAG)

Assistant juridique en langage naturel répondant à des questions sur le droit du travail français, en s'appuyant exclusivement sur les articles du Code du travail et en citant systématiquement ses sources.

Projet réalisé dans le cadre du cours RAG — Master 2 MD5, Data & IA (2026).

MOUSSA RAIOU & KOLYE NATHALIE

 Cet assistant ne fournit pas de conseil juridique. Consultez un avocat ou l'inspection du travail pour votre situation personnelle.

---

## 1. Présentation

Le système répond à des questions comme *"Quelle est la durée légale du préavis pour un CDI ?"* 
en:
1. recherchant les articles du Code du travail les plus pertinents dans une base vectorielle,
2. générant une réponse avec un LLM (Groq) à partir uniquement de ces articles,
3. citant systématiquement les numéros d'articles utilisés,
4. refusant de répondre honnêtement si l'information n'est pas dans sa base, plutôt que d'inventer.

Aucun framework RAG (LangChain, LlamaIndex) n'est utilisé : chaque brique (chunking, embeddings, base vectorielle, prompt, appel LLM) a été implémentée nous-mêmes.

## 2. Architecture

```
.
├── src/
│   ├── config.py              # Configuration (clés API, noms de modèles)
│   ├── agent.py                # Classe de base : client Groq
│   ├── legifrance_client.py    # Client API Légifrance (OAuth2 + recherche + consultation)
│   ├── vector_db.py            # Encapsulation ChromaDB + embeddings
│   ├── build_corpus.py         # Jalon 1 : extraction du corpus depuis Légifrance
│   ├── build_vector_db.py      # Jalon 2 : indexation (chunking + embeddings + persistance)
│   ├── test_retrieval.py       # Jalon 3 : validation du retrieval sur un jeu de questions
│   ├── quick_test_retrieval.py # Vérifie que la base persiste sans réindexation
│   ├── question_former.py      # Jalon 6 : agent de nettoyage/décomposition de question
│   ├── reference_checker.py    # Jalon 6 : agent de vérification en direct sur Légifrance
│   ├── rag.py                  # Jalon 4 : assemblage du contexte + génération
│   ├── test_generation.py      # Tests de génération (hors-corpus, interprétation...)
│   └── main.py                 # Jalon 5 : interface en ligne de commande
├── corpus.json                 # Corpus extrait (Jalon 1)
├── rag_prompt_system.txt       # Prompt système du RAG
├── requirements.txt
├── .env.example
└── my_vector_db/               # Base vectorielle persistée (générée localement, non versionnée)
```

## 3. Installation

### Prérequis
- Python 3.10+
- Un compte [Groq](https://console.groq.com) (gratuit)
- Un compte [PISTE](https://piste.gouv.fr) avec une application souscrite à l'API Légifrance (gratuit, environnement sandbox)

### Étapes

```bash
git clone <https://github.com/nathbarth/Assistant_code_du_travail.git>
cd Assistant_code_du_travail

python -m venv venv
source venv/bin/activate        
# Windows : venv\Scripts\activate

pip install -r requirements.txt

cp .env.example .env
# Puis remplir .env avec les clés : GROQ_API_KEY, LEGIFRANCE_CLIENT_ID, LEGIFRANCE_CLIENT_SECRET
```

### Construire le corpus et la base vectorielle (une seule fois)

```bash
python src/build_corpus.py       # Extrait le corpus depuis l'API Légifrance -> corpus.json
python src/build_vector_db.py    # Indexe le corpus -> dossier my_vector_db/
```

### Lancer l'assistant

```bash
python src/main.py
```

### Lancer les tests de validation

```bash
python src/test_retrieval.py     # Validation du retrieval (Jalon 3)
python src/test_generation.py    # Tests de génération (Jalon 4)
```

## 4. Choix techniques et réponses aux questions de réflexion

### 4.1 — Granularité du chunking

Nous avons choisi **un chunk = un article de loi**, sans découpage supplémentaire.

- **Avantages** : les articles du Code du travail sont déjà des unités courtes, autonomes et cohérentes ; cette granularité colle exactement à la façon dont un juriste cite le droit (par numéro d'article) ; elle évite le risque de couper une disposition légale en plein milieu, ce qui serait une faute grave sur un corpus juridique.
- **Inconvénients** : certains articles très courts et génériques (simples définitions) s'embeddent parfois moins bien que des articles plus longs et détaillés du même thème, car leur vecteur "moyen" est moins distinctif (observé concrètement lors du Jalon 3 : les articles de définition de type L1242-1 ou L3141-12 ne remontaient pas toujours en tête).
- **Approche hybride envisageable** : regrouper par section thématique pour la recherche, mais renvoyer l'article précis au LLM — nous ne l'avons pas implémentée par manque de temps, mais l'agent de décomposition de questions (Jalon 6) atténue en partie ce problème en multipliant les angles de recherche pour une même question.

### 4.2 — Traçabilité

Le numéro d'article est stocké **à la fois** :
- **dans le texte embeddé** (`"Article L3121-1 du Code du travail (...). [texte]"`) — pour que la recherche sémantique elle-même puisse retrouver un article via son numéro (ex : "que dit L3121-1 ?") ;
- **dans les métadonnées** de chaque chunk (`num`, `theme`, `section`, `date_debut`, `source`) — pour l'affichage des sources et un éventuel filtrage.

Pour garantir que le LLM cite le bon numéro plutôt que d'en inventer un, le prompt système :
- interdit explicitement toute connaissance extérieure au contexte fourni,
- interdit explicitement de citer un article absent du contexte,
- impose une citation entre parenthèses pour chaque affirmation.

Nous avons ajouté une garantie supplémentaire au Jalon 6 : un agent (`reference_checker.py`) extrait par expression régulière tous les numéros d'articles présents dans la réponse générée, et revient interroger l'API Légifrance **en direct** pour confirmer que chacun est toujours en vigueur — une double vérification, indépendante du LLM.

### 4.3 — Fraîcheur

Le droit du travail évolue en permanence (lois, ordonnances). Notre système gère cela à trois niveaux :

1. **À l'extraction (Jalon 1)** : seuls les articles avec `legalStatus == "VIGUEUR"` sont retenus (nous avons découvert en pratique qu'une recherche naïve remonte des versions abrogées depuis parfois plusieurs décennies — par exemple les anciens articles `L212-x`, renumérotés en `L3121-x` lors de la recodification de 2008).
2. **Dans les métadonnées** : chaque article porte sa `date_debut` (date de début de validité de la version indexée) et sa `date_extraction` (date de constitution du corpus), consultables par l'utilisateur.
3. **À chaque question (Jalon 6)** : l'agent `reference_checker` revérifie en direct sur Légifrance, au moment précis de la question, que les articles cités sont toujours en vigueur — la base vectorielle n'est qu'une photo prise à un instant T, cette vérification comble l'écart entre l'indexation et la question posée.

### 4.4 — Réponses conditionnelles

Le prompt système impose explicitement : si la question dépend d'éléments non connus (taille de l'entreprise, ancienneté, convention collective...), le système donne la réponse générale issue des articles fournis, puis précise clairement les réserves qui pourraient la faire varier. Testé notamment sur la question du préavis de licenciement (article L1234-1), dont le montant dépend explicitement de l'ancienneté.

### 4.5 — La frontière du conseil juridique

Nous distinguons dans le prompt système deux types de questions :
- Les questions **factuelles**, auxquelles le Code répond directement (ex : "combien de jours de congés par an ?") → réponse directe, sourcée.
- Les questions **d'interprétation** d'une situation personnelle (ex : "mon licenciement est-il abusif ?") → le système rappelle les règles générales issues des articles fournis, mais indique explicitement que l'appréciation de la situation précise relève d'un professionnel du droit (règle 7 du prompt système). Testé et validé au Jalon 4.

## 5. Améliorations implémentées (Jalon 6)

Deux agents ont été ajoutés au-delà du minimum exigé, inspirés d'un schéma fourni en cours :

1. **Agent formateur de question** (`question_former.py`) : nettoie la question de ses mots parasites et la décompose en sous-questions atomiques si elle est complexe ou comparative (cf. section 7.3 du cours). Testé avec succès sur une question comparative ("différence entre licenciement et rupture conventionnelle") : la décomposition en 3 sous-questions a permis de récupérer des articles pertinents qui ne remontaient pas avec une recherche unique.

2. **Agent récupérateur de référence** (`reference_checker.py`) : après génération de la réponse, revient interroger l'API Légifrance en direct pour chaque article cité, afin de garantir sa fraîcheur au moment précis de la question (activable en option dans l'interface, car il ajoute une latence).

## 6. Limites connues

- Score de retrieval au Jalon 3 : 6/8 sur le jeu de test initial. Les 2 échecs concernent des articles courts et génériques (définitions), atténués mais pas totalement résolus par l'agent de décomposition.
- Le corpus (36 articles, 6 thèmes) est volontairement restreint pour ce projet pédagogique ; en production, il faudrait couvrir l'intégralité du Code du travail.
- L'agent de vérification en direct dépend de la disponibilité de l'API Légifrance (environnement sandbox, non garanti 100% disponible) ; en cas d'échec, le système continue sans bloquer l'utilisateur.

## 7. Workflow Git

Branches `main` (stable, taguée) / `dev` (intégration) / `feature/...` (une par tâche), Pull Requests relues avant fusion. Historique des commits disponible pour le détail des contributions de chaque membre du binôme.
