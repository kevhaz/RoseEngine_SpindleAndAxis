#!/usr/bin/env bash
# Regenerate every Verdigris & Ivory picture and preview into ../screens/.
# Needs Python 3 with cairosvg, pillow, numpy (pip install -r requirements.txt) and the Cairo library
# (macOS: brew install cairo). The fonts in ../fonts are picked up through fonts.conf.
set -euo pipefail
cd "$(dirname "$0")"
export FONTCONFIG_FILE="$PWD/fonts.conf"
rm -rf out && mkdir out
python3 gen_main.py out && python3 preview.py
python3 gen_home.py out
python3 gen_one.py out && python3 preview_one.py
python3 gen_index.py out && python3 preview_index.py
python3 gen_numpad.py out && python3 preview_numpad.py
python3 gen_move.py out && python3 preview_move.py
python3 gen_sync.py out && python3 preview_sync.py
python3 gen_multi.py out && python3 preview_multi.py
S=../screens
cp out/slider_thumb.png ../common/
cp out/main_base.png out/main_normal.png out/main_pressed.png $S/Main/
cp out/preview_runtime.png $S/Main/preview_main.png
cp out/home_normal.png out/home_pressed.png $S/Home/
cp out/one_base.png out/one_normal.png out/one_pressed.png out/preview_one.png $S/One/
cp out/index_base.png out/index_normal.png out/index_pressed.png out/prog_empty.png out/prog_full.png out/preview_index.png $S/Index/
cp out/numpad_base.png out/numpad_normal.png out/numpad_pressed.png out/preview_numpad.png $S/NumberPad/
mkdir -p $S/Move $S/Sync $S/MultiSync
cp out/multi_base.png out/multi_normal.png out/multi_pressed.png out/preview_multi.png $S/MultiSync/
cp out/move_base.png out/move_normal.png out/move_pressed.png out/preview_move.png $S/Move/
cp out/sync_base.png out/sync_normal.png out/sync_pressed.png out/preview_sync.png $S/Sync/
# the remaining pages, themed by rule from the RE314 layout (gen_auto.py + page_auto_cfg.py)
AUTO="pageRec:Recip pageRose:Rose pageGrk:GreekKey pageProgram:Program pageMore:More pageBE:BeginEnd pageSpindle:Setup-Spindle pageZ:Setup-Z pageX:Setup-X pageAlternateX:Setup-AltX pageMotor_3:Setup-Motor3 pageMotor_4:Setup-Motor4 pageLimits:Setup-Limits pageReturns:Setup-Returns pageIni:Setup-Ini pageEEPROM:Setup-EEPROM pageFileList:Popup-FileList pageError:Popup-Error"
for pair in $AUTO; do
  page=${pair%%:*}; dir=${pair##*:}
  rm -rf out/auto && mkdir -p out/auto
  python3 gen_auto.py out/auto "$page"
  mkdir -p "$S/$dir" && cp out/auto/* "$S/$dir/"
done
echo "Done. Pictures are in ../screens and ../common"
