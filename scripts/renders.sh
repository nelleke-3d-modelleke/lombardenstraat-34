#!/bin/bash
# alle vaste beelden naar renders/: camera, zon (richting,hoogte), belichting, formaat, extra (--toen = rond 1975, --kaal = zonder buurpanden)
# renders.sh [camera ...] maakt alleen die beelden
cd "$(dirname "$0")"; printf '%s\n' "geheel 285,35 .15 1400x1050" "plein 265,38 .1 1400x1000" "lombardenstraat 212,60 .15 1400x1050" "voorgevel 200,50 .1 1600x1200 --kaal" "rond1975 200,50 .1 1600x1200 --kaal --toen" "deur1975 212,40 .1 1200x1200 --kaal --toen" "ingang 225,45 .1 1400x1050 --kaal" "hoekingang 250,45 .25 1200x1200 --kaal" "erker 215,55 .1 1400x1050" "topgevel 250,38 .05 1200x1200" "zuivelplein 285,38 .1 1400x1050" "loggia 285,35 .15 1400x1050" "zijgevel 165,42 .1 1400x1200 --kaal" "met_peperbus 150,40 .1 1400x1050" "lucht 240,42 -.05 1400x1100" "lucht_achter 150,50 -.05 1400x1100" |
{ [ $# -gt 0 ] && grep -E "^($(IFS='|'; echo "$*")) " || cat; } |
xargs -P 2 -L 1 sh -c 'c=$0; z=$1; l=$2; f=$3; shift 3; ./render.sh --camera $c --zon $z --licht=$l --formaat $f --samples ${SAMPLES:-72} --uit ../renders/$c.png "$@" >/dev/null 2>&1 && echo $c'
