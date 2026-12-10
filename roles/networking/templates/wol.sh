#!/bin/bash
# {{ ansible_managed }}

WOL_CMD="wakeonlan -i 192.168.1.255 -p"
WOL_CMD="wakeonlan  -p"

for p in 0 7 9 ; do
{% for ip, defs in ips.items() %}
{% if defs.enabled %}
{% set prefix = defs.wol | ternary("", "# ") %}
    {{ prefix }}echo "========== {{ defs.comment }}"
{% for mac in defs.mac %}
    {{ prefix }}$WOL_CMD $p "{{ mac }}"
{% endfor %}
{% endif %}
{% endfor %}
done
