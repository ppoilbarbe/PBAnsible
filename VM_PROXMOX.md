# Machines virtuelles hébergées sur le cluster PROXMOX

Ceci décrit les machines virtuelles du cluster PROXMOX
afin de connaitre leurs caractéristiques et ce à quoi elles
servent.

## Nommage

Pour simplifier l'identification des VM, celles dont le
nom commence par « `vm` » ont des baux IP fixes
gérés dans le DHCP de la box.

En suivant le plan d'adressage, elles sont dans le CIDR
« `192.168.1.176/28` ».

L'identifiant Proxmox de la machine (un entier) correspond
au dernier octet de l'IP, par exemple, pour la machine
`192.168.1.176`, l'ID Proxmox est 176.
