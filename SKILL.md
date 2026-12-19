---
name: "character-scenes"
description: "Makes consistent AI characters in four modes (Character, Pixel, Scene, Video) for any image or video model, generating images or writing prompts. Use for characters, pixel versions, scenes or AI video."
---

# Character scenes

This skill works in any assistant that loads skills, and its prompts work in any image or video model. If you can generate images or video in this chat, make them yourself and show the prompt you used under the result. Otherwise write the prompt for the user to run in the model of their choice, with the images to attach in order. Write every prompt so it works anywhere: say what each attached image is, and never rely on one tool's features or names. Notes about specific tools further down are tips from past runs, not requirements. Four modes, each usable on its own. The output of one mode is the reference for the next.

If `personal.md` exists in this folder, read it first; it overrides the defaults in this file (where files go, the default spoken language, any recurring cast).

| Mode | Makes | Needs |
| --- | --- | --- |
| 1 Character | one realistic four-panel sheet; style versions of it (style lab) | the details below; optional clothing or logo reference images |
| 2 Pixel | a pixel version and its SVG | the realistic sheet |
| 3 Scene | an empty set, and optionally a scene photo with the characters placed | set details; the sheets, for placement |
| 4 Video | clips; default is the Simple route (one locked angle per clip), or a motion-graphics video built in code | the empty set and the character sheets; for motion graphics, a style reference and brand assets |

## Choosing the mode

Take the mode from the ask: "make a character", "create him/her" or "try her in other styles / make him 3D / cartoon version" = Character; "pixel version" = Pixel; "the office / room / set / background" = Scene; "video / animate / clip / make him say / motion graphics" = Video. An ask that spans several runs them in order, one mode per reply, so the user can run each prompt before the next. If the mode is unclear, ask which one.

## Intake: ask, or Auto

Each mode has a short list of details (below). Before writing a prompt:

1. Take every detail already given in the conversation or visible on an existing sheet or photo. Never ask again for those.
2. Ask for the rest once, in one message (or one call of a question tool, if you have one): at most 4 questions, the most decisive first, grouped as listed under each mode. Every question offers **Auto (you choose)** as an option.
3. "Auto", "you decide" or no answer while he is away: fill the missing details yourself and list your choices in one line above the prompt, so the user can change any.
4. "Auto for the rest" or "auto for the look" applies Auto to those details only.
5. A detail that changes everything downstream (gender, outfit type, number of characters) is never guessed silently: ask, or state it first in the Auto line.

### Character details (four questions)

1. **Name, role and role prop.** Invented names only, never the name of a real colleague or public figure; in Auto, pick a common Gulf name and add "check no one at <org> holds this role with this name". The prop shows the role (IT: tablet, headset; HR: clipboard or handbook, lanyard).
2. **Gender, age, nationality and style.**
3. **Outfit:** national dress, team kit, uniform, office wear or other. When the user asks for specific clothing (a team kit, a company uniform, a branded jacket) or a logo on it, ask for reference images: a photo of the garment on its own and the logo file. With no references, describe the clothing in words and leave logos off.
4. **Face and expression:** facial features (face shape, eyes, eyebrows, nose, skin, hair, facial hair, glasses, any distinguishing mark such as freckles or a dimple) and the expression and personality (calm, cheerful, serious, playful, geeky). On the sheet the expression stays mild with eyes open; stronger expressions belong in scenes and videos.

Also settle the **use**: a recurring cast or a one-off project (decides where files go). Take it from context; ask only if unclear.

### Pixel details

- Which realistic sheet; colours as hex codes (Auto: taken from the sheet).

### Scene details (four questions)

1. Place and time of day.
2. What the room should say through its objects (the department, care for staff, football, tech); mood and light (default: bright, warm and welcoming). Logos: none by default; only when asked, and from an attached image.
3. How many characters, and where each stands or sits; camera height.
4. Whether to make a scene photo with the characters placed, or let Video combine the photos directly. For a scene photo, each character's pose and facial expression.

### Video details (four questions)

1. Which images exist (set, sheets, scene photo). Simple route unless the user asks for multi-angle shots.
2. Who is in the shot and who speaks; the exact line, or the message to put into words. Language: ask (Auto: the language of the conversation); subtitles are added in the edit, in the spoken language and a second one if the audience needs it.
3. What happens: actions, gestures and facial expressions (smiles warmly, raises his eyebrows in surprise, nods, winks), camera move and sound.
4. How many clips, and how long each.

## Mode 1: Character

Use the template in [references/sheet-prompt.md](references/sheet-prompt.md): four panels in one 16:9 image (face front and face side, full body front with no head, full body back). One prompt per character, complete on its own. Rules:

