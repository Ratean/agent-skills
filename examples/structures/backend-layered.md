# Backend layout: domain / core / input / output / platform

A sample `structure.backend` file. Copy it, change it to your layout, and point the configuration at your copy.

```
<root package>/
├── domain/              shared business concepts: value types, enums, domain events, pure rules
├── core/<feature>/      use cases, business decisions and orchestration for one feature
├── input/<channel>/     inbound adapters: http controllers, message listeners, schedulers
├── output/<target>/     outbound adapters: database repositories, http clients, message publishers
└── platform/<concern>/  cross-cutting infrastructure: security, observability, messaging setup
```

- `domain` depends on nothing technical; `core` depends on `domain` and on the ports it declares; `input` and `output` depend on `core`. Nothing depends on `input` or `output`.
- A business area becomes slices inside these layers (`core/billing`, `output/jdbc/billing`), never a new top-level package.
- Feature configuration and wiring live in the feature's slice, not in a top-level `config` package.
- Adapter DTOs stay in their adapter package; `core` receives neutral types.
- Each `output/<target>` is named after the system it talks to (`output/jdbc`, `output/http/<service>`, `output/kafka`), and the database adapter has one repository per table.
- A package holds at most 7 direct classes; past that, add a subpackage by responsibility.
