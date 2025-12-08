# Cas d'utilisation - Quitter son équipe
**Acteur principal**: User (Capitaine d'une équipe)
**Acteur secondaire**: Cible (Utilisateur membre de l'équipe)
**Déclencheur**: L'utilisateur choisi d'utiliser la fonction "Renvoyer de l'équipe".

## Pré-conditions

- L'instance courante de l'application est configurée pour fonctionner en mode "équipe"
- L'Utilisateur est Capitaine d'une équipe

## Post-conditions
### Succès
- L'utilisateur ciblé n'est plus membre d'aucune équipe, ni capitaine
- Le profil utilisateur de la cible est m-a-j avec un nom d'équipe vide et l'indicateur capitaine à faux

### Échec - conflit:

- Le profil utilisateur n'est pas mis à jour

## Scénario principal

1. L'utilisateur initie la demande de renvoyer un membre de son équipe
2. le système valide que l'équipe que l'utilisateur initiateur est capitaine de l'équipe cible
3. Le système valide que la cible est toujours membre de l'équipe cible
3. Le système met à jour le profil utilisateur cible avec un nom d'équipe vide et l'indicateur capitaine à faux
4. Le système renvoie un code de succès

## Scénario alternatif - conflit capitaine d'équipe

2. (alt) Le système trouve que l'utilisateur est capitaine mais d'une autre équipe
3. Le système renvoie un code de d'erreur d'authorization

## Scénario alternatif - conflit cible d'équipe

3. (alt) Le système trouve que la cible n'est plus membre de l'équipe du capitaine
4. Le système renvoie un code de d'erreur de conflit

