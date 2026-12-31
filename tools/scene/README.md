# Scroll scene

The hills, coast and road, and the four things that stand beside it (sound, pieces, a model, apps), are rendered once in
Blender (Cycles) and shipped as small layered images. `scene.src.js` draws them with WebGL and moves the light, the water
and the elements as the page scrolls.

1. `layers.py` and `elements.py` render each layer under four separate lights. `cloudsnp.py` makes the clouds.
2. `pack.py` and `elements_pack.py` put colour in the top half of each image and light data in the bottom half.
   `elements_pack.py` also writes `signal.json`, which says where every bar, tile and screen sits.
3. `esbuild scene.src.js --bundle --format=iife --minify --target=es2019 --outfile=assets/js/scene.js`

Trees, bark and leaves come from ez-tree (MIT, see `ez-tree.LICENSE.txt`). Everything else is modelled in these scripts.
`car.py` and `rig.py` made earlier versions of the scene.
