# Sportside website

The landing page for Sportside, an iPhone app for live scores. It is one static page with no build step and no third-party scripts.

| Path | What it is |
| --- | --- |
| `index.html` | The page: markup and styles in one file |
| `img/*.webp` | 3D renders of the iPhone 18 Pro Max with real app captures on screen |
| `img/share.jpg` | The picture shown when the link is shared |
| `render/` | The Blender scripts that make the phone pictures |
| `fonts/` | Anton and Inter, with their licence |

To change a screen, put new 1320 x 2868 captures in one folder under the same names, set that folder and the output folder at the top of `render/phone.py`, run `python3 render/scenes.py -- 1 hero` (needs `pip install bpy pillow`), and save the result as WebP in `img/`.

GitHub Pages serves the site from the `main` branch.
