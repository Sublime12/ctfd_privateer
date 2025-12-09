# Cas d'utilisation - Quitter son équipe
**Acteur principal**: User (membre d'une équipe)
**Déclencheur**: L'utilisateur choisi d'utiliser la fonction "Quitter l'équipe".

## Pré-conditions

- L'instance courante de l'application est configurée pour fonctionner en mode "équipe"
- L'Utilisateur est membre d'une équipe

## Post-conditions
### Succès
- L'utilisateur n'est plus membre d'aucune équipe
- Le profil utilisateur est m-a-j avec un nom d'équipe vide et l'indicateur capitaine à faux

### Échec - conflit:

- Le profil utilisateur n'est pas mis à jour

## Scénario principal

1. L'utilisateur initie la demande de quitter son équipe
2. le système valide que l'équipe que l'utilisateur veut quitter est encore son équipe courante
3. Le système met à jour le profil utilisateur avec un nom d'équipe vide et l'indicateur capitaine à faux
4. Le système renvoie un code de succès

## Scénario alternatif - conflit

2. (alt) le système trouve un autre nom d'équipe pour l'utilisateur
3. Le système renvoie un code de conflit, il y a désynchronisation entre le client et le serveur

## Scénario alternatif - l'utilisateur est capitaine

4. (alt) Le système détecte que l'utilisateur qui a quitté est capitaine de l'équipe
5. Le système vérifie s'il reste des membres de l'équipe pour promouvoir un capitaine automatiquement
6. le système renvoie un code de succès

