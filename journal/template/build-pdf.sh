#!/usr/bin/env bash
# Build a JASSR article PDF from markdown
# Usage: ./build-pdf.sh <input.md> [output.pdf]
#
# The markdown file must have YAML frontmatter with:
#   title, author, abstract, keywords
# Optional: doi, volume, issue, date, bibliography, data-source

set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TEMPLATE="${SCRIPT_DIR}/jassr-article.tex"
CSL="${SCRIPT_DIR}/apa.csl"

INPUT="${1:?Usage: build-pdf.sh <input.md> [output.pdf]}"
OUTPUT="${2:-${INPUT%.md}.pdf}"

# Check dependencies
command -v pandoc >/dev/null 2>&1 || { echo "Error: pandoc not found"; exit 1; }
command -v xelatex >/dev/null 2>&1 || { echo "Error: xelatex not found"; exit 1; }

# Build the PDF
pandoc "$INPUT" \
  --template="$TEMPLATE" \
  --pdf-engine=xelatex \
  --citeproc \
  --csl="$CSL" \
  --from=markdown+yaml_metadata_block+citations+footnotes+tex_math_dollars \
  --to=pdf \
  --resource-path="$(dirname "$INPUT"):${SCRIPT_DIR}" \
  --number-sections \
  -V colorlinks=true \
  -V disable-longtable=true \
  -o "$OUTPUT"

echo "Built: $OUTPUT"
