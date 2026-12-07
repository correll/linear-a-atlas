#!/bin/bash
# OCR all GORILA volumes, one text file per page
SRC=/home/claude/dl/lineara/repo/papers
OUT=/home/claude/dl/gorila_ocr
ocr_page() { v=$1; p=$2; o=$OUT/v$v/p$(printf %03d $p)
  [ -s $o.txt ] && return
  pdftoppm -f $p -l $p -r 200 -gray -png $SRC/GORILA-Vol$v.pdf /tmp/g_${v}_$p
  img=$(ls /tmp/g_${v}_${p}*.png | head -1)
  OMP_THREAD_LIMIT=1 tesseract "$img" $o -l fra+eng --psm 3 >/dev/null 2>&1
  rm -f /tmp/g_${v}_${p}*.png; }
export -f ocr_page; export SRC OUT
for v in 1 2 3 4 5; do mkdir -p $OUT/v$v; n=$(pdfinfo $SRC/GORILA-Vol$v.pdf | awk '/Pages/{print $2}')
  seq 1 $n | xargs -P 2 -I{} bash -c "ocr_page $v {}"; done
echo ALLDONE > $OUT/done.flag
