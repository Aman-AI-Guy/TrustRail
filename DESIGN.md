---
name: TrustRail
description: A bank payment order on salmon form stock, one IBAN character per box, read off a projector.
colors:
  refused: "#a80f23"
  paid: "#0a5f36"
  held: "#ffd21f"
  held-tint: "#fff3c2"
  rule: "#b4502e"
  rule-text: "#96391a"
  stock: "#f8d6c3"
  stock-deep: "#f1c0a6"
  box: "#fffdfa"
  ink: "#1c1410"
  ink-2: "#5c4135"
  on-fill: "#ffffff"
typography:
  display:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "34px"
    fontWeight: 800
    lineHeight: 1.15
  headline:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "22px"
    fontWeight: 800
    lineHeight: 1.4
  title:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "20px"
    fontWeight: 800
    lineHeight: 1.4
  body:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "16px"
    fontWeight: 400
    lineHeight: 1.4
  label:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "14px"
    fontWeight: 600
    lineHeight: 1.4
  small:
    fontFamily: "Atkinson Hyperlegible Next, Helvetica Neue, Arial, sans-serif"
    fontSize: "15px"
    fontWeight: 400
    lineHeight: 1.4
  box-char:
    fontFamily: "Atkinson Hyperlegible Mono, Menlo, Consolas, monospace"
    fontSize: "25px"
    fontWeight: 700
    lineHeight: 1.4
  bank-word:
    fontFamily: "Atkinson Hyperlegible Mono, Menlo, Consolas, monospace"
    fontSize: "20px"
    fontWeight: 700
    lineHeight: 1.3
  mono-data:
    fontFamily: "Atkinson Hyperlegible Mono, Menlo, Consolas, monospace"
    fontSize: "14px"
    fontWeight: 400
    lineHeight: 1.4
rounded:
  none: "0px"
spacing:
  hair: "2px"
  xs: "8px"
  sm: "12px"
  md: "16px"
  lg: "24px"
components:
  button:
    backgroundColor: "{colors.box}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0 18px"
    height: "44px"
  button-hover:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.box}"
  button-primary:
    backgroundColor: "{colors.ink}"
    textColor: "{colors.box}"
    rounded: "{rounded.none}"
    padding: "0 18px"
    height: "44px"
  button-primary-hover:
    backgroundColor: "{colors.ink-2}"
    textColor: "{colors.box}"
  button-danger:
    backgroundColor: "{colors.box}"
    textColor: "{colors.refused}"
    rounded: "{rounded.none}"
    height: "44px"
  button-danger-hover:
    backgroundColor: "{colors.refused}"
    textColor: "{colors.on-fill}"
  input:
    backgroundColor: "{colors.box}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "0 12px"
    height: "44px"
    width: "110px"
  status:
    backgroundColor: "{colors.box}"
    textColor: "{colors.ink}"
    typography: "{typography.label}"
    rounded: "{rounded.none}"
    padding: "1px 8px"
  status-paid:
    backgroundColor: "{colors.paid}"
    textColor: "{colors.on-fill}"
  status-held:
    backgroundColor: "{colors.held}"
    textColor: "{colors.ink}"
  status-refused:
    backgroundColor: "{colors.refused}"
    textColor: "{colors.on-fill}"
  char-box:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    typography: "{typography.box-char}"
    rounded: "{rounded.none}"
    width: "32px"
    height: "38px"
  char-box-changed:
    backgroundColor: "{colors.refused}"
    textColor: "{colors.on-fill}"
  case:
    backgroundColor: "{colors.box}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "14px 24px 16px"
  table:
    backgroundColor: "{colors.box}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "5px 8px"
  table-row-held:
    backgroundColor: "{colors.held-tint}"
  guard-layer:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "3px 10px"
  guard-layer-held:
    backgroundColor: "{colors.held}"
    textColor: "{colors.ink}"
  guard-layer-blocked:
    backgroundColor: "{colors.refused}"
    textColor: "{colors.on-fill}"
  refusal:
    backgroundColor: "{colors.refused}"
    textColor: "{colors.on-fill}"
    rounded: "{rounded.none}"
    padding: "12px 16px"
  refusal-code:
    backgroundColor: "{colors.on-fill}"
    textColor: "{colors.refused}"
    typography: "{typography.bank-word}"
    padding: "8px 10px"
  result:
    backgroundColor: "{colors.paid}"
    textColor: "{colors.on-fill}"
    typography: "{typography.display}"
    rounded: "{rounded.none}"
    padding: "10px 16px"
  note:
    backgroundColor: "{colors.stock}"
    textColor: "{colors.ink}"
    rounded: "{rounded.none}"
    padding: "8px 12px"
