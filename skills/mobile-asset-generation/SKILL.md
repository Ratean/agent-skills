---
name: mobile-asset-generation
description: Create, package, and validate visual assets for Kotlin Multiplatform and Compose Multiplatform Android/iOS applications. Use for illustrations, empty states, backgrounds, icons, app icons, raster-versus-vector decisions, density variants, transparency, asset provenance, licensing, accessibility metadata, and platform resource packaging. Never rasterize normal UI controls or localized text.
metadata:
  version: "1.0"
---

# Purpose

Produce approved, traceable mobile visual assets without redesigning product behavior or flattening normal UI into images.

# Execution Mode

- Create or update approved mobile assets directly in the current session.
- Ground work in the approved design reference, asset brief, target project, platform scope, real resource structure, and integration authorization.
- Validate assets locally and obtain explicit user approval for a changed visual direction. Asset work does not expand into unapproved production UI.

# Required References

Read all before creating assets:

- `references/asset-routing-and-packaging.md`
- `references/app-icon-platform-matrix.md`
- `references/asset-manifest.md`

# Inspect Before Creating

- Inspect real KMP modules, source sets, Compose resources, Android resources, iOS asset catalogs, naming, themes, and current assets.
- Do not assume module names such as `composeApp`, `androidApp`, or `iosApp`.
- Search existing approved assets and icon systems before generating duplicates.
- Require an approved asset brief or explicit user request. Do not infer decorative needs from generic design advice.

# Representation Decision

Choose and record one representation per asset:

- `compose`: interactive/stateful UI, shapes, gradients, borders, layout decoration, simple theme-aware drawing, progress, and accessibility-sensitive content;
- `vector`: scalable glyphs, line icons, logos, or simple limited-color artwork;
- `bitmap`: photography, artistic illustration, texture, complex lighting, noise, realistic or stylized empty-state art.

Prefer an existing licensed vector icon family over generating a new simple icon. Use image generation only when bitmap complexity justifies it.

# Never Create Image Buttons

- Never generate a flattened button, tab, chip, switch, card, dialog, snackbar, text field, progress indicator, label, or full interactive control.
- Never embed localizable text in an asset unless the confirmed product contract explicitly requires image text.
- A vector icon inside a Compose control is allowed; an image of the whole control is not.
- Return `COMPOSE_IMPLEMENTATION_REQUIRED` for UI that belongs in Compose.

# Bitmap Workflow

- Use an available image generation capability (a built-in image tool or an installed image generation skill). Before generating or editing a bitmap, read and apply that tool's or skill's instructions completely. If none is available, ask the user for a source image or a commissioned asset.
- Prefer the agent's built-in image generation when one exists.
- Generate one sufficiently large master and derive density variants deterministically; do not regenerate every size independently.
- Move every project-bound final out of the tool's output or cache folder into the approved design workspace.
- For simple transparent assets, generate on a flat chroma-key background, remove it, and validate alpha/fringing.
- Do not switch to native-transparency generation or another fallback tool without explicit user approval.
- Preserve exact prompts, references, invariants, mode, and selected output path in asset metadata.

# Vector Workflow

- Match the existing icon family, stroke, optical size, fill/outline convention, and active/inactive variants.
- Keep a canonical editable vector source when possible.
- Do not place raw SVG into a target that lacks an approved SVG loader. Export only formats supported by the discovered project.
- Do not trace or copy third-party artwork without clear license evidence.

# Density and Platform Packaging

- Never upscale. The master must cover the largest required target.
- Derive Android/iOS variants with deterministic resizing and verify actual project conventions.
- Place shared assets in the discovered Compose resources only when the resource system supports the required format and variants.
- Keep platform-only assets in the real Android resource or iOS asset-catalog paths.
- Copy exports into production target paths only when integration is included in the approved implementation scope; otherwise keep them in the design workspace with intended paths recorded.

# App Icons

- Treat an app icon as a separate platform-delivery workflow, not an ordinary in-app icon.
- Verify current official Android and Apple requirements before packaging.
- Android adaptive icon artwork must provide foreground/background and optional monochrome layers, avoid pre-applied masks/shadows, and be previewed under system masks.
- Current Android baseline uses 108x108dp layers and keeps the key glyph inside the centered 66x66dp safe zone; reverify before use.
- Current Apple baseline supports a 1024x1024 source and project-dependent asset-catalog or Icon Composer workflows; inspect the actual Xcode project and current platform support.
- Do not draw final rounded corners; platform masking owns the launcher shape.
- Create dark, tinted, clear, monochrome, or legacy variants only when required by the approved design and current project/platform configuration.

# Workspace and Manifest

Store source, previews, exports, license evidence, and one `asset.yaml` under the design workspace:

```text
design/assets/<asset-id>/
  asset.yaml
  source/
  preview/
  export/common/
  export/android/
  export/ios/
  licenses/
```

Use `tmp/asset-generation/<asset-id>/` only for disposable intermediates and remove them after successful export.

# Validation

- Verify format readability, dimensions, naming, checksums, file size, color/alpha policy, and required variants.
- Inspect the asset visually at target sizes, light/dark backgrounds, and representative platform masks.
- Reject clipping, halos, chroma fringe, unintended transparency, illegible small sizes, inconsistent stroke, and theme mismatch.
- Mark decorative assets for null/ignored semantics; meaningful assets require a localization-backed accessible name at the Compose/platform boundary.
- Do not use a third-party or user-reference asset without documented usage rights.

# Handoff

Return `ASSET_REVIEW_REQUIRED` with:

- approved design reference and asset workspace;
- `asset_id`, representation choice, and rationale;
- source/master/preview/export paths;
- intended common/Android/iOS integration paths;
- image generation tool, prompt, mode, and references when used;
- dimensions, density/theme variants, alpha/color policy;
- accessibility role;
- provenance and license evidence;
- validation commands/results and remaining platform gaps.

If every requested item belongs in Compose, generate no files and return `COMPOSE_IMPLEMENTATION_REQUIRED` for each item.

# User Decision Boundary

Return `USER_DECISION_REQUIRED` for unresolved brand direction, trademarks, unclear usage rights, paid/restrictive licensing, conflicting references, native-transparency fallback, or a material design choice not covered by `DESIGN_APPROVED`.
