# Plan d'adressage IP

Le plan d'adressage IP de Montlaur est divisé en sous-réseaux
de 16 adresses.

## Découpage

* CIDR: `192.168.1.0/28`
* Masque: `255.255.255.240`
* Masque: `11111111.11111111.11111111.11110000`

## Sous réseaux

Les sous-réseaux sont définis ainsi : `192.168.1.{ip début}/28`

|  Début  |   Fin   | Commentaire                                   |
|---------|---------|-----------------------------------------------|
|     1   |    10   | Réservé                                       |
|    11   |    15   | Équipements Box                               |
|    16   |    31   | DHCP Dynamique                                |
|    32   |    47   | DHCP Dynamique                                |
|    48   |    63   | Équipements de réseau (switch, NAS...)        |
|    64   |    79   | Périphériques (imprimantes, scanners, robots) |
|    80   |    95   | Caméras                                       |
|    96   |   111   | Ordinateurs                                   |
|   112   |   127   | Téléphones                                    |
|   128   |   143   |                                               |
|   144   |   159   | Hôtes proxmox                                 |
|   160   |   175   |                                               |
|   176   |   191   | VM                                            |
|   192   |   207   |                                               |
|   208   |   223   |                                               |
|   224   |   239   |                                               |
|   240   |   255   | Réservé                                       |

## Schéma du réseau

```mermaid
---
title: Schéma réseau Montlaur
# layout: elk
---
flowchart LR
    subgraph Garage
        SWG{{Switch Garage}}
        CAM1[Camera 1]
        CAM2[Camera 2]
    end
    subgraph Étage
        PCL[PC MSI]
        PCG[PC]
        SWB{{"Switch Bureau"}}
        PRINTER[Imprimante]
        subgraph PROXMOX [Cluster Proxmox]
            subgraph P1 [Nœud Proxmox 1]
                VM11((VM))
                VM12(..........)
                VM13((VM))
            end
            subgraph P2 [Nœud Proxmox 2]
                VM21((VM))
                VM22(..........)
                VM23((VM))
            end
            subgraph P3 [Nœud Proxmox n]
                VM31((VM))
                VM32(..........)
                VM33((VM))
            end
            PB[Backup Proxmox]
        end
    end
    subgraph Général / Rez-de-chaussée
        NAS
        FBX["Freebox"]
        FBP["Freebox Player"]
        SWR{{"Switch 19#quot;"}}
    end
    FBX ----- |WiFi| SWG
    SWR ----- SWB
    SWR --- PCG & PCL
    SWR --- FBX & NAS & NAS
    SWB --- PRINTER & P1 & P2 & P3 & PB
    SWG --- |P.O.E.| CAM1 & CAM2
    FBX --- FBP
    classDef Switch fill:#500950,stroke:#333,stroke-width:4px,color:white;
    class SWB,SWG,SWR Switch;
    linkStyle 0 color:#03d0d0,stroke:#03d0d0,stroke-dasharray:7 10,stroke-width:5px;
    linkStyle 1 color:#03d0d0,stroke:#03d0d0,stroke-width:5px;
```
