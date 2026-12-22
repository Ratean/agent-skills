# Design Craft

The quality bar for every design, whatever the tool. Numbers are starting points; the project's own system wins.

## Hierarchy And Layout

- One screen, one main job. In a five-second look a person can say what the screen is for and what to do next.
- One primary action per view. Everything else is visibly secondary.
- Make importance visible through size, weight, position, and space before adding color, borders, or containers.
- Group with space: tight inside a group, generous between groups, more above a heading than below it. A container needs a reason beyond grouping; do not put cards inside cards.
- Put a control next to what it affects, and the result near the control.
- Reveal detail when it is needed. Prefer inline editing, expansion, or a side panel; use a modal only when the task must interrupt or needs protected focus.

## Type And Color

- Use one family for product screens unless the brand says otherwise. Keep a small, clear scale: neighboring steps must look different, and weight must carry meaning.
- Keep prose around 65 to 75 characters per line. Tables and compact data may run wider.
- Use tabular figures and end alignment for numbers people compare. Keep units and currency attached to values.
- Give each color a role. Use the accent for the primary action, selection, and state, not for decoration.
- Never show status by color alone; add text or an icon.
- Contrast is at least 4.5:1 for text, and 3:1 for large text, icons, and control boundaries, in every theme and over every background it can meet.
- Design dark theme as its own set of roles, not as inverted colors.

## Components And Content

- Reuse before inventing. The same action looks and behaves the same on every screen.
- Every interactive element has its states: default, hover where a pointer exists, focus, pressed, disabled, loading, error, and selected where relevant.
- Buttons name the action ("Send invoice", not "OK"). An error says what happened and how to fix it, next to its cause, and keeps the input.
- An empty state explains what belongs there and offers the first step.
- Show placeholders shaped like the content while it loads, and avoid layout jumps when it arrives. Acknowledge every action immediately.
- Prefer undo to a confirmation for reversible actions. Confirm irreversible ones by naming the object and the consequence.
- For money, health, or other sensitive data, show exact amounts, dates, and statuses, state consequences before the action, and stay calm in tone.

## Motion

- Motion explains a change: where something came from, what changed, that input was received. If it has no such purpose, leave it out.
- The more often an action happens, the less it moves. Actions repeated all day, and keyboard actions, do not animate.
- Keep ordinary transitions around 150 to 250 ms, start fast, and let the user interrupt them.
- Define what happens with reduced motion.

## Signs Of A Generic Design

Each of these is a default that appears when nobody made a decision. Keep one only if the brief justifies it:

- equal cards with an icon, a heading, and a sentence, used as the page structure;
- a row of large numbers with small labels where nobody needs the numbers;
- a small label above every heading, or 01 / 02 / 03 where order means nothing;
- gradient text, purple-to-blue gradients, glow, or glass used as decoration;
- a colored bar along one side of a rounded box;
- the same radius, shadow, and padding on everything;
- everything centered; emoji as icons; charts without a question they answer;
- text that could describe any product.

Test: replace the product's name with a competitor's. If nothing looks wrong, a persuasion screen has no point of view yet. A task screen may stay familiar, but its content, order, and defaults must fit this task.

## Review Checklist

Use it on designs before approval and on screenshots before visual acceptance. Report each finding with the screen and state, what is wrong, its effect on the user, and the fix.

**Purpose.** The main job and next step are obvious. Every requirement in scope is visible or reachable. Nothing was added that was not requested.

**Geometry.**
- Related elements share an edge, grid column, or text baseline. Text, forms, and tables keep their start alignment.
- Controls of one kind have equal height, padding, icon size, and icon gap. Repeated actions line up across rows and cards whatever the text length.
- Icons are optically centered. Repeated gaps come from the same spacing tokens.
- Nothing shifts when data loads, a label changes, or a validation message appears.

**Content.** Long names, long unbreakable strings, one item, zero items, very many items, missing optional values, large and negative numbers, and the longest supported language all fit. Wrapping and truncation are decided, and truncated content can be read somewhere.

**States.** Every reachable state is designed, including recovery from errors.

**Access.** Contrast, focus, order, names, target size, text scaling, and reduced motion meet the platform reference.

**Consistency.** Tokens and components match the project. Every exception is intentional and recorded.

**Character.** No unexplained sign of a generic design remains.