- **Headwear.** With Gulf dress: always on ("never bare-headed"). With a kit or other no-headwear look: "Headwear: none; hair fully visible in every panel; never bald, never a hat." Never write "no clothing shows" in the face panels: Gemini draws him bald.
- **Women.** Modest Gulf dress by default: a shayla wrapped around the head and under the chin, covering the hair and neck, face fully visible, NOT a niqab (unless asked); long sleeves (a white long-sleeved top under a short-sleeved shirt); an ankle-length skirt or abaya. Add "No visible hair" to AVOID.
- **Facial features in detail**: face shape, eyes (always open), eyebrows, nose, skin, any distinguishing mark, each its own phrase, so the face stays the same across panels and later scenes.
- **Facial hair as numbered separate pieces**, saying which must not touch; add "NOT a goatee, NOT a circle beard" where needed.
- **Describe by shape, not by a word Gemini misreads** (the shatfa agal is a flat, level band of gold cords, never "a crown").
- **Describe the cut**, not only the garment's name ("a tailored, structured coat fitted at the chest, NOT a loose robe").
- **Name the national style and rule out the neighbour** (Qatari, not Emirati).
- **Three main colours** when a look gets busy.
- **Eyes open on every sheet**; eyes closed, singing and other acting belong in scenes.
- **No stars, crescents, emblems or badges**; geometric embroidery that belongs to the dress is fine.
- **Clothing and logo references.** When the user supplies them, attach clothing first, then logos, and open the prompt by saying what each image is ("Image 1 is the team shirt and image 2 is the team crest"). Describe the clothing in words too (colour, pattern, collar, cuffs, stripes, trim), since a reference alone often comes out wrong. Place each logo by position ("on the left side of the chest, over the heart, small, sharp and exactly as in image 2"). Leave out maker's logos and sponsors nobody asked for. AVOID then reads "no emblems or badges other than the supplied logo" and allows that logo's own text. References show the garment alone: never a photo of a real person wearing it.
- **Chest details** (logo, lanyard, badge): frame panels 1 and 2 from the top of the head down to mid-chest, not to the tops of the shoulders, or the detail never shows. Otherwise the face panels stop at the tops of the shoulders.
- **Role tells.** Each character gets a role prop and one look trait. Characters who will share a scene differ clearly in age, hair and props.
- **Style versions (style lab).** To show a character in other styles, start from the real sheet, never a figure drawn from shapes in code. Run `scripts/style_lab.py` (cut out, join head to body, then a board of up to 20 styles, each with its own proportions) and show the board before anything else. Code changes proportions, shapes, line, colour and finish. It can't change the pose or redraw the face: for that, or for a true 3D-film look, use the style's image-model line from [references/style-catalogue.md](references/style-catalogue.md) with the sheet attached. When the user says the styles look too alike, change the proportions (`--look`), not only the filter.
- **Mini or cartoon version**: from the finished sheet, "a stylised 3D animated version, about four heads tall, a cartoon version of the adult, not a real child", keeping the same facial hair and outfit so it reads as the same person.
- **Trying a new look**: first ask for one image with three outfit options side by side.
- **Keeping a face while changing clothes**: attach his current sheet "for face, facial hair and build only".
- **Small changes** (hair, beard, expression, one prop): a follow-up in the same chat, "Change only <x> in all four panels. Keep everything else exactly as it is", rather than a new sheet.
- Characters inspired by real or historical people: never name the person; always "not a portrait of any real or historical person".

## Mode 2: Pixel

Every pixel character is the base figure dressed, drawn in an image model from the realistic sheet and the boxed template, then converted to SVG with `scripts/pixel_to_svg.py`. Prompt and conversion steps: [references/pixel-characters.md](references/pixel-characters.md).

## Mode 3: Scene

### 3a Empty set

No people. Describe the set as if photographed before the actors arrive, with clear, named spots for each character. Attach nothing, unless a logo was asked for.

```
A photorealistic empty set, no people. [Place, time of day]: [what the place should feel like].

Set: [walls, floor, furniture, props, light sources], arranged so that [spot A] and [spot B] are empty and clear for [n] people to [sit/stand]. [Objects that say what the place is: framed certificates with fine print too small to read, trophies, a noticeboard with nothing legible, a hospitality tray.] [Small props that belong to a specific character placed beside their spot, e.g. a glass of karak tea beside the right cushion.]

Camera and light: wide 16:9, eye level for [seated/standing] people, 35 mm lens. [Light quality, haze, mood; default bright, warm daylight, high-key, no dark corners]. Realistic textures, like a film set photographed before the actors arrive. No people, no photos of people, no readable text, no logos.
```

Keep the camera height right for the action (floor level for a majlis, standing height for an office or a market).

### 3b Scene photo (optional)

