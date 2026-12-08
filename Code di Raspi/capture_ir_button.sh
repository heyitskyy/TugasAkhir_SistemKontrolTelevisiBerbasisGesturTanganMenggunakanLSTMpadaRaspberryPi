#!/bin/bash
# Capture 1 tombol IR dari remote -> simpan sebagai file .ir (format ir-ctl --send)
# Usage: ./capture_ir_button.sh <nama_output_tanpa_ekstensi>
# Penerima: /dev/lirc1 (sesuai testdata.py)
NAME="$1"
if [ -z "$NAME" ]; then
  echo "Usage: $0 <nama_output>"
  exit 1
fi
OUT="$HOME/TA/result/ir_codes/${NAME}.ir"

echo "Merekam 5 detik... TEKAN tombol sekarang!"
RAW=$(timeout 6 sudo ir-ctl -d /dev/lirc1 --receive 2>/dev/null | grep -oE '[0-9]+' | tr '\n' ' ')

if [ -z "$RAW" ]; then
  echo "TIMEOUT: tidak ada sinyal tertangkap"
  exit 1
fi

# Konversi daftar angka menjadi +dur -dur bergantian (format ir-ctl --send)
RESULT=""
SIGN="+"
for NUM in $RAW; do
  RESULT="${RESULT}${SIGN}${NUM} "
  if [ "$SIGN" = "+" ]; then SIGN="-"; else SIGN="+"; fi
done

echo "$RESULT" > "$OUT"
echo "OK tersimpan: $OUT"
echo "Isi: $RESULT"
