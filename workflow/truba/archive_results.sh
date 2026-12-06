#!/bin/bash
# TORAM Aero - copy finished TRUBA results from /arf/scratch (purged after at most 30 days) to /arf/home
# (not purged; 2 TB / 500k files per user; NO backup anywhere on TRUBA -> still copy important data off TRUBA later).
# One uncompressed tar per case directory (keeps the inode count low, TRUBA advice), verified with tar --compare,
# plus a manifest with sizes and SHA-256 checksums. Originals in scratch are left in place.
# Usage: bash /arf/scratch/$USER/toram/archive_results.sh [dir ...]   (default: M6-* and TC2a-* case directories)
set -euo pipefail
SRC=/arf/scratch/$USER/toram; DST=/arf/home/$USER/toram/archive; mkdir -p $DST
cd $SRC
DIRS=${@:-$(ls -d M6-* TC2a-* 2>/dev/null)}
STAMP=$(date +%Y-%m-%d)
for d in $DIRS; do
  T=$DST/${d}_$STAMP.tar
  echo "$(date +%T) archiving $d -> $T"
  tar cf $T -C $SRC $d
  tar df $T -C $SRC && echo "  verified (tar --compare): OK"
  (cd $DST && sha256sum $(basename $T) >> MANIFEST_sha256.txt && ls -l $(basename $T) >> MANIFEST_sizes.txt)
done
# small top-level files (logs, helper scripts)
tar cf $DST/toplevel_files_$STAMP.tar -C $SRC $(find . -maxdepth 1 -type f -printf '%P\n')
(cd $DST && sha256sum toplevel_files_$STAMP.tar >> MANIFEST_sha256.txt)
du -sh $DST; ls -l $DST
echo "$(date +%T) done"
