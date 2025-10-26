# Privateer

Privateer est une application de gestions d'évènements CTF réalisée dans le cadre du projet pilote en réalisation conjointe pour les cours INFM5151 et INF6150 à l'UQAM, session Automne 2025.

Le but de l'application est d'offrir simultanément une interface web moderne pour la gestion de l'évènement et pour les participants, tout en proposant des conventions permettant de gérer les instances des challenges.

## Backend

Le backend est conçu via [FastAPI](https://fastapi.tiangolo.com/) avec un serveur de base de données [PostGreSQL (v18)](https://www.postgresql.org/docs/18/release-18.html).

## Frontend

Le frontend est conçu comme une application SPA avec [Vue.js](https://vuejs.org/guide/quick-start.html) en Typescript.

## Rouler l'application localement (Docker)

Prérequis : une installation Docker + support `host.docker.internal`.

1) Variables d'environnement (optionnel)

Il faut d'abord créer un fichier `.env` à la racine ou exporter ces variables avant de lancer les commandes :

```
API_PORT=8000
FRONTEND_PORT=3000
DB_PORT=5432
```

2) Démarrer l'application — deux options

Option A — Avec le Makefile (recommandé)

Depuis la racine du projet, le `Makefile` propose des cibles pratiques :

```powershell
# Démarrer les services en arrière-plan et reconstruire si nécessaire
make up

# Arrêter les services
make down

# Voir les logs
make logs

# Lancer les tests backend via compose
make test
```

Option B — Utiliser directement docker compose

Si tu préfères lancer docker compose directement :

```powershell
docker compose -f compose.yaml --profile dev up -d --build

# Arrêter
docker compose -f compose.yaml down
```

Note : le `Makefile` utilise `docker compose --profile dev` pour les commandes `up`/`restart`.

3) Accès

- Frontend : http://localhost:3000 (ou le port défini par FRONTEND_PORT)
- API : http://localhost:8000 (ou le port défini par API_PORT)

# Auteurs
- Andres Sanabria
- Arthure Gelinas
- Dany Gagnon
- Louis Vanier
- Sublime Tshimpangila

# License
Privateer est dévelopé et distribué sous la license [GPLv3](https://www.gnu.org/licenses/gpl-3.0.en.html)

