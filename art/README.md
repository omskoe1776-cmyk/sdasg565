# Модели SUNDRIFT
Все модели строятся скриптами Blender 4.5 LTS (headless) + node 22 с глобальным `@gltf-transform/cli`.

    blender -b -P art/car_coupe.py      # пересобрать одну модель -> public/models/car_coupe.glb + manifest.json
    art/build_all.sh                    # пересобрать всё
    blender -b -P art/lib/render.py -- /tmp/a.jpg 960x540 f34,r34,side car_coupe   # проверочный рендер готового GLB

`art/lib/common.py` — сетки, запекание, экспорт; `art/lib/pack.mjs` — сжатие meshopt + webp; `art/manifest/*.json` — куски manifest.json.