Attach in this order: the set, then each character sheet (at most 4 sheets with the set, so 5 images; over 5 characters, add the rest in a second edit).

```
Image 1 is the set. Image 2 is [Name] and image 3 is [Name]: use their sheets as strict identity references and keep each one's face, hair, facial hair, headwear, outfit, colours and props exactly as on their sheet. Do not mix features between them. Keep the set in image 1 exactly as it is: same layout, lighting, camera angle and objects.

Place [Name] on [spot A], [pose], [facial expression], [what they are doing with their prop].
Place [Name] on [spot B], [pose], [facial expression], [reaction to the other].

Match the light and shadows on them to the set. Photorealistic, like a still from a film [comedy/drama/corporate film]. No text, no extra people.
```

For comedy, write a clear contrast in one frame: one character oblivious, the other visibly reacting (e.g. one singing loudly with eyes closed; the other glaring over his page, eyebrows crushed, moustache bristling).

## Mode 4: Video

### Default: the Simple route

Use this route unless the user asks for multi-angle shots. It keeps characters and props consistent in any video model.

- **Inputs:** image 1 is the empty set (Mode 3a) and the character sheets follow, in the order the prompt names them. Attach no frames that already have people in them.
- **One locked camera angle per clip:** "One continuous N-second shot from the camera angle of image 1. The camera is locked on a tripod and never moves, cuts or changes angle."
- **One action per clip**, finished by the end, so cuts between clips are clean. Merge story beats that share a place into one clip, so the video needs fewer clips.
- **At most 2 or 3 faces per clip.** More people are shown from behind.
- **No furniture that moves.** People who sit are already seated from the first moment and stay seated, and people who stand stay standing. The set has exactly as many chairs as people. Never have someone walk in and sit down, because models add chairs and make people jump around. A meeting room with everyone seated works well.
- **The background is scenery only.** The set can be full of detail, but the characters never touch, pick up or move anything in it. A prop they use is already in their hands or in front of them at the start. Write: "They never touch, pick up, move or use anything in the room; every object stays exactly where it is in image 1."
- **Continuity guards:** "Each person stays one continuous person in one place: nobody vanishes, reappears or swaps places." "Never show the sheets, their grey backgrounds or their panels."
- **If the model uses image 1 as the first frame**, the clip opens on the empty set: have people enter in the first second, or animate a still of them already in place. If the model can continue or extend a clip, use that to join clips.
- **Cost:** before generating anything that spends credits, quote the cost per clip and for the whole plan.
- **Sound:** keep the model's music if it fits. Leave the narrator out of the clips.
- **Voice-over:** write one prompt for the whole video. Give each clip its own line with the clip's name and start time, and finish every line before the next clip begins. Use short lines of about 2 words per second. Close with the end card lines (who it is from, the occasion). Add a voice note: the speaker, the tone, the language and the accent. Give the subtitles under it, one line per voice-over line, in both languages when the video is bilingual.
- **Plan file:** one document with the clips in order and, for each clip, the images to attach, the length and the prompt, then the voice-over.

### Motion-graphics route (animation built in code)

Use this when the user wants an animated video (vector art, line art, paper cut, kinetic text) rather than AI footage, or when AI clips keep drifting. The assistant draws and animates it in code and renders the video itself; no image or video model is needed, and the same characters and sets can be redrawn in the chosen style.

Read [references/motion-design.md](references/motion-design.md) first: it holds the style card, the rules that keep scenes from looking like slides, the character rules and the review loop.

1. **Reference first.** Ask for one animation the user likes (a link, a saved video or screenshots). Write its style card (palette, type, motion, rhythm, layout, signature moves), then adapt those principles. Never copy its assets, characters or brand.
2. **Brief:** audience, message, brand (colours, fonts, logo), duration and format (16:9, 9:16 or 1:1), on-screen language(s), sound.
3. **Style options:** the same frame in three to five contrasting styles in the brand palette, on one board, so the user picks a direction before any animation.
4. **Storyboard:** one line per scene with time, visual, on-screen text and voice-over line.
5. **Prove the look, then a short test:** style frames (and a cast lineup if there are characters), then a 5-second test or the first batch. Run the review loop on every batch before sending it.
6. **Batches, then the full video:** build the rest in batches the user checks, then render the full video at the agreed size and frame rate. Keep the source scripts beside the video so any scene can be changed and re-rendered.

Any animation library works (for example a browser library, an SVG or Python renderer, or a video-in-code framework). Check a third-party tool's code before installing it.

### Multi-angle routes (when the user asks)

Pick the route from the images the user has:

| Route | Images | When |
| --- | --- | --- |
| References | the set plus the sheets | any model that takes reference images |
| First frame | one scene photo | models that open on an exact image; the route for more than 2 characters |
| First and last frame | two photos | models that take start and end frames; for transformations (shrink, grow, swap places) |

One 8-second beat sheet per shot, 3 to 4 actions, ending on the payoff:

```
[Ingredients: Image 1 is the set: keep it exactly as it is. Image 2 is [Name] and image 3 is [Name]: keep each one's face, hair, headwear, outfit and props exactly as on their sheet. Do not mix features between them.]
[First frame: Animate this exact image as an 8-second [comedy] shot.]
[Who is where, framing.] [Name] looks into the camera with [facial expression] and says in clear, friendly Modern Standard Arabic[, in a female voice]:
«[line]»
[Gesture or change of expression tied to a word in the line.] [The other character's reaction and expression; payoff.] [Small ambient motion: flames, smoke.] Camera: [slow push in / pull back / orbit]. Light: [matching the set]. Keep faces and outfits exactly as in the references. Sound: [voice], [music], [one or two effects], [ambience]. No text, no subtitles, no extra people.
```

Shots with no speech drop the line and keep the rest.

Speech and shot rules:

- One speaker per 8-second shot, at most about 18 words (Arabic) or 20 (English). Two speakers = two shots; in Flow, use Extend on the first shot for the second.
- Arabic lines are Modern Standard Arabic, written for speaking, with Western numerals.
- In Arabic lines, spell English product names in Arabic letters inside the spoken line so the voice says them (جيميناي); subtitles keep the English name.
- Expressions are written as visible actions ("raises his eyebrows and grins"), not feelings ("feels happy").
- Always end with "No text, no subtitles". Give the subtitle line under each prompt; subtitles go in during the edit.
- Unclear speech: make the clip without the line, then lip-sync a recording onto it in Higgsfield.
- Faces drift: run it again with the scene photo plus up to two sheets attached (3 images at most for Veo).
- If the clip feels rushed, cut the beat list, don't speed it up. Ending on an earlier beat is often funnier.
- Overlays for an edit: make a still of the character on a flat pure green (#00FF00) background, then animate it with "plain green background throughout".
- Longer pieces are several 8-second shots joined afterwards. For a whole video, write the script first as a scene table (time, visual, spoken line, subtitle, source).

## Limits to plan around

These come from past runs in specific models. Check the limits of whatever model you use.

- Nano Banana Pro holds up to **5 people** from up to 14 reference images. More than 5 in one image drift: build in steps (5 first, then add the rest by editing).
- Veo takes up to **3 reference images** and makes **8-second** clips. For more than 2 characters, animate a finished scene photo instead of the separate sheets.
- One chat per character sheet, so faces don't carry over. Follow-up edits go in the same chat, but after two failed edits start a new chat with the full prompt.
- Never attach photos of real people, especially children, as references; describe the outfit instead. A product photo of clothing with no one wearing it is fine.

## Where things go

Keep one realistic sheet per character, named `<Name> Character Sheet.jpg`; a new sheet replaces the old one. Keep a short written description of each recurring character and change it first, then redo the sheet and pixel version from it. One-off project characters live with that project, apart from the recurring cast. Downloads often arrive with generic names (such as `Gemini_Generated_Image_xxxx.jpg`): open each to see who it is, then rename and file it.

## Checklist

```
- [ ] Mode chosen; missing details asked once, or filled in Auto and listed
- [ ] Names invented, not real people
- [ ] Specific clothing or logos: reference images asked for and attached in the stated order
- [ ] Recurring cast: its descriptions changed first (see personal.md, if present)
- [ ] Character: one complete prompt; facial features in detail; headwear rule right for the look; eyes open; panel 3 headless; chest framing if a logo or badge matters
- [ ] Sheet checked (faces match across panels, props, colours, logo, no extra emblems, dress details) and filed as "<Name> Character Sheet.jpg"
- [ ] Style versions: built from the real sheet; head join checked; board shown before animating; proportions differ between styles; pose or face changes go to the image model
- [ ] Pixel: base figure kept, inside the box, lineup checked, filed
- [ ] Scene: empty set with a named spot per character; logos only if asked; scene photo images in the stated order, ≤ 5 people per generation
- [ ] Video (Simple route): empty set + sheets only; one locked angle and one action per clip; nobody sits down, stands up or moves furniture; nobody touches the set; continuity guards; cost quoted; one timed voice-over for the whole video with subtitles
- [ ] Video (motion graphics): style card written, reference not copied; style picked from options; storyboard; style frames and cast lineup checked; review loop run on every batch; no slide-like scenes
- [ ] Video (multi-angle): route matches the images; expressions written as visible actions; one speaker per shot; line within the word limit; "No text, no subtitles"; subtitle given
```
