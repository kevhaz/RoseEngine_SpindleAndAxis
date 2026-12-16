# ELFOS Program Builder

A web page for making the Program files that ELFOS's **Program** page runs. You draw a Greek key or meander on a grid,
or build the program from steps, and see it cut on a preview. It checks the file against the firmware's rules, then
downloads a ready-to-use `.TXT` for the microSD card.

It runs in two places (only the copy on the monitor can send files straight to the rose engine):
- **On the cut monitor:** `http://elfos-monitor.local/builder`, or `http://192.168.4.1/builder` on the monitor's own
  network. There's also a link at the bottom of the monitor page.
- **Anywhere else:** `builder.html` is one self-contained file. Open it in any browser on a phone, tablet or
  computer. It needs no internet connection.

## Using it

1. **Settings.** Choose what you'll set on the Program page: Radial or Axial, Segments or Actual, the axis, and for
   the preview the segment Length, Count per 360° and Patterns. None of these go in the file. The builder uses them
   to draw the preview and to check the pattern will repeat properly.

   **Axis units** (mm or inch) are whatever your rose engine's axes are set up in. **Work diameter** is for the
   preview only: with it, the Cylinder preview shows the true shape. A line under the settings says what one grid
   square becomes on the work, for example "10° around (4.363 mm on Ø50 mm) × 2 mm along", and whether squares come out
   square. **Make squares square** sets the Length that makes them square on that diameter. Set the same Length on
   the Program page.
2. **Draw.** Drag from anywhere on the grid and let go on a point. The builder adds a move from the brass pen to that
   point:
   - straight across adds an **S** move;
   - straight up or down adds an **A** move;
   - anything else adds a diagonal **H…V…** move.

   The faint copies either side show the neighbouring repeats, so you can see whether the next one joins up. Use the
   grid buttons for ½ and ¼ steps.
3. **Steps.** Every line of the program as a card you can edit, reorder or delete. **Add step** inserts after the
   selected card. It offers:
   - cutter in/out and pauses;
   - single motors and two-motor (T) moves;
   - steps that set up and run the Index, Move, Sync, Recip, Rose or MultiSync page;
   - enable/disable, M3/M4 radius, and comments.

   On a page card, a blank field leaves that page's setting as it is.
4. **File.** The file exactly as it will be written, with any problems listed above it. Tap a problem or a line to
   jump to its step. **WS**/**WA** (the segment counts) and the closing **E** are worked out for you.
5. **Download**, copy the file to the microSD card, and pick it on the Program page. On the monitor, with the J20
   link fitted, **Send to rose engine** saves it on the card directly. It asks before replacing a file, and it
   won't send while a cut is running.

**Open…** reads an existing Program file back into steps. **Edit as text** lets you paste or type one. **Library**
keeps programs in the browser on that device.

## What it checks

These rules come from Ed's firmware (`GetGreekKeyDataFromSD` and `Program_FromFile` in `5Rose_C_Methods.ino`), not
only the manual:

- **Blank lines:** a blank line is a "Bad Command", so the builder never writes one.
- **E:** the file must end with `E`. Anything after it is ignored.
- **WS / WA:** these are stored as whole numbers, and the firmware divides by them, so they're never 0.
  - WS is how far one repeat advances in S.
  - WA is how far it advances in A, or its height if it comes back down.
- **Radial and Axial:** in Axial mode the firmware swaps **A↔S** and **H↔V**. The file doesn't change; the preview
  and the checks follow the mode you pick. The builder warns if a pattern won't advance around the work in the
  chosen mode.
- **Line length:** `H` and `T` lines go through a 20-byte buffer, so at most 19 characters after the letter. Numbers
  are written to at most 4 decimal places.
- **Comments:** they need at least one character. The Program page shows up to 25.
- **File length:** at most 2,100 lines are read. Over 300 lines you get a warning: the firmware re-reads the file
  from the top for every line, so long files pause between moves.
- **NT (Index type):** the firmware uses **0 = Divisions, 1 = Degrees**. Ed's manual says 1 and 2, so `NT2`
  wouldn't select Degrees. Opening a file with an `NT` line shows a reminder to check it.

The preview draws what the firmware will do with the pattern moves, cutter in/out, Index runs and Rose runs. The rose
uses the firmware's own formula: axis = amplitude/2 × cos(n/d × spindle angle). Move, Sync, Recip and MultiSync runs
are marked but not drawn.

## Changing it

The page is built from three files:
- `core.js`: reading, writing, checking and tracing. It has no page code, so it can be tested.
- `ui.js`: the interface.
- `builder.src.html`: the page layout and styles.

After editing any of them:

```
python3 build.py      # writes builder.html and ../ESP32_Monitor/builder_page.h (gzipped, ~23 KB)
node core.test.js     # 21 tests: Ed's example round-trips exactly, every command family, the rules above
```

Then re-flash the monitor to update its copy. Phones pick up the new version straight away, because the page is
served with an ETag.
