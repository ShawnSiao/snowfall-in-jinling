# Snowfall in Jinling

*Consolidated reproduction prompt adapted from the production process. Scene instructions and technical decisions are grouped for reuse.*

Build a self-contained interactive film for a global audience. An artisan's paper fish wakes, swims out into the snow and lights the city of Nanjing, one window at a time. Use no narration. Let the first and last shots rhyme. Keep all interface text outside the filmed image and give the viewer an English and Chinese interface.

## The hero

Model a 1.2 metre handmade Qinhuai carp lantern. Sculpt a hollow ovoid rice-paper body wrapped around split bamboo hoops. Apply irregular overlapping red and pale gold scales, uneven brush edges, fibre grain and slight creases near joints. Use concentric raised brass rings around a polished black eye, a faint catchlight, a tiny mouth with rolled lips, a dorsal fin, two thin curved silk tail lobes and braided thread. The wire should cast a narrow internal shadow across the luminous paper. Place the flame inside the ribs. Breathe subtle lateral motion through the body and delay the forked tail. Give the tassels inertia. Change exposure with distance.

## Camera and music

Render 1,440 frames at 24 fps with a 2:1 frame, 3840 by 1920. Begin with a dark close view of the lacquered eye. At 2.4 seconds, show one warm reflected point. Pull out to reveal that the fish is made from translucent paper. Let the viewer hear a short brush against silk. At five seconds, follow its flight through a snowy Qinhuai lane past a small family and hanging fish lanterns. At twelve seconds, rise over snow-piled gables, dark branches and a wet stone lane. At twenty-one seconds skim across the river to a single stone arch, letting reflected amber light oscillate vertically under the fish. At thirty-two seconds, drift left toward the glowing windows of a tiered temple pagoda. At forty-two seconds, lift into an aerial shot of the river, walls, bridges, snow and distant blue mountains. Light the streets in staggered waves. Let the last tiny fish merge with the city lights around fifty seconds. At fifty-four seconds return to a close view of the whole lantern, room at the left for the calligraphy 雪落金陵 and the title Snowfall in Jinling. Land the last bell softly and fade out at sixty seconds.

Keep the sky at a stable exposure as each street lights up. Keep tiny pale flakes near the roofs and softer, larger flakes close to the lens. Project original or generated scenic artwork onto subdivided inverse-depth surfaces and keep camera travel small enough to avoid holes or smeared silhouettes. Render the moving lantern as a separate depth-tested mesh and use it as a live reflection source. Use restrained optical halation, depth of field and grain. Orchestrate original pentatonic material with plucked strings, flute and a low string ensemble. Enrich it with cold wind, water and paper sounds. Time musical changes to takeoff, approach to the pagoda and the aerial reveal. Target −16 LUFS and at least 1.5 dB of true peak headroom.

## Audience interaction and delivery

In a single offline HTML page implement three paths. Play the film from the light cue. Inspect the three-dimensional fish by rotating, zooming and adjusting the flame. Finally, let viewers steer the fish through an unlit aerial city, painting a persistent field of lit windows along their own path. Supply touch input and arrow keys, a reset and a download of the finished stereo cut. Share camera and lighting data between the browser and offline render. Include a compact H.264 viewing copy and a separate full-width master. Confirm both films decode fully, presentation times are spaced at 1/24 second, player input works offline, and the downloadable film includes audio.

## Scenic artwork

Build five 2:1 backgrounds for gentle depth projection. Keep the moving carp, reflections from its body and foreground snow on separate render passes. Each view needs a fully illuminated version so the renderer can suppress amber windows selectively and restore them as the lantern passes. These are reusable instructions for creating matching plates.

### Lantern Lane

A low camera in a narrow Qinhuai lane after fresh snow, blue twilight reflected in wet flagstones. A parent in a dark coat and a child in vermilion walk away together near the centre. The child carries a tiny rabbit lantern. Whitewashed walls and snow-laden plants line the left. A row of glowing amber paper fish hangs below the shop eaves on the right. Fine wooden latticework, rain-darkened doorsteps and soft window reflections. Leave clear air above the figures for a moving lantern.

### Snow on the eaves

Look obliquely down over close-packed Jiangnan courtyard houses at dusk. Show a narrow lane cutting diagonally through overlapping grey gables. Roof tiles carry uneven ridges of white snow and bare branches trace the outline of a courtyard. Warm light spills from a few timber windows into the damp lane. Preserve clear layers between foreground branches and distant roofs. Keep the sky outside the frame.

### Qinhuai River

Place the lens just above cold blue water. A single low stone arch stands in the middle distance. Rows of amber windows run down both banks, with wooden balustrades and graceful snow-capped eaves. Bare willow branches hang along the upper edge. The lower third is open river with narrow, broken columns of reflected window light. Keep the path to the bridge clear.


### City

Create a cinematic ultra wide 2:1 single still frame for a live action historical winter epic. A vast highly detailed, totally photographic oblique aerial view at altitude 370m looking out over ancient Jinling, the traditional old city of Nanjing in southern China in the snow at blue hour just after sunset. The Qinhuai River sweeps in a broad graceful S curve from lower middle through tens of thousands of tiny, finely resolved dark grey tiled roofs dusted with white snow all the way to a distant imposing grey city wall, beyond that snow veiled mountain ridges and a slim strip of stormy cobalt twilight sky in the top 16% of image. Solid stone arch bridges, meanders in orderly streets, gray brick courtyard homes, temple gables and a single elegant luminous slender Chinese pagoda on the right third in the middle distance. Incredibly intricate lines of hundreds of tiny saturated amber lights like veins threading every narrow street all the way to the horizon, believable orange windows softly scattered among dark courtyards, bright deep amber lights appear concentrated along both river banks throwing delicate amber reflections in dark teal water. Architectural accuracy, extremely fine sharp realistic details, cold layers of pale blue fog, physical atmosphere, cinematic highlight rolloff, magnificent and emotionally moving, the visual character of an ARRI Alexa 65 with a 32mm aerial lens. WIDE horizontal landscape. No people in foreground, no oversized decorative lanterns, no fish, no flying objects, no bokeh or snow particles, no text or letters, no border, no watermark, no modern towers, no graphic trails, no exaggeration, no concept art.

### Pagoda

Single ultra wide landscape 2:1 cinematic aerial telephoto still in a live action period film. Camera just over snowy eaves of traditional Jiangnan tiled roofs at blue hour. Looking across rooftops at the splendid slender snow dusted seven-tiered traditional Chinese red timber octagonal pagoda of Jiming Temple in Nanjing, elegant tiered roofs upturned at corners, amber yellow stucco walls and dark red wooden lattice windows radiating golden light, all surrounded by dense snowy ancient temple campus, bare trees and snow-capped dark tile rooftops on a hill. The pagoda fills 70 percent of frame height and sits in the LEFT third. Beyond, a wide deep view of layers of old snow-covered homes with hundreds of tiny warm window lights and the glimmer of Xuanwu lake beneath faint blue mountains. Negative space and distant vista on right. No people. Exquisite cinematic, winter blue cast and rich warm amber luminous windows, wisps of mist low over roofs, overcast sky at blue hour, extreme details on the timber and tilework, shot with 50mm anamorphic lens. Beautiful, authentic asymmetry, photographic texture. Clear air, NO foreground snow or bokeh effects, no flying objects, no fish, no text, no modern towers, no watermarks or border.
