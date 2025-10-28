# Privateer

Privateer est une application de gestions d'évènements CTF réalisée dans le cadre du projet pilote en réalisation conjointe pour les cours INFM5151 et INF6150 à l'UQAM, session Automne 2025.

Le but de l'application est d'offrir simultanément une interface web moderne pour la gestion de l'évènement et pour les participants, tout en proposant des conventions permettant de gérer les instances des challenges.

## Backend

Le backend est conçu via [FastAPI](https://fastapi.tiangolo.com/) avec un serveur de base de données [PostGreSQL (v18)](https://www.postgresql.org/docs/18/release-18.html).

## Frontend

Le frontend est conçu comme une application SPA avec [Vue.js](https://vuejs.org/guide/quick-start.html) en Typescript.

## Rouler l'application localement (Docker)

Prérequis : une installation Docker et `docker compose` + support `host.docker.internal`.

1) Variables d'environnement (optionnel)

Il faut d'abord créer un fichier `.env` avec les variables d'environnement nécessaire. (voir le fichier `.env.example`)

2) Gestion des certificats SSL

Privateer est configuré pour fonctionner avec SSL même en développement. Pour générer les certificats SSL racine locaux Privateer utilise mkcert. Un script est fourni dans [](script/install-local-certs.sh) et une commande dans le Makefile permet d'installer les certificats.


Il faut ensuite installer le certificat racine dans ton navigateur de développement. Les instructions diffèrent par navigateur, et parfois par système d'exploitation.

2) Démarrer l'application — deux options

Option A — Avec le Makefile (recommandé)

Depuis la racine du projet, le `Makefile` propose des cibles pratiques :

```powershell || bash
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

```powershell || bash
docker compose -f compose.yaml --profile dev up -d --build

# Arrêter
docker compose -f compose.yaml down
```

Note : le `Makefile` utilise `docker compose --profile dev` pour les commandes `up`/`restart`.

3) Accès

- Frontend : https://privateer.localhost
- API : https://privateer.localhost/api

# Auteurs
- Andres Sanabria
- Arthure Gelinas
- Dany Gagnon
- Louis Vanier
- Sublime Tshimpangila

# License
Privateer est dévelopé et distribué sous la license [GPLv3](https://www.gnu.org/licenses/gpl-3.0.en.html)

