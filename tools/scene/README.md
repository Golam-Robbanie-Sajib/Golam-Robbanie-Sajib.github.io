# Scroll scene

The hills, coast, road and car are rendered once in Blender (Cycles) and shipped as small layered images.
`scene.src.js` draws them in one WebGL pass and moves the light, water, depth and car as the page scrolls.

1. `layers.py` and `car.py` render each layer under four separate lights. `cloudsnp.py` makes the clouds.
2. `pack.py` puts colour in the top half of each image and light data in the bottom half.
3. `esbuild scene.src.js --minify --target=es2019 --outfile=assets/js/scene.js`

Trees, bark and leaves come from ez-tree (MIT, see `ez-tree.LICENSE.txt`). Everything else is modelled in these scripts.
