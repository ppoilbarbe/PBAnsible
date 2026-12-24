#!/bin/sh
# {{ ansible_managed }}
# Exécuté par update-grub, après les autres scripts pour remplacer leurs délais.
# warm_reboot est écrit dans grubenv par grub-warm-reboot.service.
cat <<'EOT'
if [ "${warm_reboot}" = "1" ]; then
  set timeout_style=menu
  set timeout={{ grub_recordfail_timeout }}
elif [ "${recordfail}" != "1" ]; then
  set timeout_style=hidden
  set timeout={{ grub_timeout }}
fi
EOT
