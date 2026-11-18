# Character scenes: an AI skill for consistent characters

A skill for Claude and Gemini that keeps the same AI character looking the same from a reference sheet to a scene photo to a short video. In Gemini it makes the images itself (Nano Banana Pro for images, Veo for video). In Claude it writes the prompts, and you run them in Google Gemini, Google Flow or Higgsfield. Video routes that need several reference images are always written as prompts for Flow or Higgsfield.

## What it does

The skill works in four modes. Each can be used on its own, and the output of one is the reference for the next.

| Mode | Makes | Needs |
| --- | --- | --- |
| 1 Character | one realistic four-panel reference sheet (face front, face side, full body front with no head, full body back) | name, role, look, outfit, face |
| 2 Pixel | a pixel-art version of the character, and its SVG | the realistic sheet |
| 3 Scene | an empty set, then optionally a scene photo with the characters placed in it | place, mood, who stands where |
| 4 Video | 8-second shots, with or without a spoken line | the set, the sheets or a scene photo |

Before each step, the assistant asks for the missing details in up to four questions. Every question has an **Auto** option, so you can let it choose and change anything afterwards.

It also covers the things that usually go wrong:

- faces that drift between panels, scenes and clips
- characters drawn bald, or with a beard in a panel meant to have no head
- logos and branded clothing, attached as reference images in a fixed order
- modest Gulf dress for women, and Gulf national dress described by shape so the model draws it right
- the limits of the tools: about 5 people per image, 3 reference images and 8 seconds per Veo clip
- spoken lines in Arabic or English, one speaker per shot, subtitles added in the edit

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
- `scripts/pixel_to_svg.py`: turns the pixel PNG into an SVG plus a lineup image beside the base figure (Python with numpy and Pillow)

