# Cas d'utilisation - Rejoindre une équipe existante
**Acteur principal**: User (présentement non affilié à une équipe)
**Déclencheur**: L'utilisateur choisi d'utiliser la fonction "Rejoindre une équipe".

## Pré-conditions

- L'instance courante de l'application est configurée pour fonctionner en mode "équipe"
- L'Utilisateur n'est pas déjà dans une équipe

## Post-conditions
### Succès
- L'utilisateur rejoint l'équipe
- Le profil utilisateur est m-a-j avec le nom de la nouvelle équipe et l'indicateur capitaine à faux

### Échec - conflit:

- Le profil utilisateur n'est pas mis à jour

## Scénario principal

1. L'utilisateur effectue une recherche parmi la liste des équipes existantes
2. L'utilisateur initie la demande de rejoindre une équipe
3. Le système met à jour le profil utilisateur avec le nom d'équipe et s'assure que l'indicateur capitaine est faux
4. Le système renvoie un code de succès

## Scénario alternatif - conflit

3. (alt) Le système ne trouve plus d'utilisateur dans l'équipe demandée
4. Le système renvoie un code de conflit
