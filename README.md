# basen
Type 255 in decimal and basen shows 11111111, 377, 255 and FF at the same instant, plus a fifth row for any base from 2 to 36 that you pick.


## Quick start

```
python3 app.py
```

Python 3.8 or later with tkinter. From a release download, use `python3 basen.pyz` instead. There are no third-party packages.

## How it behaves

The window has an input box, a small spinner that says which base the input is written in, and a block of read-only result fields. Change anything and every field is recomputed immediately. The result boxes are selectable, and each one has its own Copy button that puts a clean value on the clipboard (spaces from digit grouping are stripped before copying, so you can paste straight into code).

Input is forgiving in the ways that help:

- Underscores and spaces inside the number are ignored, so `1111_0000` and `ff ff` both parse.
- A leading minus works. Negative numbers are shown with a minus sign rather than two's complement.
- `0b`, `0o` and `0x` prefixes are accepted when they match the input base.
- Upper and lower case letters are the same digit.

And strict where it matters. A digit that does not belong to the chosen base (a 9 in octal, a G in hex) produces a red message that names the offending character, and the result fields go blank rather than showing stale output.

## Options in the window

- **Input base spinner** with quick buttons for 2, 8, 10 and 16.
- **Custom base** spinner for the fifth output row, 2 through 36. Base 36 uses 0-9 and a-z.
- **Uppercase** toggle for letters in results.
- **Group digits** toggle: binary and hex in groups of four, octal and decimal in groups of three, and anything else in four.
- **Swap input/custom** takes the current number, writes it in the custom base into the input, and exchanges the two bases. Handy for round trips.

## Shortcuts

- Alt+1, Alt+2, Alt+3, Alt+4 set the input base to 2, 8, 10 and 16.
- Ctrl+L (Cmd+L on a Mac) clears the input.
- Ctrl+S (Cmd+S) triggers the swap.
- Ctrl+Shift+C copies the custom-base result.

Note that Alt-number combinations may be intercepted by some window managers on Linux; the buttons next to the spinner do the same job.

## Remembered between runs

On exit it writes the input base, the custom base, both toggles and the last number you typed. The file is `~/.config/basen/settings.json`, or `%APPDATA%\basen\settings.json` on Windows. A broken or hand-edited file is ignored field by field and defaults are used for anything that does not make sense, such as a base of 99.

## Limits worth knowing

- Integers only. There is no fractional part (no 0.1 in binary), which would need a decision about precision that this tool does not make.
- Python integers are arbitrary precision, so very long inputs work, but the window does not wrap and will clip them. Scroll inside the read-only fields with the arrow keys.
- No bit-width or two's complement view, and no floating-point inspector.
- The app does not interpret text such as "1e3".

## FAQ

*Why does 0 show as just 0 in grouped mode?*
Because there is nothing to group.

*Can I enter a base-36 number?*
Set the input base spinner to 36 and type digits and letters. Try "zz", which is 1295.

*Why did my base-16 value of "0x" produce an error?*
After removing the prefix nothing remained. The message says "no digits".

*Does it send anything over the network?*
No.

## Ideas for later

Fixed-width views (8, 16, 32, 64 bit) with signed and unsigned interpretation, fractional conversion with a chosen number of places, and a bit-toggle row you can click. These are wishes, not commitments.

## Worked examples

A few things that come up often and how to do them here.

**Reading a colour code.** Set the input base to 16 and paste `1e90ff`. The decimal row shows 2003199. For the individual channels, enter `1e`, `90` and `ff` one at a time and read the decimal row: 30, 144 and 255.

**Checking a Unix permission.** Set the base to 8, type `755`, and read the binary row: 111101101. Split in threes you have rwx for the owner, r-x for the group, r-x for everyone else.

**Making a short ID.** Take a decimal counter, say 1000000, and set the custom base to 36. The custom row gives `lfls`, four characters instead of seven. Switch the base spinner to 36 and type `lfls` to confirm it goes back.

**Powers of two.** Type `1` in binary and keep appending zeros. The decimal row doubles each time. Turn on grouping to make long runs of zeros readable.

**Negative values.** `-ff` in base 16 is -255 in decimal and -11111111 in binary. If you need an 8-bit two's complement pattern you have to compute it yourself for now; see the roadmap.

## What is happening under the hood

Parsing is done by hand rather than with the built-in int() call. That lets the program produce an error message naming the specific character, and lets it accept underscores and spaces. The digit alphabet is the ten digits followed by the 26 lowercase letters, so a digit's value is simply its position in that string. Formatting is repeated division by the base, collecting remainders.

The five result fields are tkinter Entry widgets in read-only mode. This is a deliberate choice over labels so that you can drag-select part of a value with the mouse. Updates are driven by variable traces on the input text, both base spinners and both checkboxes, which is why there is no Convert button.

If the base spinner is empty or contains something that is not a number while you are in the middle of typing, the message line asks for a base from 2 to 36 and the results stay as they were until the box holds a valid value.

## Troubleshooting

- The window opens but the shortcuts do nothing: click inside the window once. Keyboard focus may still belong to another application.
- A base spinner will not accept 37 or 1. The result area shows the range message and the numbers do not update until the base is valid again.
- The saved last value looks odd on startup: if the saved base is no longer valid for the saved text, the red message appears. Change the base or clear the box.

MIT, see LICENSE.
