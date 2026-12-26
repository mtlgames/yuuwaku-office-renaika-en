# Yuuwaku Office Renaika - English translation v{VERSION}

Unofficial English fan translation of Yuuwaku Office Renaika (PlayStation, Takara, 1998, SLPS-01460).
No game data is included and no pre-patched images are provided: you need your own dump of the Japanese disc.
Please do not share patched images.

## How to patch

Apply the `.xdelta` file to the single-track `.bin` of your dump with xdelta3 (or an xdelta patcher such as
Delta Patcher):

    xdelta3 -d -s "Yuuwaku Office Renaika (Japan).bin" Yuuwaku_Office_Renaika_EN_v{VERSION}.xdelta "Yuuwaku Office Renaika (English).bin"

Make a `.cue` beside it (or copy your dump's and change the file name in it):

    FILE "Yuuwaku Office Renaika (English).bin" BINARY
      TRACK 01 MODE2/2352
        INDEX 01 00:00:00

Your dump (before patching):
    {BASE}
Patched image:
    {PATCHED}

Start the patched game from a cold boot. Do not load emulator savestates made on the Japanese game: they keep
the Japanese text and graphics in memory. In-game saves on a memory card are a separate thing.

## What is translated

Dialogue, menus, system messages, name entry (letters, up to 8 a name), text drawn as graphics, and the name
cards and credits in the movie. Left in Japanese: the title logo, and Nao Agano's route with her profile and
New Year cards (she is a high school student in a romance with an adult, so it was not translated).

## Testing and known issues

Tested in PCSX-Redux, not on real hardware. Scenes after the first game month were checked by jumping to them,
not by playing through. Report problems at https://github.com/mtlgames/yuuwaku-office-renaika-en/issues

The translation was made with extensive AI assistance (Claude by Anthropic). Corrections are welcome.

Yuuwaku Office Renaika is (c) Takara; this project is not affiliated with them.
