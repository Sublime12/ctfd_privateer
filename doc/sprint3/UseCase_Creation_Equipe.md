# Cas d'utilisation - Création d'une nouvelle équipe
**Acteur principal**: User (présentement non affilié à une équipe)
**Déclencheur**: L'utilisateur choisi d'utiliser la fonction "Créer une équipe".

## Pré-conditions

- L'instance courante de l'application est configurée pour fonctionner en mode "équipe"
- L'Utilisateur n'est pas déjà dans une équipe

## Post-conditions
### Succès
- L'utilisateur devient capitaine de la nouvelle équipe
- Le profil utilisateur est m-a-j avec le nom de la nouvelle équipe

### Échec - conflit:

- Le profil utilisateur n'est pas mis à jour

## Scénario principal

1. L'utilisateur initie la création d'équipe en fournissant un nom
2. Le système valide qu'il n'existe aucun utilisateur avec une telle équipe déjà
3. Le système met à jour le profil utilisateur avec le nom d'équipe et l'indicateur capitaine
4. Le système renvoie un code de succès

## Scénario alternatif - conflit

2. (alt) Le système trouve un autre utilisateur avec le nom d'équipe demandé
3. Le système renvoie un code de conflit
