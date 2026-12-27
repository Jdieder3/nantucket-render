#!/bin/bash
# Blender itself and Blender Studio's CC0 human base meshes, both straight from blender.org
set -e; mkdir -p ~/bl; cd ~/bl
get(){ for k in 1 2 3 4; do curl -fsSL --retry 3 -o "$2.tmp" "$1" && mv "$2.tmp" "$2" && return 0; sleep $((k*4)); done; echo "could not get $1"; return 1; }
[ -x blender/blender ] || { get https://download.blender.org/release/Blender4.5/blender-4.5.11-linux-x64.tar.xz b.txz; mkdir -p blender; tar xf b.txz -C blender --strip-components=1; rm b.txz; }
[ -d hbm ] || { get https://download.blender.org/demo/asset-bundles/human-base-meshes/human-base-meshes-bundle-v1.4.1.zip h.zip; mkdir hbm; unzip -q h.zip -d hbm; rm h.zip; }
ldd blender/blender | grep "not found" | awk '{print $1}' | sort -u > /tmp/miss.txt; if [ -s /tmp/miss.txt ]; then cat /tmp/miss.txt; sudo apt-get update -qq; sudo apt-get install -y -qq libxi6 libxxf86vm1 libxfixes3 libxrender1 libxkbcommon0 libsm6 libgl1 libegl1 >/dev/null; fi
./blender/blender --version | head -2; find hbm -type f | head -20; nproc; free -g | sed -n 2p
