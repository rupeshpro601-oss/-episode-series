# Reassemble the full film from its parts

GitHub blocks files over 100 MB, so the 232 MB film is pushed as 3 numbered parts.
Run this in this folder (Windows: use `copy /b`).

macOS / Linux:
    cat McMillions_The_Man_Who_Sold_Millionaires_720p.mp4.part* > McMillions_The_Man_Who_Sold_Millionaires_720p.mp4

Windows (cmd):
    copy /b McMillions_The_Man_Who_Sold_Millionaires_720p.mp4.00.part+McMillions_The_Man_Who_Sold_Millionaires_720p.mp4.01.part+McMillions_The_Man_Who_Sold_Millionaires_720p.mp4.02.part McMillions_The_Man_Who_Sold_Millionaires_720p.mp4

Then verify the size (231,587,281 bytes) and duration (31:16).
