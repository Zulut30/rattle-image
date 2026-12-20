#!/usr/bin/env bash
# Run from the checkout root with prepared vision weights. All pixels come from rimg.
set -euo pipefail
m=assets/gallery/media
src=assets/gallery/art/panda.png
tmp=$(mktemp -d .cache/plates-XXXXXX)
trap 'rm -rf "$tmp"' EXIT
cli=${RIMG:-dist/rimg}
render() { "$cli" "$@"; }
for mode in salient whole; do
  render analyze "$src" .cache/vision objects --subject "$mode" --mask-out "$tmp/$mode.png"
  render "$src" "$m/$mode.png" --mask "$tmp/$mode.png" --optimize
done
render "$tmp/whole.png" "$m/mask.png" --optimize

# Explicit artist corrections for this example only. Leave whole.png as predicted.
render "$tmp/whole.png" "$m/refined-mask.png" \
  --paint '0,0,0,255:311,353;333,353;361,344;414,355;444,363;596,367;600,400;325,400;318,378' \
  --paint '0,0,0,255:419,309;455,287;485,285;509,273;526,275;593,314;447,337' \
  --paint '0,0,0,255:0,234;72,235;80,251;55,269;10,307;0,305' \
  --paint '0,0,0,255:0,304;9,306;19,324;27,325;33,347;45,344;52,353;73,355;89,369;117,371;140,384;179,400;0,400' \
  --paint '0,0,0,255:60,208;80,207;87,220;92,226;82,254;62,237' \
  --paint '0,0,0,255:507,234;549,234;548,269;526,265;520,251' --optimize
render "$src" "$m/edited.png" --mask "$m/refined-mask.png" --optimize
render "$m/edited.png" "$m/padded.png" --pad 30 --optimize
render "$m/padded.png" "$m/outline.png" --outline 4,255,220,147,255 --optimize
render "$m/outline.png" "$m/glow.png" --glow 17,255,113,35,245 --optimize
render "$src" "$m/ground.png" --cover 660x460 --blur 21 --blur 17 --effect duotone --brightness -77 --optimize
render "$m/ground.png" "$m/layer.png" --at 0,0 "$m/glow.png" --optimize
render "$m/padded.png" "$m/frame.png" --opacity 0 \
  --paint '27,18,42,255:0,0;660,0;660,460;0,460;0,0;9,9;9,451;651,451;651,9;9,9;0,0' \
  --paint '252,179,93,255:7,7;653,7;653,453;7,453;7,7;10,10;10,450;650,450;650,10;10,10;7,7' \
  --paint '255,218,140,255:15,35;35,15;625,15;645,35;645,425;625,445;35,445;15,425;15,35;16,36;16,424;36,444;624,444;644,424;644,36;624,16;36,16;16,36;15,35' \
  --paint '255,206,113,255:9,9;54,9;30,17;9,51' --paint '255,206,113,255:651,9;606,9;630,17;651,51' \
  --paint '255,206,113,255:9,451;54,451;30,443;9,409' --paint '255,206,113,255:651,451;606,451;630,443;651,409' \
  --paint '255,218,140,255:283,451;330,430;377,451;330,460' --paint '32,45,56,255:301,450;330,436;359,450;330,457' \
  --paint '74,233,211,255:318,448;330,439;342,448;330,454' --optimize
render "$m/layer.png" "$m/framed.png" --frame "$m/frame.png" --optimize
render "$src" "$m/fit.png" --canvas 800,400,100,0 --optimize
render "$src" "$m/center.png" --cover 400x225 --optimize
render "$src" "$m/focused.png" --cover 400x225@33,25 --optimize
render web assets/gallery/art/panda-2k.png "$tmp/web.jpg" 92
cp "$tmp/web.jpg" "$m/web.jpg"
