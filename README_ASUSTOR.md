# Trucs pour le NAS asustor.

## Surveillance center

Si on ne consulte pas Surveillance Center depuis une machine windows,
cela plante (rien dans les menus) car il recherche l'application qui
sert à piloter les caméras dans la vue (et qui n'existe que pour windows).

Toutefois, pour configurer Surveillance Center, ce n'est pas nécessaire.
On peut passer outre avec une bidouille.

Se connecter au nas avec SSH.
Éditer le fichier « `/usr/local/AppCentral/nvr/webman.surveillance.js` »
et commenter les lignes 1307 à 1310.

C'est un test qui commence par « `if (INSTANT_PB_WIN)` ».

Commenter toutes les lignes du « `if` » (un commentaire en javascript
est démarré par « `//` »).
