# Poster Layout Reel — built in code

A 13-second vertical reel rebuilt 1:1 in the style of the Edita Club "poster layout reel"
reference: 1080x1920, 30 fps, eight poster layouts rendered frame by frame in Python
(PIL), encoded with ffmpeg, with the reference voiceover + sound design synced on the beat.

## Files

- `poster_reel_final.mp4` — the finished reel (1080x1920, 30 fps, 13.1 s, audio)
- `poster_stills/` — one QC still per poster (guide's QC step)
- `render_code/render.py` — the full renderer (posters, captions, giant type, motion, details)
- `assets/` — B&W cut-out subjects used by the renderer
- `fonts/` — Inter (variable) + Archivo Black

## Beat plan (measured from reference.mp4)

| # | Time | Poster | Caption (word timings) | Motion |
|---|------|--------|------------------------|--------|
| 1 | 0.00–1.43 | Light grey, green circle behind man-at-computer + boulder cut-out; QR, barcode, dotted orbit, badge 026, menu strip | getting 0.02 / good 0.60 / at 0.85 / cutting 1.05 | slow push-in 1.00→1.06 |
| 2 | 1.43–3.03 | Green rectangle in thin outline frame, floating grey brain, small green brain top-left, menu strip, giant blurred TALENT sliding at bottom | it's 1.55 / not 1.80 / about 1.95 / the 2.25 / talent 2.40 | brain bob, push 1.02→1.07 |
| 3 | 3.03–4.47 | Black space, planet bottom-left, moon edge top-right | it's 3.40 / about 3.45 / how 3.58 / you 3.76 / decode 3.88 | slow drift + push 1.00→1.08 |
| 4 | 4.47–5.73 | White glow, dark silhouette on pedestal, thin corner lines, EDIT / VHS 026 label | the 4.30 / edits 4.62 / you 4.84 / see 5.02 | push into figure 1.04→1.10 |
| 5 | 5.73–7.20 | Mid grey, STUDIO SOUND logo, green circle, two-people B&W cut-out | either 5.75 / in 6.40 / series 6.55 (slide in from right, motion blur) | push-in on face 1.00→1.22 |
| 6 | 7.20–8.80 | Light grey, koala + penguin, green circle + green dots, menu strip | or 6.80 / animated 7.42 / clips 7.68 (black text) | push 1.00→1.05 |
| 7 | 8.80–10.50 | Black, white corner brackets, DISCOVER tag + lime bar, camera cluster rising | watching 8.72 / the 8.75 / work 8.92 / of 9.16 / other 9.48 / giants 9.88 | push into lens 1.00→1.32 from 9.9 s |
| 8 | 10.50–13.13 | Black, girl in space helmet drifting left, giant grey "getting good" type behind | and 11.10 / interpreting 11.20 / it 11.56 / in 11.84 / your 11.92 / own 12.04 / voice 12.26 | push 1.02→1.10 |

Unspoken words show as grey ghosts and fill to white (black on light poster 6) on the exact
word, rising a few px and sharpening out of a light blur. Poster changes are hard cuts with a
1–2 frame horizontal whip blur. Transcript timings measured with Whisper (base.en).

## Re-render

```bash
pip install pillow numpy imageio-ffmpeg
python render_code/render.py          # writes out_frames/*.png (394 frames)
ffmpeg -framerate 30 -i out_frames/f_%04d.png -i reference.mp4 \
       -map 0:v -map 1:a -c:v libx264 -crf 17 -pix_fmt yuv420p -r 30 \
       -c:a aac -shortest -movflags +faststart poster_reel_final.mp4
```