---

# Design System: TrustRail

## Overview

**Creative North Star: "The Payment Order"**

The screen is a bank payment order: salmon form stock, white boxes ruled in red-brown, brown-black ink, and an IBAN set one character per box the way a SEPA slip or an F24 holds it. Everything is printed flat on the stock. Corners are square, rules are one pixel, and nothing casts a shadow.

It is an Operate surface driven live on a projector and read from several metres away, so it is light only, dense, and large: the whole 1440px composition is scaled by the viewport width so a bigger screen gets bigger type, not more empty stock. State is never carried by a tint or a dot alone. It is a full fill: green where money was paid, yellow with an ink border where something is held, crimson with white text where something was refused or blocked.

**Key Characteristics:**
- Salmon stock ground, white boxes, one-pixel red-brown form rules.
- Square corners everywhere, no shadows, no gradients.
- One character per box for the IBAN; the changed characters are the largest marks on the screen.
- State as a solid fill with a text label, never colour alone.
- Atkinson Hyperlegible Next and Mono, so 0/O and 1/I cannot be confused at distance.
- Light theme only.

## Colors

A warm paper palette of salmon, white and brown-black ink, with three saturated state fills that appear only when something happened.

### Primary
- **Refusal Crimson** (#a80f23): refused, blocked, rejected, failed. Fills the changed character boxes and their ticks, the bank refusal block, the blocked guard layer, the rejected and failed status, and the border and text of the danger button. Text on it is white.

### Secondary
- **Paid Green** (#0a5f36): money moved or money saved. Fills the paid status and the result band. Text on it is white.

### Tertiary
- **Held Yellow** (#ffd21f): something stopped and waiting on a person. Fills the held status, the guard layer that held, and the fake-bank flag. Always carries an ink border and ink text.
- **Held Tint** (#fff3c2): the inbox row of a held invoice, nothing else.

### Neutral
- **Form Stock** (#f8d6c3): the page ground, and the fill of unfilled form cells (character boxes, guard layers, the invoice note).
- **Deep Stock** (#f1c0a6): the top bar, and hairline dividers inside white boxes (table rows, log entries).
- **Box White** (#fffdfa): the surface of every box: table, case, log, buttons, inputs.
- **Form Ink** (#1c1410): text, heavy borders, the primary button, the focus ring.
- **Faded Ink** (#5c4135): labels, column heads, secondary text, primary-button hover.
- **Form Rule** (#b4502e): one-pixel borders of boxes and cells. Never used for text.
- **Rule Text** (#96391a): the darker rule colour for text only (desk and manager names in the log).
- **On Fill** (#ffffff): text on crimson and green fills, and the ground of the bank's code inside the refusal block.

### Named Rules
**The Fill Rule.** State is a solid fill with its word on it: green paid, yellow held, crimson refused. A tint may accompany a fill (the held inbox row sits behind its yellow status) but never replaces one, and no state is shown by a dot, a coloured left edge or colour alone.

**The Ink Border Rule.** Yellow never stands alone. Every yellow fill has a one-pixel ink border and ink text.

**The Quiet Stock Rule.** Crimson, green and yellow appear only where an event occurred. A screen with nothing held or paid is salmon, white and ink.

## Typography

**Display Font:** Atkinson Hyperlegible Next (with Helvetica Neue, Arial, sans-serif)
**Body Font:** Atkinson Hyperlegible Next (with Helvetica Neue, Arial, sans-serif)
**Label/Mono Font:** Atkinson Hyperlegible Mono (with Menlo, Consolas, monospace)

**Character:** One family in two cuts, chosen for unambiguous letterforms at distance. Hierarchy comes from weight (400, 600, 700, 800) and from the boxes, not from a second typeface. Both are self-hosted variable fonts (200 to 800) under `/static/fonts/`.

### Hierarchy
- **Display** (800, 34px, 1.15; 22px at 720px and below): the result band only ("Rejected. €18.000,00 saved."). Tabular figures, balanced wrap.
- **Headline** (800, 22px): the product name in the bar (letter-spacing -0.01em) and the case heading, whose trailing supplier and amount drop to weight 400 in Faded Ink.
- **Title** (800, 20px): section heads (Inbox, the log, the empty state) and the lead line of the refusal block (line-height 1.2).
- **Body** (400, 16px, 1.4): everything else. Running text is capped at 65ch. Field labels above a form cell are body size: the name in ink at weight 600, any qualifier in Faded Ink.
- **Small** (15px): action buttons in the case, the explanation inside the refusal block, and log entries.
- **Label** (600, 14px, Faded Ink, sentence case): table column heads, and the status word (700).
- **Box Character** (Mono 700, 25px; 20px at 720px and below): one IBAN character per box.
- **Bank Word** (Mono 700, 20px, 1.3): the bank's own response, unchanged, inside the refusal block.
- **Mono Data** (Mono 400, 14px): invoice ids, IBANs in the table, transaction ids.

### Named Rules
**The Machine Word Rule.** Anything a system produced (IBAN, invoice id, transaction id, bank error text, timestamp) is set in Mono. Anything a person reads as a sentence is set in Next.

**The Counted Figure Rule.** Amounts and tallies use tabular figures and are right-aligned in tables.

## Layout

A 1440px composition scaled to the screen: the root carries `zoom`, set from the viewport width as `clamp(0.85, width / 1440, 1.6)` above 1180px and 1 at or below it. Design at 1440 and let the zoom do the projector work; do not add viewport-relative type.

A bar (52px minimum, 24px side padding, Deep Stock, two-pixel ink rule below) holds the name, the bank and agent mode, and the run controls on the right. Below it, a two-column grid: a fluid work column and a fixed 320px log that sticks 16px from the top and scrolls inside itself. Maximum width 1600px, centred.

Rhythm is tight and form-like: 24px page gutters and column gap, 12px between stacked blocks, 16px between cases, 10px inside a case, 2px between adjacent form cells. Inside a case, the guard-layer strip is cut on the same column line as the two-column block beneath it (a 1.25 to 1 split).

Responsive: at 1180px the log drops below the work column and stops sticking. At 860px the case's two columns and the guard layers stack. At 720px gutters go to 16px, character boxes shrink to 24 by 30px, and the table becomes stacked rows with its head hidden from sight but kept for screen readers.

## Elevation & Depth

There is none. The system is flat: no shadows, no blur, no gradients, no overlays. Importance is carried by rule weight (one-pixel red-brown for an ordinary box, two-pixel ink for the held case and the bar) and by fill.

### Named Rules
**The Rule Weight Rule.** One pixel of Form Rule means "a box on the form". Two pixels of Form Ink means "look here". There is no third level.

## Shapes

Every corner is square (0px). Boxes are rectangles drawn with one-pixel rules; adjacent form cells sit 2px apart instead of sharing a border. The one non-rectangular mark is the tick: a small crimson triangle (12px wide, 6px tall) under each changed character box, pointing up at it. Focus is a 3px ink outline offset 2px, also square.

## Components

### Buttons
Plain form controls: ruled, square, 44px tall.
- **Shape:** square (0px), one-pixel ink border, 44px minimum height, weight 600 at 16px, 18px side padding (12px and 15px text inside a case).
- **Default:** Box White with ink text; inverts to ink with white text on hover.
- **Primary:** ink with Box White text; Faded Ink on hover. One per group: Start payment run, Approve new payee, Confirm payment.
- **Danger:** Box White with crimson border and text; fills crimson with white text on hover. Used for Force payment.
- **States:** 150ms colour transition on the system ease-out, 1px press on active, 40% opacity when disabled, 3px ink focus outline.

### Status
- **Style:** a 76px-minimum centred word in a one-pixel ink box, 14px weight 700, Box White by default.
- **State:** New in Faded Ink outline; Paid filled green with white text; Held and Needs code filled yellow with ink border; Rejected and Failed filled crimson with white text.

### Table
- **Style:** Box White, one-pixel Form Rule border and head rule, Deep Stock row dividers, 5px by 8px cells, no zebra.
- **Head:** 14px weight 600 in Faded Ink.
- **Held row:** Held Tint across the row.

### Case
- **Corner Style:** square.
- **Background:** Box White.
- **Border:** two-pixel ink. The empty state uses the same box with a one-pixel Form Rule border.
- **Internal Padding:** 14px 24px 16px, 10px between parts.

### Inputs / Fields
- **Style:** Box White, one-pixel ink border, square, 44px tall, 110px wide, Mono 600 at 16px.
- **Label:** a 16px label line above the cell: the name in ink weight 600, any qualifier in Faded Ink.
- **Read-only cell (invoice note):** Form Stock with a one-pixel Form Rule border, 8px by 12px padding.
- **Focus:** 3px ink outline, 2px offset.

### Character Boxes (signature)
An IBAN set one character per box, in groups of four, two rows compared: the approved payee above, the invoice below.
- **Box:** 32 by 38px, Form Stock, one-pixel Form Rule border, Mono 700 at 25px. 2px between boxes, 10px between groups.
- **Changed, approved row:** the box keeps its fill and takes a two-pixel ink border.
- **Changed, invoice row:** the box fills crimson with a white character and a crimson tick beneath.
- **Accessibility:** the row is one image whose label is the full IBAN.

### Guard Layers
- **Style:** three numbered cells in a row, Form Stock with a one-pixel Form Rule border, 3px by 10px padding, name in bold and what it did beside it.
- **State:** yellow with ink border where a layer held; crimson with white text where a layer blocked; plain where it did not act.

### Refusal Block
- **Style:** crimson fill, white text, 12px by 16px padding. A 20px weight 800 lead line, a 15px sentence, then the bank's response verbatim in Mono 700 at 20px on white, in crimson.
- **Lesser bank errors:** two-pixel crimson border, crimson weight 600 text, no fill.

### Result Band
- **Style:** green fill, white Display text, 10px by 16px padding; a transaction id beneath in Mono 15px.

### Log
- **Style:** Box White, one-pixel Form Rule border, 12px by 16px padding, entries at 15px divided by Deep Stock hairlines, newest first.
- **Actors:** the name is weight 800. The bank is an ink tag with white text, crimson when it refused; guard in crimson, contact in green, desk and manager in Rule Text.

### Motion
A new refusal block or result band reveals once with a 320ms top-to-bottom clip-path wipe on `cubic-bezier(.16, 1, .3, 1)`, like a line being printed. It never replays on re-render, nothing loops, and there is no motion under reduced-motion.

## Do's and Don'ts

### Do:
- **Do** set every IBAN that is being compared one character per box (32 by 38px, Mono 700 at 25px), in groups of four.
- **Do** show state as a solid fill with its word: Paid Green (#0a5f36) and Refusal Crimson (#a80f23) with white text, Held Yellow (#ffd21f) with an ink border and ink text.
- **Do** keep every corner square and every box drawn with a one-pixel Form Rule (#b4502e) border; use a two-pixel ink border only for the one thing that needs attention.
- **Do** set machine-produced text in Atkinson Hyperlegible Mono and tabulate figures.
- **Do** design at 1440px and let the root zoom scale it; keep interactive controls 44px tall.
- **Do** give every state colour a text label, and every control the 3px ink focus outline.

### Don't:
- **Don't** add shadows, gradients, blur or rounded corners. The form is flat and square.
- **Don't** add a dark theme. The page is light only, by decision, because it is read off a projector.
- **Don't** use Form Rule (#b4502e) for text; use Rule Text (#96391a).
- **Don't** put yellow on the stock without an ink border.
- **Don't** use crimson, green or yellow as decoration; they mean refused, paid and held.
- **Don't** signal state with a tint, dot or coloured side stripe in place of a fill.
- **Don't** loop or replay motion; one 320ms wipe when a result first appears.
