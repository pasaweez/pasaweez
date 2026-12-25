# The gardener

My profile picture. He looks after a zen garden, like the one on [my profile](https://github.com/pasaweez).

<img src="sand-rake.gif" width="260" alt="Pixel art of a gardener in a straw hat and round glasses. He rakes lines in the sand while a leaf falls.">

![The gardener walks through a garden at night and leaves raked lines behind him](night-walk.gif)

## Files

There are three colour sets: `sand`, `moss` and `night`. `sand` is the main one.

| File | Use |
|---|---|
| `sand.png`, `sand.svg` | Profile picture |
| `sand-small.png`, `sand-small.svg` | Small icons. No rake |
| `sand-cutout.png`, `sand-cutout.svg` | No background |
| `sand-rake.gif`, `sand-walk.gif` | Animations. `sand` and `night` only |

## Change him

`draw.py` makes all the pictures. The gardener is a text grid at the top of the file, one letter for each pixel. Change the grid or the colours, then run this from the root of the repository. It needs [uv](https://docs.astral.sh/uv/).

```sh
uv run --no-project --with pillow python mascot/draw.py
```
