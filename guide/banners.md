# The wide pictures

Since iOS 27 an App Store page can have a wide header on top (3840x1646), and the app a wide picture in search results (3840x2560).
`FRAMED banners` makes both: the headline and a phone in the middle, two more phones beside them. `FRAMED banners 2 1 4` picks the
slides: the first one gives the headline and the phone next to it, the other two stand at the sides.

With `"android"` in `shots.devices` it also makes `feature.png`, the feature graphic of Google Play (1024x500), from the Android captures.
Google Play does not publish an app without one. Only an Android app? Then it is the only one it makes.

- One clear idea for someone who never heard of the app. In search it has to say at a glance what the app does, so take the
  headline that does that, even if it is not the first slide.
- Apple does not want prices, discounts, web addresses, awards you cannot prove or other platforms in them.
- The store cuts the sides and the top off on some devices. Only the safe area is always whole, so look at that alone too:
  `sips -c 661 1646 --cropOffset 493 1097 header.png --out "$TMPDIR/safe.png"`, and for `search.png` `-c 1030 2168 --cropOffset 765 836`.
- The header and the search picture are optional. The user uploads them in App Store Connect, under Product Page Information, in the
  tabs Header and Search Results, and can see there how each device cuts them. They can be sent in without a new version of the app.
- `feature.png` shows the screens without a phone, because Google advises against devices in it. It is seen small: a headline of two to
  five words. No "best", "#1", "new", "free" or sale, no store badge. Google does not say how much it cuts, so nothing important at the
  edges. With a promo video on the page, a play button can cover the middle. The user uploads it in Play Console, on the main store listing page, under Graphics.

The setting `shots.banners` holds up to three slide numbers. Without it: the first three.
