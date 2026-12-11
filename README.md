# Atelier Noir

A concept storefront for a fictional premium home-décor brand, built as a portfolio
piece. Two products, four page types, a working shopping bag — no backend, no
payment, nothing for sale.

**Live:** https://nsiba-khal.github.io/atelier-noir/

## How it is put together

| File | What it holds |
|---|---|
| `assets.json` | Every image, addressed by **role** rather than by path. Swapping a picture means editing one `file` value. A role with `file: null` renders as a reserved slot at the right aspect ratio instead of a gap or a broken icon. |
| `product.json` | The catalogue. A product with one entry in `sizes` renders without a size selector. Adding a product is an entry here plus its image roles. |
| `build.py` | Generates `docs/` from those two files. No image path and no price is written twice. |
| `src/` | The stylesheet and the two scripts, copied into the build and versioned by a hash of their own bytes. |

```
python build.py
```

writes `docs/`, which is what GitHub Pages serves.

## Notes on the design

Secondary text is Charcoal rather than the palette's Muted Taupe: taupe measures
2.49:1 on the ivory ground, under even the 3:1 large-text floor. Taupe keeps the
dividers and the text on the dark band, where it reaches 5.70:1.

Each image sits on a surface colour measured from that image's own border, not chosen
by eye. The dimensions drawings go further — their backdrops are remapped onto the
page colour exactly, so they need no panel at all.

The imagery is computer-generated. The brand, the products, the prices and the
policies are invented for the purpose of the exercise.
