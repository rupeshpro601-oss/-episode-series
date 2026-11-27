# Reassemble the full film from its parts

GitHub blocks files over 100 MB, so the 242 MB film is pushed as 3 numbered parts.
Run this in this folder (Windows: use `copy /b`).

macOS / Linux:
    cat The_Chip_King_Who_Fell_for_a_Spy_720p.mp4.part* > The_Chip_King_Who_Fell_for_a_Spy_720p.mp4

Windows (cmd):
    copy /b The_Chip_King_Who_Fell_for_a_Spy_720p.mp4.part00+The_Chip_King_Who_Fell_for_a_Spy_720p.mp4.part01+The_Chip_King_Who_Fell_for_a_Spy_720p.mp4.part02 The_Chip_King_Who_Fell_for_a_Spy_720p.mp4

Then verify the size (253,035,262 bytes) and duration (31:55).
