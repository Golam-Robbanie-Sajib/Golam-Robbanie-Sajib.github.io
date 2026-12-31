# Scroll scene

Behind the page is sound as a landscape: thousands of bars, drawn live, with the four things that stand in front of them
(sound, pieces, a model, apps) and a sky that runs from morning to night as the page scrolls.

1. `hills.js` works out the land once: the height of each bar, the shade between bars and the shadows they throw. Its
   shaders draw the bars as instanced boxes and move the peaks like a level meter.
2. `elements.py` renders the four elements in Blender (Cycles) under four separate lights; `elements_pack.py` packs them
   into one image, colour above and light data below, and writes `signal.json`. `cloudsnp.py` makes the clouds.
3. `scene.src.js` puts it together: land, then sky and floor, then the elements.
4. `esbuild scene.src.js --bundle --format=iife --minify --target=es2019 --outfile=assets/js/scene.js`

`landscape_study.py` is the Blender study the land was designed from. `layers.py`, `pack.py`, `car.py` and `rig.py` made
earlier versions of the scene.
