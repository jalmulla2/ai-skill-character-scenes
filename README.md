# Character scenes: an AI skill for consistent characters

A skill for Claude, Gemini or any assistant that loads skills. It keeps the same AI character looking the same from a reference sheet to a scene photo to a short video. Where the assistant can generate images or video, it makes them itself. Otherwise it writes the prompts, and you run them in whichever image or video model you prefer. The prompts aren't tied to any one tool.

## What it does

The skill works in four modes. Each can be used on its own, and the output of one is the reference for the next.

| Mode | Makes | Needs |
| --- | --- | --- |
| 1 Character | one realistic four-panel reference sheet (face front, face side, full body front with no head, full body back), and style versions of it | name, role, look, outfit, face |
| 2 Pixel | a pixel-art version of the character, and its SVG | the realistic sheet |
| 3 Scene | an empty set, then optionally a scene photo with the characters placed in it | place, mood, who stands where |
| 4 Video | clips with one locked camera angle each (the default Simple route), or multi-angle shots on request | the empty set and the character sheets |

Before each step, the assistant asks for the missing details in up to four questions. Every question has an **Auto** option, so you can let it choose and change anything afterwards.

It also covers the things that usually go wrong:

- faces that drift between panels, scenes and clips
- characters drawn bald, or with a beard in a panel meant to have no head
- logos and branded clothing, attached as reference images in a fixed order
- modest Gulf dress for women, and Gulf national dress described by shape so the model draws it right
- a simple default for video: one locked camera angle per clip, no moving furniture, and a background that is scenery only, so characters and props stay consistent
- spoken lines in Arabic or English, one speaker per shot, subtitles added in the edit
- trying a character in other styles: the style lab redraws the real sheet in 20 styles (3D animated, claymation, low-poly, toy bricks, marker comic, paper collage, woodcut, pixel and more), each with its own proportions, with no image model needed

## Install

**Claude.ai or the Claude desktop app:** download this repository as a zip, then upload it in Settings > Capabilities > Skills.

**Claude Code:** copy the folder into `~/.claude/skills/character-scenes/`.

**Gemini:** download this repository as a zip and unzip it. In Gemini, open the skills settings, choose Upload skill, then select the unzipped folder (it has `SKILL.md` at the top). If Gemini asks for files one at a time, add `SKILL.md` first, then the rest.

Then ask for something like "make a character sheet for an IT support agent", "make a pixel version of her", "an empty office set for two people" or "an 8-second clip where he says hello".

## Your own settings

Add a `personal.md` file beside `SKILL.md` to set your defaults: where your sheets and SVGs are filed, the spoken language for videos, and any recurring cast of characters. The skill reads it first. Keep it out of any public copy.

## Files

- `SKILL.md`: the skill: modes, intake questions and prompt templates
- `references/sheet-prompt.md`: the full reference-sheet prompt, with wording that works and fix-up follow-ups
- `references/pixel-characters.md`: the pixel-art prompt and the steps to turn the PNG into a clean SVG
- `references/style-catalogue.md`: the 20 styles and 7 proportion looks, the style-lab steps, and an image-model prompt line for each style
- `references/motion-design.md`: style card, storyboard and review rules for motion graphics built in code
- `scripts/style_lab.py`: cuts a character out of its sheet, changes its proportions and draws it in any style, or a board of all of them (Python with numpy, OpenCV, SciPy and Pillow)
- `scripts/pixel_to_svg.py`: turns the pixel PNG into an SVG plus a lineup image beside the base figure (Python with numpy and Pillow)

