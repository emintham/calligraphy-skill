#!/bin/sh
# fetch.sh: download the nine photographs (public domain, about 14 MB) from the Metropolitan Museum into works/靈飛經-墨跡/source/.
# https://www.metmuseum.org/art/collection/search/36439      Run from the workspace: jobs/lingfeijing/fetch.sh
# The checksums matter: the boxes in job.py and all corrections by hand fit exactly these images.
set -e
sha() { if command -v sha256sum >/dev/null; then sha256sum -c -; else shasum -a 256 -c -; fi >/dev/null; }      # macOS has only shasum
TO=works/靈飛經-墨跡/source; mkdir -p "$TO"; cd "$TO"
while read -r sum f; do      # in reading order
  [ -s "$f" ] || { echo "$f"; n=${f#*_}
    curl -fsSL -o "$f.part" "https://images.metmuseum.org/CRDImages/as/original/$n"; mv "$f.part" "$f"
    sleep 1; }      # one at a time, with a pause: it is a museum's server
  echo "$sum  $f" | sha || { echo "$f is not the image this job was made for" >&2; exit 1; }
done <<'LIST'
7e243d0778945221b428ae8e848f63988b715420f8b9478e770de80dfb233d04 01_DP154062.jpg
3e3c841bf88ab055c59b597164924451b97a65454f9b0595a8c14e64f728a0fb 02_DP154063.jpg
96422ea496ae2d8536bc9e8caf1c57df18e3457dc7867f75086473345b17c3de 03_DP154064.jpg
ac0e7de2734a3cdfcf93aab04657bba13ddff16420bab2a0c8828bb7aa7eab7a 04_DP154067.jpg
0e17525d145ed7a9e109cb2ad6385e14574a92764590d908da644bc20a675e26 05_DP154069.jpg
307895c07d882b38f50aa09f751a3b0d7f6c95fed60536e141e81133132b1fbe 06_DP154070.jpg
3ed7cb4222f0c2739a29524681f99f90638d4d72b906ecccc893a57f9f060b7a 07_DP154058.jpg
ecf7435730b6e016dd42233e393d01d21b81369868bb7b26abb9f118e23ae4e2 08_DP154061.jpg
f5e0b8992a9950044a5351a030cb29f96943d4bfda9af6745203c7b3c06a2fff 09_DP154071.jpg
LIST
