# Take the screenshots yourself

1. Run the app in the Simulator: use a build that is already installed, or build the project.
2. Get past the start of the app. See "Stop and ask" below.
3. Use the screens the user named, for example "use Home and Stats". If they named none, look
   through the app, suggest 4 to 6 with one reason each, and ask which to use.
4. Open each screen with your Simulator tool, or ask the user to open it. Only look around:
   do not create, edit, send, call, buy or delete anything.
5. Save each one, when the app is past its start screen and done loading. Then open the PNG and check that it shows the right screen:

```sh
FRAMED snap home        # saves marketing/raw/home.png with a clean 9:41 status bar
FRAMED snap de-DE/home  # the same screen in another language, into marketing/raw/de-DE/
FRAMED snap home android   # from the running emulator or connected phone, into marketing/raw/android/
```

Pick screens with realistic sample data: no empty lists, login pages, debug text or real
people's or customers' details. If you are not sure the data is fake, ask before using it. Claims
and numbers inside the screen count as claims too. An iPad Simulator saves
into `marketing/raw/ipad/` once `ipad` is in `devices`, and is refused before that. Use one modern device of each kind
for every screen (a 13-inch iPad). An iPhone Duo Simulator saves into `marketing/raw/duo/` once `duo` is in `devices`. Open it
flat first, with your Simulator tool or by asking the user: folded, the picture would be black, so the command refuses it. The app
looks different there, so check that nothing is cut off or empty. Every device is held the way the app runs: for `landscape`, turn the Simulator first. If several
Simulators run, the command lists them, so add the id. Upright iPhone pictures from `FRAMED shots` cut off about the bottom
6% of the screen, so keep nothing important there.

## Stop and ask

At each of these, stop, say what you see, and wait for the user's answer:

| You see | Ask the user to |
|---|---|
| Login or sign-up | Log in themselves with a demo account. First look in the code for a demo mode or sample data and offer that. Never type, read or ask for a password |
| A code by SMS or email, Face ID, a CAPTCHA | Finish it themselves in the Simulator |
| A permission request (location, contacts, notifications, tracking) | Say whether to allow it |
| A paywall or purchase | Say how to get past it, for example a StoreKit test file. Never buy |
| Real people, colleagues or customers, or you cannot tell | Confirm the data is fake, or switch account. First try a view without names, such as another grouping |
| Empty or junk data ("test", "asdf", old dates) | Add good sample data, or pick other screens |

For "Save Password?" choose "Not Now". After a login, check the first screen before saving
anything: a login that works does not mean the data is safe to show.
