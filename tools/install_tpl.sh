set -e
cd "$1"; V=$(unzip -p t.tpz templates/version.txt); D="$HOME/Library/Application Support/Godot/export_templates/$V"; mkdir -p "$D"
unzip -o -j t.tpz 'templates/web*' templates/version.txt -d "$D" >/dev/null; ls -la "$D"
