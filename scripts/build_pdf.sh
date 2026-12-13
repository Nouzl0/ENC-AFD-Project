#!/usr/bin/env bash
# Build docs/exports/project.pdf and render its pages to PNG for review.
# Usage: bash scripts/build_pdf.sh [output-folder for page PNGs] [ppi]
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
OUT="${1:-$ROOT/docs/_build/pages}"
PPI="${2:-70}"
TYPST_DIR="${LOCALAPPDATA:-}/Microsoft/WinGet/Packages/Typst.Typst_Microsoft.Winget.Source_8wekyb3d8bbwe/typst-x86_64-pc-windows-msvc"
[ -d "$TYPST_DIR" ] && export PATH="$PATH:$TYPST_DIR"
UV="$(command -v uv || echo "$APPDATA/Python/Python311/Scripts/uv.exe")"

cd "$ROOT/docs"
"$UV" run --system-certs myst build --pdf 2>&1 | grep -iE "error|warn|rendering" || true
TEMP="$(ls -td _build/temp/*/ | head -1)"
mkdir -p "$OUT"
find "$OUT" -maxdepth 1 -name 'p*.png' -delete
(cd "$TEMP" && typst compile --ppi "$PPI" project.typ "$OUT/p{n}.png")
echo "PDF: $ROOT/docs/exports/project.pdf; $(ls "$OUT" | wc -l) pages in $OUT"
