# Architecture

- Chaque feature a son dossier (`auth/`, `challenge/`, `scoreboard/`, etc.) avec le même squelette :
  `__init__.py`, `models/`, `router.py`, `tests/`. Le nom de chaque feature est au **singulier** dans le dossier.

- Les routes d'API sont au pluriels vu qu'on réfère à un ressource, example : `/api/challenges` ou `/api/scoreboards/123`

- Dans le dossier `core/`, on a tous ce qui est la config ou les paramètres globales à l'app.

- Le nom des modèles utilisés dans le code python est au singulier, exemple `User`.

- Le nom des tables est au pluriels en snake_case, exemple `users` ou `very_useful_users`.

- Le nom des champs dans la bd est en snake_case.

- Le fichier `router.py` peut être un dossier si il y a beaucoup de routes.
