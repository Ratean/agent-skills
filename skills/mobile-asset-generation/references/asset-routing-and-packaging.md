# Asset Routing and Packaging

| Need | Representation | Rule |
| --- | --- | --- |
| Button, field, card, chip, tab, dialog, progress | Compose | Never flatten interactive UI |
| Theme-aware simple shape or gradient | Compose | Keep state and tokens live |
| Existing-family icon or simple glyph | Vector | Match family, stroke, fill, optical size |
| Logo/simple limited-color illustration | Vector | Keep canonical editable source |
| Photo, texture, complex illustration | Bitmap | Use image generation when creation/editing is required |
| App launcher icon | Platform workflow | Separate from in-app icons |

# Packaging

- Discover real source sets and resource systems before naming paths.
- Shared Compose resources are appropriate only for formats and variants supported by the current project.
- Android-only output belongs in the actual Android source-set `res` structure.
- iOS-only output belongs in the actual asset catalog or current Icon Composer workflow.
- Generate a large master and downsample deterministically. Never upscale.
- Preserve canonical source separately from platform exports.
- Do not assume raw SVG support.

# Transparency

For simple opaque subjects, generate on a flat chroma-key background and remove it. Validate transparent corners, subject coverage, matte, despill, and fringe. Complex transparency requires an explicit user decision on the fallback approach.

# Accessibility

Decorative imagery is ignored by accessibility. Meaningful imagery receives a localized accessible name at the UI boundary. Never bake that label into the image.

# Rights

Record author/source, license identifier, attribution, and evidence for third-party work. Unknown rights block integration. Generated provenance records the tool, prompt, references, and output but does not claim legal ownership.
