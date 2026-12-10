# Header and search picture

Since iOS 27 an App Store page can have a wide header on top (3840x1646), and the app a wide picture in search results (3840x2560).
`ASO banners` makes both: the headline and a phone in the middle, two more phones beside them. `ASO banners 2 1 4` picks the
slides: the first one gives the headline and the phone next to it, the other two stand at the sides.

- One clear idea for someone who never heard of the app. In search it has to say at a glance what the app does, so take the
  headline that does that, even if it is not the first slide.
- Apple does not want prices, discounts, web addresses, awards you cannot prove or other platforms in them.
- The store cuts the sides and the top off on some devices. Only the safe area is always whole, so look at that alone too:
  `sips -c 661 1646 --cropOffset 493 1097 header.png --out "$TMPDIR/safe.png"`, and for `search.png` `-c 1030 2168 --cropOffset 765 836`.
- They are optional, and only for the App Store. The user uploads them in App Store Connect, under Product Page Information, in the
  tabs Header and Search Results, and can see there how each device cuts them. They can be sent in without a new version of the app.

The setting `shots.banners` holds up to three slide numbers. Without it: the first three.
