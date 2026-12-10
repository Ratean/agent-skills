# App Icon Platform Matrix

Verify current official platform documentation before every packaging change.

# Android

- Provide adaptive foreground and background layers plus monochrome when required by the project/platform target.
- Current official baseline: 108x108dp layers; keep the key glyph within the centered 66x66dp safe zone.
- Do not pre-mask layers or add launcher-outline shadows.
- Preview circle, squircle, rounded-square, and other supported launcher masks.
- Inspect manifest/resource references and discovered legacy/round fallback requirements.

Official reference: https://developer.android.com/develop/ui/compose/system/icon_design_adaptive

# Apple

- Inspect whether the project uses a single-size asset catalog, all-size catalog, or Icon Composer.
- Current official baseline supports a 1024x1024 source for iOS/iPadOS generation.
- Do not pre-render final rounded corners; system presentation owns the mask.
- Add default/dark/tinted/clear or layered variants only when the current Xcode/project workflow and approved design require them.
- Inspect the real `AppIcon` set or Icon Composer file instead of generating a generic `Contents.json` blindly.

Official references:

- https://developer.apple.com/documentation/xcode/configuring-your-app-icon
- https://developer.apple.com/design/human-interface-guidelines/app-icons
- https://developer.apple.com/documentation/xcode/creating-your-app-icon-using-icon-composer
