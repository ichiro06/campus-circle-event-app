# Android bottom-tab icons

Official Google Material Symbols Outlined, pinned at [`10ecc14`](https://github.com/google/material-design-icons/tree/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7). Licensed under [Apache 2.0](./LICENSE). The original transparent 24 dp SVGs were rasterized at 96×96 without modifying the paths. React Native scales and tints them at runtime; no font, dependency, or network fetch is added.

Unselected (outline, `FILL=0`, weight 400):

- `home-outline.png`: [`home_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/home/materialsymbolsoutlined/home_24px.svg)
- `search-outline.png`: [`search_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/search/materialsymbolsoutlined/search_24px.svg)
- `favorite-outline.png`: [`favorite_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/favorite/materialsymbolsoutlined/favorite_24px.svg)
- `person-outline.png`: [`person_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/person/materialsymbolsoutlined/person_24px.svg)

Selected:

- `home-filled.png`: [`home_fill1_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/home/materialsymbolsoutlined/home_fill1_24px.svg)
- `search-bold.png`: [`search_wght700_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/search/materialsymbolsoutlined/search_wght700_24px.svg)
- `favorite-filled.png`: [`favorite_fill1_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/favorite/materialsymbolsoutlined/favorite_fill1_24px.svg)
- `person-filled.png`: [`person_fill1_24px.svg`](https://github.com/google/material-design-icons/blob/10ecc14790612ca8fd164e3f4ffe9c16fc50d5b7/symbols/web/person/materialsymbolsoutlined/person_fill1_24px.svg)

The official search path is identical with FILL=0 and FILL=1. Its selected asset is the official outlined family at weight 700 instead.

Android uses these images for both states instead of the `expo-symbols` font. The Android `SymbolView` draws its glyph as Text. When a tab is selected, Android copies the tab's text, glyph included, into the announcement TalkBack reads. iOS still uses `expo-symbols` (SF Symbols).
