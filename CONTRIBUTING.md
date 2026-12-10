# Contributing

Bug reports and small fixes are welcome.

**Found a bug?** Open an issue with the command you ran, what it printed, and your macOS version. If a picture looks wrong, add it.
Leave out screenshots with real people's data.

**Want to fix something?** Run the checks before and after:

```sh
python3 tests/check.py
```

They need no Chrome and no voice. If you change how something looks, add a picture from before and after to your pull request.

**Want to add something big?** Open an issue first, so you don't build it for nothing. Three things stay as they are:

- The pictures need only macOS' own Python, without packages.
- No API keys, and no uploads to a store.
- It never makes up a claim about an app.

How it is built: [`docs/internals.md`](docs/internals.md).
