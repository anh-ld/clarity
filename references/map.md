# Maps

Coordinates are degrees: `viewBox="west -north width height"`, and a point is `cx=lon cy=-lat`. The script fills in `{{world.path}}`, the world outline.

```html
<figure><svg class="map" viewBox="86 -52 46 62" role="img" aria-label="..."><path d="{{world.path}}" fill="var(--card)"/>
<g fill="var(--deep)"><circle cx="108" cy="-15" r="1.2"/></g>
<g font-size="1.5" fill="var(--card)" text-anchor="middle"><text x="108" y="-14.5">1</text></g></svg></figure>
<ol class="keys"><li><b>1</b>Vietnam</li></ol>
```

- Crop tightly around the points. Far-away places get a small second map: define the outline once as `<path id="w">`, then `<use href="#w">`.
- Sizes, as a share of the viewBox width: labels 4.5%, pin radius 1.5%, numbered pins 2.5% with 3.3% digits.
- Every listed place gets a pin. Nudge pins that overlap, or share one and name each member.
- With more than 8 places, number the pins and name them in `.keys` below the map.
- Set the sea color with `--sea`, clearly different from the land.
