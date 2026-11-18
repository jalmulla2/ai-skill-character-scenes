# Pixel characters

## The base figure

Every character is `Base Figure Pixel.svg` dressed: bald, bare-chested, grey shorts, bare feet, a round head about half the height, dot eyes, a one-block dark outline `#25251D`, one shade step. Headwear and props stay inside a 60 x 76 block box (`Base Figure Template (box).png`).

## Drawing one

Attach, in order:
1. his realistic sheet
2. `Base Figure Template (box).png`
3. optionally, his current pixel version

```
Dress this pixel figure as the character in image 1. Keep the figure's head size, face, body, arms, hands and feet exactly as they are. Same canvas, same block size and same position. Keep all headwear and props inside the dashed box (60 x 76 blocks) and do not draw the box. Flat colours, dot eyes, the same grey ground shadow. Use only these colours: [hex codes for the character].
```

Image models often keep their old proportions inside an existing chat; if so, start a new chat with the template.

## Converting the PNG to SVG

If you can run Python, run the script beside this skill (it needs only numpy and Pillow):

```
python scripts/pixel_to_svg.py "<image>.png" "<Name>"
```

It writes `<Name> Pixel.svg` and `<Name> Lineup.png` (the character beside the base figure, same body scale, same floor line) next to the image, following the steps below. Show the lineup and check it. If you can't run Python, follow the same steps by hand, or hand the PNG to an assistant that can.

1. Detect the block grid from edge peaks: usually about 20 px blocks on a 2048 px image, sometimes 16 or 20.5.
2. Sample the median colour of each cell centre.
3. Flood-fill the light-grey background from the edges. Drop the grey ground shadow only at the feet, never grey beard pixels.
4. Keep connected components of 4 or more cells.
5. Quantise to about 16 colours and snap near-black to `#25251D`.
6. Write one `<path>` per colour from horizontal runs (`M x y h n v1 h-n z`), the viewBox in grid units, `shape-rendering="crispEdges"`, and the standard shadow path first: `#000` at `fill-opacity="0.18"`, three rows under the feet.
7. Show every character at the same body scale (10x for 20 px blocks, so 8x for a 16 px grid) so all bodies match the base figure; only headwear changes the total height.
8. Check the new character against the base figure and the others in a side-by-side lineup before uploading. Small hand fixes (a beard shape, a coat pattern) are fine; say what was changed.

## Where the SVG goes

Beside the character's realistic sheet, as `<Name> Pixel.svg`, with the lineup PNG refreshed. `personal.md`, if present, may name more places.
