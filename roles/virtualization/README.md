# Rôle : virtualization

Installe les outils invité de machine virtuelle adaptés à l'hyperviseur
détecté automatiquement (QEMU/KVM ou VMware).

## Variables

| Variable             | Défaut | Valeurs possibles                | Description                         |
| -------------------- | ------ | -------------------------------- | ----------------------------------- |
| `has_vm_guest_tools` | `auto` | `auto`, `qemu`, `vmware`, `none` | Mode de sélection des outils invité |

- `auto` : détecte l'hyperviseur via les facts Ansible
- `qemu` : force les outils QEMU (`qemu-guest-agent`, `spice-vdagent`)
- `vmware` : force les outils VMware (`open-vm-tools`)
- `none` : n'installe rien
