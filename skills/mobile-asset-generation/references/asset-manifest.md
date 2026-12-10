# Asset Manifest

Create one `asset.yaml` per asset:

```yaml
schema_version: 1
asset_id:
feature:
purpose:
representation: compose|vector|bitmap|app-icon
platforms: []
design_reference:
source_files: []
output_files: []
logical_size:
pixel_variants: []
color_space:
alpha_policy:
theme_variants: []
accessibility:
  decorative:
  content_description_key:
provenance:
  kind: generated|user-provided|third-party
  tool:
  prompt:
  references: []
license:
  status:
  identifier:
  attribution:
  evidence:
validation:
  commands: []
  results: []
integration_targets: []
```

Keep prompt/reference text exact for generated assets. Record planned production destinations separately when integration is not yet approved. Every output file must be traceable to a source, representation decision, design reference, rights status, and validation result.
