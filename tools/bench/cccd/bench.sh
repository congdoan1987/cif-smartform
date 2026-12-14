#!/bin/bash
# Đo độ chính xác bộ đọc CCCD offline trên thẻ GIẢ (dữ liệu bịa, không phải thẻ thật)
# Dùng: tools/bench/cccd/bench.sh [số thẻ mỗi nhóm=8] [nhãn=run]
# Cần: node + gói "canvas" (npm i canvas), font Liberation (đặt FONT_DIR nếu khác chỗ)
cd "$(dirname "$0")"; N=${1:-8}; TAG=${2:-run}
(cd ../../.. && python3 tools/build.py web >/dev/null) && python3 mkcore.py ../../../index.html /tmp/cccd_core_$TAG.js || exit 1
for lv in easy medium hard; do for k in chip cc; do
  node run.js /tmp/cccd_core_$TAG.js $N $lv $k /tmp/cccd_fail_${TAG}_${lv}_${k}.json > /tmp/cccd_res_${TAG}_${lv}_${k}.txt 2>&1 &
done; done; wait
cat /tmp/cccd_res_${TAG}_*.txt
