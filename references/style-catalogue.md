# Style catalogue

Use this when the user wants to see a character in other styles ("try styles", "make her 3D", "cartoon version"). There are two ways to make each style:

- **Code (style lab).** `scripts/style_lab.py` cuts the character out of the real sheet and redraws it. It's quick, free and repeatable, and it keeps the outfit exactly. It can change **proportions, shapes, line, colour and finish**. It **cannot** change the pose, turn the head or redraw the face.
- **Image model.** Attach the sheet and use the prompt line below. The model redraws everything: a new face built for the style, any pose. Use it when the code version is close but the face or pose has to change, or when the user wants a real 3D-film look.

Show a board of options first (code is quickest for that). Then make the picked style properly, with code or the image model.

## Style lab steps

```bash
pip install numpy opencv-contrib-python-headless scipy pillow
S=scripts/style_lab.py
python3 $S cutout sheet.jpg head.png --panel 1     # face panel
python3 $S cutout sheet.jpg body.png --panel 3     # headless full-body panel
python3 $S join head.png body.png full.png          # check it; nudge --scale, --chin, --neck
python3 $S board full.png board.jpg --head 0.2      # all styles, each in its own proportions
python3 $S style full.png out.jpg --style clay --look kid3d --eyes 0.40,0.11,0.59,0.11
python3 $S style full.png out.png --style marker --transparent   # PNG to place in a scene
```

- **Start from the real sheet, never a hand-drawn figure.** Drawing a person from shapes in code looks wrong. Cutting the real sheet keeps the face and outfit.
- **Check the join.** The head goes on the body at the shoulders. If the head looks small or there's a step at the neck, raise `--scale`, lower `--chin` or raise `--neck`, and render again. Long cloth (a shayla, a ghutra) needs a bigger `--scale` (about 0.55).
- `--head` is where the chin sits, from 0 to 1 of the figure's height (about 0.2 to 0.26). The reshape grows or shrinks the head above that line.
- `--eyes x1,y1,x2,y2` (0 to 1 of the cut-out) makes the eyes bigger for kid and 3D looks. Read the positions from the cut-out.
- The cut-out loses anything the same colour as the backdrop, such as white shoes on a white floor. Check the feet.

## Proportions (`--look`)

| Look | What changes |
| --- | --- |
| natural | as on the sheet |
| chibi | head twice the size, short body, about 3 heads tall |
| kid3d | 3D family-film proportions: big head and eyes, short rounded body |
| storybook | rounder and wider all over |
| squat | paper-toy proportions, slightly bigger head, wide hem |
| fashion | small head, long slim body, about 9 heads tall |
| aline | triangle silhouette for a retro poster |

## Styles

Each card gives the default look, what the code draws, and the line to add to an image-model prompt. Every image-model prompt starts the same way: "Same character as the attached sheet. Keep the outfit, colours, props and accessories exactly. Redraw in this style:"

| # | Style | Look | Code draws | Image-model line |
| --- | --- | --- | --- | --- |
| 1 | flat | natural | the cut-out on a soft studio backdrop | (no restyle: a clean cut-out) |
| 2 | cel | chibi | flat cel colours, ink lines, bold outline | 2D cel-animation character, flat colours, clean ink outline, big expressive eyes |
| 3 | soft3d | storybook | smoothed painterly 3D-ish surfaces | soft stylised 3D, painted textures, warm light |
| 4 | toon3d | kid3d | rounded shading from a height map, gloss, rim light, bigger eyes | modern 3D animated family film character, big expressive eyes with catchlights, soft rounded shapes, subsurface skin, warm three-point studio light |
| 5 | lowpoly | kid3d | triangle facets lit from one side, no lines | low-poly 3D model, flat-shaded facets, simple geometric face, soft studio light |
| 6 | bricks | kid3d | toy-brick stud mosaic with bevels | built from plastic toy bricks, studs visible, flat plastic colours (never name a brand) |
| 7 | clay | kid3d | lumpy clay, fingerprints, soft bump light | handmade stop-motion clay puppet, fingerprint texture, felt fabric, bead eyes, small set |
| 8 | marker | kid3d | marker cel fills, hard shadows, heavy contour | alcohol-marker comic illustration, hard shadow shapes, heavy brush-pen outline |
| 9 | collage | squat | torn paper pieces with white edges and shadows | cut-paper collage, torn edges, layered paper with soft shadows, no drawn lines |
| 10 | woodcut | kid3d | sumi keyline, flat blocks off register, wood grain | ukiyo-e colour woodblock print, carved black keyline, flat colour blocks, wood grain, washi paper |
| 11 | popart | natural | halftone dots, bold outline, dotted backdrop | pop-art comic panel, halftone dots, bold black outline, bright flat colours |
| 12 | oil | natural | oil-paint smoothing | oil painting, visible brushstrokes, rich colour |
| 13 | watercolour | natural | soft washes, bleeding edges, paper | loose watercolour, soft washes bleeding past the lines, white paper showing |
| 14 | pencil | natural | graphite sketch | pencil sketch, graphite shading on paper |
| 15 | lineart | fashion | ink outline only | clean ink line art, no fill, fashion-illustration proportions |
| 16 | pixel | chibi | 64-pixel sprite with outline | 16-bit pixel-art game sprite, limited palette, one-pixel dark outline |
| 17 | minimal | natural | four flat colours, no detail | minimalist flat vector, four colours, simple shapes, no outlines |
| 18 | retro | aline | three-ink screen print, off register | mid-century screen-print poster, three inks, slight misregistration, A-line shape |
| 19 | crossstitch | natural | one thread X per grid cell on linen | cross-stitch embroidery on linen, every stitch visible |
| 20 | silhouette | natural | dark figure with gold edge lines | shadow-puppet silhouette with fine gold edge lines, glowing backdrop |

## What usually goes wrong

- **Black clothes go muddy** in woven, glass and watercolour styles. Say so on the board, or lift the blacks.
- **Small red props** (yarn, a flag) vanish when the colours are reduced. The code paints them back, but only for small red areas: a red jersey stays as it is.
- **Busy patterns** (embroidery) turn into noise in the posterised styles. Use the flat or cel versions for close-ups.
- When the user says "each one should be drawn differently", change the **proportions and shapes**, not just the filter. That's what `--look` is for.
