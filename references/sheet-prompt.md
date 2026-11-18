# Realistic sheet prompt (Gemini, Nano Banana Pro)

One prompt per character, complete on its own (never "see shared block"). Fill every section, in this order.

```
Create a photorealistic character reference sheet of one original character. He is not a portrait of any real or historical person. If a pixel-art reference image is attached, match its outfit, colours and props exactly, but show a real person in real clothing.

CHARACTER
Name and role: ...
Age and build: ...
Skin: ...
Face: face shape, eyes (open), eyebrows, nose
Hair: ...
Facial hair, as separate pieces:
1. ... 2. ... 3. ... [which pieces must not touch; "NOT a goatee, NOT a circle beard" where needed]
Expression: calm and neutral, eyes open

HEADWEAR (always on, never bare-headed)
[shape, not a name Gemini may misread]

CLOTHING (inner to outer)
- Inner: ...
- Outer: ... [the cut, e.g. "a tailored, structured coat fitted at the chest, NOT a loose robe"]
- Trim / detail: ... (colour names with hex codes from the design system)
- Footwear: ...
Keep the outfit to three main colours: ... [when the look gets busy]

PROPS (all must appear)
1. object, material, size, which hand, how held

SHEET LAYOUT
One wide 16:9 landscape image with four equal panels side by side, left to right, separated only by space. Same seamless light-grey (#E6E6E6) studio background, same lighting and same scale in all four panels, the feet on the same floor line.
Panel 1 – FACE, FRONT: head, neck and the tops of the shoulders, so the headwear and outer layers show; camera at eye level, looking straight into the lens. Headwear fully visible.
Panel 2 – FACE, SIDE: the same framing, turned 90 degrees to show his exact left profile.
Panel 3 – FULL BODY, FRONT, NO HEAD: the full outfit from the shoulders down to the soles, as if worn by an invisible person. Nothing above the collar: no face, no head, no beard, no moustache, no hair and no headwear; the space above the neckline is left completely empty background. The hands stay visible. Standing straight, feet slightly apart, props held as described. Every layer, trim and prop clearly visible.
Panel 4 – FULL BODY, BACK: full length from the top of the headwear to the soles, seen from directly behind, same pose. [what shows from behind]

PHOTOGRAPHY AND REALISM
Photorealistic, like a film costume-department reference photograph. Real skin with pores, real hair, real woven fabric with natural weight, folds, seams and stitching, real metal, wood and leather. Soft, even studio softbox lighting with a gentle shadow on the floor, 85 mm lens at f/8, sharp focus throughout, true-to-life colours, very high detail.

CONSISTENCY
The same face, age, hair, outfit, colours and props in all four panels. Natural hands with five fingers each.

AVOID
No text, letters, numbers, labels, captions, logos, borders, frames or watermarks. No stars, crescents, emblems or badges. No cartoon, anime, pixel art, 3D render, plastic or doll look. No extra people, no scenery, no modern items. [No Emirati kandura details, for a Qatari look.]
```

## Wording that works

- Write "headwear always on (never bare-headed)". Never write "no clothing shows" in the face panels: Gemini then draws him bald.
- Describe unfamiliar objects by shape. The shatfa agal is "a flat, level band of gold cords with black-wrapped sections at the sides, no points"; calling it a crown makes Gemini add triangles.
- Qatari dress, spelled out: stand-up collar, buttoned placket, cufflinks, no neck tassel; starched ghutra with a tall peak, ends loose, agal tails down the back.
- Geometric embroidery that belongs to the dress is fine; emblems are not.

## Fix-ups (same chat, at most two tries, then a new chat with the full prompt)

| Problem | Follow-up |
| --- | --- |
| Face differs between panels 1 and 2 | Make panel 2 the exact same man as panel 1, same face, beard and age, only turned to the left. |
| Face or beard shows in panel 3 | Redo panel 3 only: remove the whole face, even the beard. Keep the space above the collar empty. Keep everything else. |
| Bald in the face panels | Put the headwear on in panels 1 and 2 exactly as in panel 4. Keep everything else. |
| Looks cartoon or 3D | Make it a real photograph of a real person in real clothing. Keep the layout. |
| Colour or detail wrong | Change [item] to [exact colour/shape]. Keep everything else. |
| One panel bad | Redo panel [n] only. Keep the other panels exactly as they are. |
