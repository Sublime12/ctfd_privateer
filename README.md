# Privateer

Privateer est une application de gestions d'évènements CTF réalisée dans le cadre du projet pilote en réalisation conjointe pour les cours INFM5151 et INF6150 à l'UQAM, session Automne 2025.

Le but de l'application est d'offrir simultanément une interface web moderne pour la gestion de l'évènement et pour les participants, tout en proposant des conventions permettant de gérer les instances des challenges.

## Backend

Le backend est conçu via [FastAPI](https://fastapi.tiangolo.com/) avec un serveur de base de données [PostGreSQL (v18)](https://www.postgresql.org/docs/18/release-18.html).

## Frontend

Le frontend est conçu comme une application SPA avec [Vue.js](https://vuejs.org/guide/quick-start.html) en Typescript et Tailwind.

### Composants CSS personnalisés (`@layer components`)

Ces classes sont définies dans `main.css` pour assurer la cohérence visuelle du thème _Privateer_.

| Classe                    | Description                                                                                                         |                                                                                                                                                                                                                                             Aperçu                                                                                                                                                                                                                                              |
| ------------------------- | ------------------------------------------------------------------------------------------------------------------- | :---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------: |
| `.link-underline`         | Lien avec une animation de soulignement au survol. Utilisé principalement dans la navigation et le footer.          |                                                      <div align="center"><a style="position:relative;display:inline-block;font-family:Barlow,sans-serif;font-size:1.25rem;letter-spacing:0.025em;line-height:1;cursor:pointer;color:#1d8ed5;text-decoration:none;">Lien exemple<div style="position:absolute;left:50%;transform:translateX(-50%);bottom:-4px;height:2px;width:0;background:#1d8ed5;transition:width .3s;"></div></a></div>                                                      |
| `.elementNavbar`          | Élément centré du menu de navigation avec largeur fixe (180px) et texte centré.                                     |                                                                                                                                                                      <div align="center"><div style="width:180px;text-align:center;padding:.5rem;background:rgb(131,131,131,0.2);font-family:Barlow;">Élément</div></div>                                                                                                                                                                       |
| `.texte_p`                | Paragraphe standard utilisant la police _Poppins_ avec une taille de texte lisible.                                 |                                                                                                                                                                          <div align="center"><p style="font-family:Poppins,sans-serif;font-size:1rem;color:#222;">Ceci est un texte de paragraphe standard.</p></div>                                                                                                                                                                           |
| `.titre-h1`               | Titre principal avec police _Barlow_, texte en majuscules et ligne décorative horizontale à gauche.                 |                                                                                           <div align="center"><div style="display:flex;align-items:center;justify-content:center;gap:1rem;"><div style="width:40px;height:4px;background:#000;"></div><h1 style="font-family:Barlow,sans-serif;font-size:2.5rem;font-weight:bold;text-transform:uppercase;margin:0;">Titre Principal</h1></div></div>                                                                                           |
| `.title-h2`               | Titre secondaire avec police Barlow, gras, et taille de 2.5rem (équivalent à 40px).                                 |                                                                                                                                                                              <div align="center"><h2 style="font-family:Barlow,sans-serif;font-size:2.5rem;font-weight:bold;margin:0;">Titre Secondaire</h2></div>                                                                                                                                                                              |
| `.footer-btn`             | Style pour les boutons du footer : police _Barlow_, fine, et texte en majuscules.                                   | <div align="center"><ul style="font-family:Barlow,sans-serif;font-weight:100;list-style:none;padding:0;margin:0;display:flex;gap:1rem;justify-content:center;"><li><button style="text-transform:uppercase;background:rgb(29,142,213);border:none;color:white;padding:0.5rem 1rem;border-radius:6px;">Bouton</button></li><li><button style="text-transform:uppercase;background:rgb(17,81,121);border:none;color:white;padding:0.5rem 1rem;border-radius:6px;">Second</button></li></ul></div> |
| `.btn-call-action`        | Bouton principal d’appel à l’action, utilisant la couleur bleue claire (`bg-blue-light-100`) et un effet de survol. |                                                                                             <div align="center"><button style="display:inline-block;font-family:Barlow,sans-serif;font-size:1.125rem;font-weight:600;color:white;background-color:rgb(34,170,255);padding:1rem 2rem;border:none;border-radius:2rem;cursor:pointer;transition:all .3s ease-in-out;">Appel à l’action</button></div>                                                                                              |
| `.btn-call-action:active` | Variante active du bouton, appliquant la couleur bleue foncée (`bg-blue-dark-100`) lors du clic.                    |                                                                                                                <div align="center"><button style="display:inline-block;font-family:Barlow,sans-serif;font-size:1.125rem;font-weight:600;color:white;background-color:rgb(17,81,121);padding:1rem 2rem;border:none;border-radius:2rem;cursor:pointer;">Clic actif</button></div>                                                                                                                 |
| `.btn-modification`       | Bouton pour actions de modification (état normal gris; _hover_ bleu, _active_ bleu foncé).                          |                                                                                              <div align="center"><button style="display:inline-block;font-family:Barlow,sans-serif;font-size:1.125rem;font-weight:600;color:white;background-color:rgba(131,131,131,0.4);padding:1rem 2rem;border:none;border-radius:2rem;cursor:pointer;transition:all .3s ease-in-out;">Modifier</button></div>                                                                                               |

> Le sélecteur `.titre-h1::before` ajoute automatiquement une ligne décorative avant le texte :
>
> ```css
> .titre-h1::before {
>   content: "";
>   @apply block w-10 h-1 bg-black;
> }
> ```

---

### Utilitaires personnalisés (`@layer utilities`)

Ces classes sont définies dans `main.css` pour faciliter la réutilisation des couleurs globales définies via `@theme`.

| Classe            | Couleur associée                              |                                                        Aperçu                                                         | Description                                               | Exemple                                       |
| ----------------- | --------------------------------------------- | :-------------------------------------------------------------------------------------------------------------------: | --------------------------------------------------------- | --------------------------------------------- |
| `.bg-bluedark`    | `--color-blue-dark-100`<br>`rgb(17 81 121)`   | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(17,81,121);border-radius:3px;"></span>  | Applique un fond bleu foncé (accent principal).           | `<div class="bg-bluedark p-4"></div>`         |
| `.text-bluedark`  | `--color-blue-dark-100`<br>`rgb(17 81 121)`   | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(17,81,121);border-radius:3px;"></span>  | Applique la couleur bleue foncée au texte.                | `<p class="text-bluedark">Texte accentué</p>` |
| `.bg-bleu`        | `--color-blue-100`<br>`rgb(29 142 213)`       | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(29,142,213);border-radius:3px;"></span> | Applique un fond bleu principal.                          | `<div class="bg-bleu p-4"></div>`             |
| `.text-bleu`      | `--color-blue-100`<br>`rgb(29 142 213)`       | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(29,142,213);border-radius:3px;"></span> | Applique la couleur bleue principale au texte.            | `<span class="text-bleu">Lien</span>`         |
| `.bg-bleulight`   | `--color-blue-light-100`<br>`rgb(34 170 255)` | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(34,170,255);border-radius:3px;"></span> | Applique un fond bleu clair (accent secondaire ou hover). | `<div class="bg-bleulight p-4"></div>`        |
| `.text-bluelight` | `--color-blue-light-100`<br>`rgb(34 170 255)` | <span style="display:inline-block;width:16px;height:16px;background-color:rgb(34,170,255);border-radius:3px;"></span> | Applique la couleur bleue claire au texte.                | `<p class="text-bluelight">Lien survolé</p>`  |

## Rouler l'application localement (Docker)

Prérequis : une installation Docker et `docker compose` + support `host.docker.internal`.

1. Variables d'environnement (optionnel)

Il faut d'abord créer un fichier `.env` avec les variables d'environnement nécessaire. (voir le fichier `.env.example`)

2. Gestion des certificats SSL

Privateer est configuré pour fonctionner avec SSL même en développement. Pour générer les certificats SSL racine locaux Privateer utilise mkcert. Un script est fourni dans [](script/install-local-certs.sh) et une commande dans le Makefile permet d'installer les certificats.

Il faut ensuite installer le certificat racine dans ton navigateur de développement. Les instructions diffèrent par navigateur, et parfois par système d'exploitation.

2.b) Initialisation des données

Des scripts permettent de générer un jeu de données minimales pour démo ou développement local. Les commandes dans le Makefile permettent de

- seed: insertion simple sans validation des données. Attention, des doublons pourraient être créés
- truncate: destruction simple de toutes les données dans la base de données
- regenerate: truncate + seed

3. Démarrer l'application — deux options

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

4. Accès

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
