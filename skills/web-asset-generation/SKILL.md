---
name: web-asset-generation
description: Create, package, and validate visual assets for production web applications. Use for illustrations, empty states, backgrounds, product imagery, icons without an existing library source, social/marketing media, raster-versus-vector decisions, responsive image variants, optimization, provenance, licensing, accessibility metadata, and repository asset integration.
metadata:
  version: "1.0"
---

# Purpose

Create only justified production web assets, package them efficiently, and preserve design, accessibility, licensing, and runtime contracts.

# Execution Mode

- Execute approved web asset work directly in the current session.
- Asset work follows approved design direction. Record self-validation honestly and rely on explicit user approval for a changed visual direction.

# Required Reference

Read `references/web-asset-contract.md` completely before generating or integrating assets.

# Core Rules

- Inspect existing assets, icon libraries, design tokens, build pipeline, public/static conventions, and component usage first.
- Reuse the repository's icon system for normal controls. Do not generate raster buttons, form controls, icons already available in the approved library, or localized text inside images.
- Prefer CSS/HTML for layout and decorative surfaces, SVG for simple scalable vectors, and raster generation for illustrations or imagery that genuinely needs pixels.
- Use an available image generation capability (a built-in image tool or an installed image generation skill) only for justified bitmap generation/editing, and follow that tool's or skill's instructions completely.
- Record source, prompt/reference, author/tool, license, date, modifications, and intended usage.
- Treat external image search output as licensed source material only when usage rights are verified.
- Do not expand brand direction or product scope.

# Workflow

## 1. Classify The Asset

Choose one:

- existing library icon/component;
- repository SVG/vector;
- repository raster/source image;
- generated bitmap illustration/photo/texture;
- externally licensed asset.

Reject asset generation when CSS, semantic UI, existing icons, or live text is the correct implementation.

## 2. Define The Contract

Specify purpose, placement, dimensions/aspect ratio, crop behavior, transparency, theme variants, responsive sizes, density, file budget, accessibility text/decorative status, and fallback behavior.

## 3. Create And Package

- Keep editable source when relevant.
- Produce SVG for simple vectors; sanitize and optimize it.
- Produce AVIF/WebP plus fallback only when repository/browser requirements justify them.
- Generate responsive widths based on actual layout slots; do not create arbitrary variants.
- Preserve alpha edges, color profile, safe crop, and focal point.
- Use stable semantic filenames and repository-owned paths.

## 4. Prepare Integration

- Define the existing image/component API, asset loader, intrinsic dimensions/aspect ratio, `srcset`/`sizes`, loading priority, and accessibility metadata the implementer must use.
- Modify asset manifests, source assets, and asset-pipeline metadata only. Production component/UI integration belongs to the current session's approved `web-development` phase.
- Do not add one-off image rendering code or parallel asset loaders.

## 5. Validate

- Inspect every output at target and high-density sizes.
- Check light/dark backgrounds, responsive crops, transparency, compression artifacts, file size, missing fallback, and failed network loads.
- When the asset already has an approved integration surface, capture browser evidence there. Otherwise return the exact evidence rows required after the current implementation phase integrates it.
- Create or update the asset's `asset.yaml` under `design/assets/<asset-id>/` as `references/web-asset-contract.md` describes, and report provenance/licensing.

# Final Check

Confirm the asset is necessary, legally usable, optimized, responsive, accessible, visually validated in context, and does not replace semantic UI or live text.
