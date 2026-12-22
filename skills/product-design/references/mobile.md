# Mobile

For Android and iOS apps, mainly Kotlin Multiplatform with Compose Multiplatform. Read together with [craft.md](craft.md).

## One Product, Two Platforms

- Share the intent: flow, hierarchy, content, tokens, and states. Adapt the behavior people know from their platform. Identical pixels are not a goal.
- Decide each difference deliberately and list it in the design record:

| Decision | Android | iOS |
| --- | --- | --- |
| Back | System and predictive back | Edge swipe and back button |
| Main navigation | Navigation bar, rail on wide windows | Tab bar, sidebar on iPad |
| Choices and confirmations | Bottom sheet, Material dialog | Action sheet, alert, sheet with detents |
| Icons | Material Symbols | SF Symbols |
| Text scaling | `sp`, up to 200% | Dynamic Type, including accessibility sizes |
| Touch target | At least 48 dp | At least 44 pt |

- Skill advice written for SwiftUI, UIKit, or Android-only Compose is design guidance here, not an implementation instruction.

## Current Platform Languages

Follow the direction the product already took. Adopting one of these across an app is a redesign, so the user decides.

**iOS, Liquid Glass** ([Apple guidance](https://developer.apple.com/design/human-interface-guidelines/materials)):
- It is a layer for navigation and controls that floats above content. Do not use it for content such as lists, cards, or backgrounds, and do not stack glass on glass.
- Use it sparingly. System components apply it themselves; reserve custom glass for the most important controls.
- Prefer the regular variant. The clear variant suits only media-rich backgrounds, with dimming when the content is bright.
- Check legibility over real scrolling content, and with reduced transparency and increased contrast.

**Android, Material 3 Expressive** ([release overview](https://m3.material.io/blog/compose-material-3-is-stable)):
- Use emphasis in type, shape, color, and motion to point at the one or two most important moments of a screen. Applied everywhere, it emphasizes nothing.
- Take motion from the theme's motion scheme. Movement and shape may overshoot slightly; color and opacity must not.
- Keep the product's brand colors unless the user chose dynamic color.

**Compose Multiplatform:** components drawn by Compose do not become native iOS components. Before a design depends on Liquid Glass or an Expressive component, check that the project's library versions offer it on that target, or that the project embeds the native control. If not, design the fallback and mark the dependency as an open technical question.

## Layout And Input

- Place the main action within thumb reach, clear of the system gesture areas.
- Draw content edge to edge and keep controls inside safe areas, including cutouts, the home indicator, and system bars.
- Design the screen with the keyboard open: the focused field and the submit action stay reachable. Choose keyboard type, autofill, and one-time code input.
- Every gesture has a visible alternative. Destructive swipes can be undone.
- For tablets, foldables, landscape, and split screen in scope, restructure by window size instead of stretching the phone layout.
- Ask for a permission when its benefit is visible, and design the denied state.
- Cover interruption, return from background, offline, and slow network when the flow can meet them.
- Use haptics only to confirm meaningful events.

## Accessibility

- Name every action for TalkBack and VoiceOver, group what is read as one item, and define the reading order when it differs from the visual order.
- At the largest supported text size, side-by-side content stacks, and nothing is clipped or lost.
- Give a non-gesture and non-motion path to every function.

## Rendered Evidence

- A design rendered outside the app cannot prove native behavior. Check navigation, sheets, haptics, and platform materials on Android and iOS after implementation.
- Capture both platforms for affected screens. Add small devices, large text, dark theme, other locales, or tablets only where each can fail on its own.
