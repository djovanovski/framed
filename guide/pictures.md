# Store pictures

## Plain or joined-up

`FRAMED shots` puts every headline at the top centre (with `landscape`: left of the phone, above the iPad). `FRAMED panorama`
makes one long picture cut into slides. Ask which one the user wants, or make both; they go to different folders. It has three looks, `shots.look`:

- `circles`: tilted phones, circles and art run across the cuts, and the headline moves around (top left, at the bottom
  in a circle, top centre). Lively, and closer to the app's own background.
- `hills`: one hill in the first `grad` colour runs under all pictures, phones stand straight, the headline is above and
  below in turn, and art sits on every cut. Bolder, and every screen is easy to read. Two looks in one go? Render one, change `look` and `out`, render the other.
- `ribbon`: one silk band in the `grad` colours flows through all pictures, on a plain, best nearly white `bg`. Large headlines, `line1` small and `line2` large
  (keep that one to about 12 characters). The first picture shows two phones, its own capture and the second one's; every fourth hangs from the top with the headline below. `/framed:viral` uses it.

For all of them:

- Order of the pictures: the first one sells the app, so start with what makes it different, in a bright, full screen.
  Never open with a problem, a dark screen or an empty one.
- With `circles`, slides 2, 5 and 8 hold the headline in a small circle, so give them the shortest ones.
- Art makes it look like this app and no other. Look in the project for something people know from the app:
  a moon, a coin, a character, an object from the game. Try the asset catalog, the app icon's layers,
  drawings in code (a SwiftUI `Shape` or `Canvas` can be copied to SVG with the same colours). Use only art
  that belongs to the app, with a transparent background. Copy it to `marketing/art/` and list it:
  `"art": ["marketing/art/moon-1.svg", "marketing/art/moon-2.svg"]`. With `circles` one or two pieces sit on every three
  slides, with `hills` and `ribbon` one on every cut, in turn, so a series can change from slide to slide, for example a moon that grows. No good art? Leave it out.
- `theme.shapes`: two hex colours for the circles, or for the band of `ribbon`. Without it they come from the theme.
- Not for `landscape` apps or right-to-left languages.

## More settings, inside `shots`

- `duo` is the foldable iPhone Duo, open and lying flat. Apple asks for its pictures from April 2027 for apps built with the iOS 27.1
  SDK or later; before that they are optional, and the store page then shows a badge for it. Only from `FRAMED shots`: `FRAMED panorama` leaves it out, the video and the banners use the iPhone.
- `landscape`: `true` for an app that runs sideways. Captures and pictures are then sideways too
  (2868x1320, 2752x2064, 1920x1080); the video stays vertical and shows the phone lying down. Not for `FRAMED panorama`.
- `art` (only for `FRAMED panorama`): pictures from the app's own project.
- `look` (only for `FRAMED panorama`): `circles` (default), `hills` or `ribbon`.
- `focus` and `tags`, per slide (only for the `ribbon` look): `focus` is the part of the capture that comes out of the phone, larger (not on the first picture or an iPad), as [left, top, right, bottom] from 0 to 1,
  the same one `FRAMED ad` uses. `tags` is one or two short labels, up to 26 characters, for example `["Works offline"]`. They are claims too. In another language they go in the headlines file, next to `line1`.
- `art` on a slide (only for the `ribbon` look): one drawing or cut-out that stays whole inside that picture, for example an Apple Watch with the app on it: `{"src": "marketing/art/watch.png", "spot": "bottom-right"}`.
  `spot` is `top-left`, `top-right`, `bottom-left` or `bottom-right` (the default). It goes to the first free place from that corner, clear of the headline, `focus`, the labels and the art on the cuts, and may cover a corner of the phone.
  Look at it, and try another corner if it hides something. Use this for anything that must not be cut in two; `shots.art` always sits on the cuts.
- `sizes`: only when a store changed its sizes and this tool is not updated yet, for example
  `{"iphone": [1320, 2868], "ipad": [2064, 2752]}` as [width, height]. Text and phone grow or shrink with it. If the store refuses
  a picture because of its size, or the user asks, read the sizes on the store's own page and never guess them:
  https://developer.apple.com/help/app-store-connect/reference/app-information/screenshot-specifications/

## Upload

Framed does not upload: the user does it by hand, and you tell them how. App Store Connect asks for the medium
iPhone size (6.1"/6.3"), and these pictures are for the large one (6.9"). Make copies for the medium slot, and put the originals in the 6.9" slot:

```sh
mkdir -p medium && sips -z 2622 1206 *_iphone69_*.png --out medium     # with `landscape`: -z 1206 2622
```

iPad and Android files go up as they are.
