# Web Asset Contract

## Routing

| Need | Preferred implementation |
| --- | --- |
| Button/control/navigation glyph | Existing icon library or repository SVG |
| Simple logo/shape/diagram | Clean SVG/vector |
| Gradient, glass, border, shadow, pattern | CSS unless a real image is required |
| Product screenshot or real object | Authentic source image with verified rights |
| Illustration, empty state, texture, custom scene | Generated or commissioned bitmap/vector |
| Localized heading/label | Live HTML text, never baked into an image |

## Workspace and Manifest

Record provenance beside the `spec.html` the asset belongs to, in the design workspace, with one small `asset.yaml` per asset. This applies with every `design.tool`, including `none`, where `design/` holds only assets:

```text
design/assets/<asset-id>/
  asset.yaml
  source/       # editable source, prompts, references
  licenses/     # license or usage-rights evidence
```

Production files stay at their repository-owned paths and are listed in `asset.yaml`. Without a spec workspace, ask the user where to keep the asset record. `design/manifest.md`, when present, links each `asset.yaml` rather than repeating it.

`asset.yaml` records these fields:

- asset id and file paths;
- purpose and owning feature/component;
- source type and provenance;
- license/usage restriction;
- creation prompt/reference and modification notes;
- intrinsic dimensions, aspect ratio, color space, transparency;
- responsive variants and file sizes;
- alt text or decorative status;
- light/dark/theme behavior;
- browser evidence path and approval status.

## Packaging

- Use meaningful lowercase filenames without opaque hashes in source assets.
- Keep generated derivatives reproducible where the build pipeline supports it.
- Remove metadata that leaks private paths, prompts, location, or author data unless provenance requires it separately.
- Optimize SVG paths and remove scripts/external references.
- Avoid base64 embedding large assets in CSS/JS.
- Keep critical image payload within the repository's performance budget.

## Validation

- No rasterized text or normal controls.
- No clipped focal subject at supported breakpoints.
- No visible halo on transparent edges.
- Intrinsic size/aspect ratio prevents layout shift.
- Correct loading priority and responsive candidate selection.
- Accessible name is useful or asset is correctly decorative.
- Provenance and license are recorded before shipping.
