# Reassemble the full film from its parts

GitHub blocks files over 100 MB, so the 390 MB film is pushed as 4 numbered parts.
Run this in this folder (Windows: use `copy /b`).

macOS / Linux:
    cat Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.*.part > Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4

Windows (cmd):
    copy /b Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.00.part+Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.01.part+Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.02.part+Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4.03.part Theranos_The_Nine_Billion_Dollar_Lie_1080p.mp4

Then verify the size (390,221,181 bytes) and duration (41:21).
