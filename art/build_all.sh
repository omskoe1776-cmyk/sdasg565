#!/usr/bin/env bash
# Пересобрать все модели: art/build_all.sh   |   одну: art/mk.sh <модель>
cd "$(dirname "$0")/.."
export NORENDER=1
for s in car_coupe pine_umbrella plants rocks roadside stone_wall traffic_hatch traffic_van traffic_bus traffic_trike houses coast infra car_rally car_roadster beach; do
  [ -f art/$s.py ] && SCRIPT=$s bash art/mk.sh $s
done
