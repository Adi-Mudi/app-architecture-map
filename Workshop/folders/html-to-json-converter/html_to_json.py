"""HTML to JSON converter: builds Workshop/folders/structure.json from the 9 Folders-tab trees.
The SRC block below is a line-for-line copy of the folder syntax cards in
Workshop/folders/NN_<stage>/01_<stage>.html. Change the tab and this block together.
Run:  python3 Workshop/folders/html-to-json-converter/html_to_json.py
"""
import json, re, sys, os
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "..", "structure.json")

# line: path ; presence ; purpose [; key=value ...]
# presence: R required · O optional · C:<condition> conditional
SRC = r"""
@overview
README.md ; R ; What the project is, how to run it, link to docs/README.md
LICENSE ; R ; Licence in every repository (cannot be inherited)
NOTICE ; R ; Third-party licence notices generated from the SBOM ; generated=true
CONTRIBUTING.md ; R ; How to propose a change
CODE_OF_CONDUCT.md ; R ; Community conduct rules
SECURITY.md ; R ; How to report a vulnerability and which versions are supported
SUPPORT.md ; R ; Where users get help
GOVERNANCE.md ; R ; Who decides
MAINTAINERS.md ; R ; Who maintains
CHANGELOG.md ; R ; One section per release (Keep a Changelog)
CODEOWNERS ; R ; Owner per top-level folder (root or inside the platform folder)
AGENTS.md ; R ; Rules for coding agents; tool-specific files point here
.editorconfig ; R ; Editor formatting baseline
.gitattributes ; R ; Line endings and diff rules
.gitignore ; R ; Ignore file; holds every pattern in neverCommitted
.env.example ; R ; Every environment variable with placeholder values only
{toolchain-version-file} ; R ; Pins the SDK and runtime versions
{hooks-config} ; R ; Pre-commit hooks: format, lint, secret scan, structure check
.devcontainer/ ; R ; Reproducible development environment
.devcontainer/devcontainer.json ; R ; Dev container definition
{editor-folder}/ ; O ; Recommended editor extensions only
{platform-folder}/ ; R ; Source-platform configuration
{platform-folder}/workflows/ ; R ; Pipelines: ci, deploy-staging, deploy-production, structure-check
{platform-folder}/pull_request_template.md ; R ; Pull request template
{platform-folder}/ISSUE_TEMPLATE/ ; R ; Issue templates
{dependency-bot-config} ; R ; Dependency update bot configuration
docs/ ; R ; People-read records: requirements, implementation, testing, review, release, maintenance
design/ ; R ; Design baseline, one folder per design area ; readOnlyAfter=design-gate
contracts/ ; R ; API, event and layer contracts (machine-read source of truth) ; readOnlyAfter=contract-lock
observability/ ; R ; Telemetry plan, SLOs, alerts, dashboards, runbooks, collector config ; readOnlyAfter=observability-lock
frontend/ ; R ; Flutter app (Android + web)
backend/ ; R ; Server code
db/ ; R ; Liquibase changelogs, seeds, schema snapshot
tests/ ; R ; Integration, end-to-end, contract, performance, security tests
config/ ; R ; Environment examples and scripts
deploy/ ; C:deployment manifests are not kept in a separate configuration repository ; Container files and manifests
shared/ ; C:code is used by 2 or more deployable parts ; Shared code
third_party/ ; C:no package manager can supply the code ; Vendored code, one folder per upstream project
third_party/{name}/ ; C:no package manager can supply the code ; Vendored code
third_party/{name}/README.md ; C:the vendored folder exists ; Upstream URL, version or commit, licence, local patches, owner
third_party/{name}/LICENSE ; C:the vendored folder exists ; Upstream licence
third_party/{name}/src/ ; C:the vendored folder exists ; Upstream code, unchanged except listed patches
legacy/ ; C:a strangler migration is replacing an imported system ; Imported legacy systems, one folder each
legacy/{system}/ ; C:a strangler migration is replacing an imported system ; Imported legacy code, deleted at decommission
tools/ ; R ; Project developer tools; tools/structure/ holds the structure standard and checker
tmp/ ; O ; Local scratch only, never committed ; committed=false

@requirements
docs/README.md ; R ; Folder map: every folder in the repository, purpose, owner
docs/planning/ ; R ; Living requirement documents, one file each, updated in place ; closed=true
docs/planning/requirements-plan.md ; R ; Order, owners, dates
docs/planning/problem.md ; R ; Problem, goals, scope in and out
docs/planning/stakeholders.md ; R ; Who, role, sign-off rights
docs/planning/assumptions.md ; R ; Assumptions log
docs/planning/open-questions.md ; R ; Owner and date per question
docs/planning/security-requirements.md ; R ; Foundation: security requirements
docs/planning/test-plan.md ; R ; Foundation: test plan
docs/planning/non-functional-requirements.md ; R ; Foundation: non-functional requirements
docs/planning/interface-requirements.md ; R ; Foundation: interface requirements
docs/planning/design-constraints.md ; R ; Foundation: design constraints
docs/planning/glossary.md ; R ; Foundation: glossary
docs/planning/domain-model.md ; R ; Foundation: domain model
docs/planning/feature-inventory.csv ; R ; Handoff: feature inventory
docs/planning/component-inventory.csv ; R ; Handoff: component inventory
docs/planning/feature-component-map.csv ; R ; Handoff: feature to component map
docs/planning/traceability-matrix.csv ; R ; Handoff: requirements traceability matrix
docs/planning/handoff-record.md ; R ; Handoff record
docs/planning/requirements-baseline.md ; R ; Version tag, date, file list with SHA-256, signers
docs/specs/ ; R ; Feature specs ; closed=true
docs/specs/{feature-id}.md ; R ; One Feature Spec per feature; ID never reused ; repeat=true
docs/user/ ; R ; User documentation, one article type per folder ; closed=true
docs/user/tutorials/ ; R ; Tutorials
docs/user/how-to/ ; R ; How-to guides
docs/user/reference/ ; R ; Reference
docs/user/explanation/ ; R ; Explanation
docs/user/admin/ ; C:the app has admin roles ; Admin documentation
docs/onboarding/ ; R ; Onboarding
docs/onboarding/setup.md ; R ; Run the project locally
docs/archive/{year}/ ; O ; Retired documents without a status field; each links to its replacement ; repeat=true

@design
design/architecture/ ; R ; System Architecture ; closed=true
design/architecture/sysarch-overview.md ; R ; System architecture overview
design/architecture/workspace.dsl ; R ; C4 context and container views as code; rendered SVG is build output
design/architecture/context-partners.md ; R ; Context partners
design/architecture/container-edges.md ; R ; Container edges
design/architecture/quality-scenarios.md ; R ; Quality scenarios
design/architecture/risk-register.md ; R ; Risk register
design/architecture/adr/ ; R ; Architecture decisions (MADR) ; closed=true
design/architecture/adr/{adr-number}-{topic}.md ; R ; One decision per file; numbered, never renumbered ; repeat=true
design/architecture/architecture-lock.md ; R ; Architecture lock record
design/frontend/ ; R ; Front End design ; closed=true
design/frontend/inputs.md ; R ; Inputs
design/frontend/personas.md ; R ; Personas
design/frontend/ia.md ; R ; Information architecture and flows
design/frontend/content-style.md ; R ; Content style guide
design/frontend/components.md ; R ; Components
design/frontend/patterns.md ; R ; Patterns and interaction
design/frontend/fe-architecture.md ; R ; Front-end architecture and data
design/frontend/a11y.md ; R ; Accessibility and inclusion
design/frontend/performance.md ; R ; Performance and quality
design/frontend/evaluation-plan.md ; R ; Usability evaluation plan
design/frontend/tokens.json ; R ; DTCG design tokens; generates frontend/lib/core/theme/app_theme.dart
design/frontend/pages/ ; R ; Page specs ; closed=true
design/frontend/pages/{page-id}.md ; R ; One per page: states, hidden rules, events, feature IDs ; repeat=true
design/frontend/stitch/ ; R ; Stitch exports and screen links
design/frontend/CHANGELOG.md ; R ; Front-end design changes
design/frontend/handoff.md ; R ; Design handoff
design/frontend/fe-lock.md ; R ; Front End lock record
design/db/ ; R ; Database design ; closed=true
design/db/inputs.md ; R ; Database inputs
design/db/schema-plan.md ; R ; Schema plan
design/db/migration-plan.md ; R ; Migration plan
design/db/seed-data-plan.md ; R ; Seed data plan
design/db/conventions.md ; R ; Engine, naming, time, encoding, global locks
design/db/erd/ ; R ; One DrawDB file per model level, built 1 to 3 ; closed=true
design/db/erd/conceptual.json ; R ; 1 · DrawDB source: entities and relationships
design/db/erd/conceptual.svg ; R ; 1 · SVG exported from conceptual.json ; generated=true
design/db/erd/logical.json ; R ; 2 · DrawDB source: tables, columns, keys, foreign keys
design/db/erd/logical.svg ; R ; 2 · SVG exported from logical.json ; generated=true
design/db/erd/physical.json ; R ; 3 · DrawDB source: engine types, constraints, indexes
design/db/erd/physical.svg ; R ; 3 · SVG exported from physical.json ; generated=true
design/db/erd/physical.sql ; R ; DrawDB SQL export for checking only; never run as a migration ; generated=true
design/db/erd/README.md ; R ; Level map: entity to logical table to physical table
design/db/conceptual.md ; R ; 1 · Entity definitions, relationships, subject areas
design/db/logical.md ; R ; 2 · Tables, keys, foreign-key rules, denormalisation register
design/db/physical.md ; R ; 3 · Types, constraints, index list, database code list, performance baseline
design/db/dictionary.md ; R ; Every column: definition, type, classification; highest normal form per table
design/db/coverage/ ; R ; Requirements Coverage ; closed=true
design/db/coverage/data-requirements-inventory.csv ; R ; Data requirements inventory
design/db/coverage/crud-matrix.csv ; R ; CRUD matrix
design/db/coverage/field-mapping.csv ; R ; Field mapping both directions
design/db/coverage/business-rules.md ; R ; Business-rule enforcement
design/db/coverage/state-models.md ; R ; State models
design/db/coverage/history-and-audit.md ; R ; History and audit levels
design/db/coverage/gap-log.md ; R ; Gap log
design/db/coverage/coverage-report.md ; R ; Coverage report
design/db/governance/ ; R ; Data governance and security ; closed=true
design/db/governance/classification.csv ; R ; Data classification per column
design/db/governance/access-roles.md ; R ; Access roles
design/db/governance/retention-and-erasure.md ; R ; Retention and erasure
design/db/governance/quality-rules.md ; R ; Data quality rules
design/db/governance/control-map.md ; R ; Control map
design/db/operations/ ; R ; Operations and resilience ; closed=true
design/db/operations/topology.md ; R ; Topology
design/db/operations/backup-and-restore.md ; R ; Backup and restore
design/db/operations/runbooks.md ; R ; Database runbooks
design/db/operations/readiness-checklist.md ; R ; Readiness checklist
design/db/verification/ ; R ; Verification evidence ; closed=true
design/db/verification/evidence-pack.md ; R ; Evidence pack
design/db/verification/schema-diff-{date}.txt ; R ; Dated schema diff ; repeat=true
design/db/verification/access-baseline.csv ; R ; Access baseline
design/db/adr/ ; R ; Database decisions ; closed=true
design/db/adr/{adr-number}-{topic}.md ; R ; Engine, key type, tenancy, failover decisions ; repeat=true
design/db/schema-lock.md ; R ; Schema lock record
design/backend/ ; R ; Back End design ; closed=true
design/backend/inputs.md ; R ; Inputs
design/backend/layers.md ; R ; Layers
design/backend/feature-folder-map.md ; R ; Feature folder map
design/backend/errors-and-logs.md ; R ; Errors and logs
design/backend/api-route-plan.md ; R ; API route plan
design/backend/service-layer-plan.md ; R ; Service layer plan
design/backend/be-lock.md ; R ; Back End lock record
design/security/ ; R ; Security design ; closed=true
design/security/security-design.md ; R ; Security design
design/security/threat-model.md ; R ; Threat model
design/security/asvs-L2.csv ; R ; ASVS Level 2 checklist
design/security/roles.md ; R ; Roles
design/security/crypto-policy.md ; R ; Cryptography policy
design/security/risks.md ; R ; Security risks
design/security/lock-record.md ; R ; Security lock record
design/integration/ ; R ; Integration design ; closed=true
design/integration/catalog.md ; R ; Integration catalog
design/integration/{provider}.md ; C:the project has third-party integrations ; One per provider ; repeat=true
design/integration/fixtures/{provider}/ ; C:the project has third-party integrations ; Recorded provider fixtures ; repeat=true
design/integration/lock-record.md ; R ; Integration lock record
design/deployment/ ; R ; Deployment design ; closed=true
design/deployment/environments.md ; R ; Environments and config baseline
design/deployment/build-pipeline.md ; R ; Build pipeline and artifact integrity
design/deployment/change-control.md ; R ; Change control and release governance
design/deployment/rollout.md ; R ; Deployment strategy and rollout
design/deployment/recovery.md ; R ; Rollback, recovery and verification
design/deployment/adr/ ; R ; Deployment decisions
design/deployment/deployment-lock.md ; R ; Deployment lock record
design/nfr/ ; R ; Non-functional design ; closed=true
design/nfr/nfr-allocation.md ; R ; NFR allocation
design/nfr/performance.md ; R ; Performance and capacity
design/nfr/reliability.md ; R ; Reliability and availability
design/nfr/usability.md ; R ; Usability and accessibility
design/nfr/compatibility.md ; R ; Compatibility, flexibility, maintainability
design/nfr/verification.md ; R ; Verification and enforcement
design/nfr/nfr-lock.md ; R ; NFR lock record
design/design-gate.md ; R ; Criteria, attendees, package versions, findings, decision, conditions
contracts/openapi.yaml ; R ; Root OpenAPI 3.1 / 3.2 document; $ref to paths/, bundled to one file
contracts/paths/ ; R ; Level 1 fragments ; closed=true
contracts/paths/{feature-id}-{feature-name}.openapi.yaml ; R ; Level 1 fragment per feature ; repeat=true
contracts/asyncapi.yaml ; C:the system has asynchronous events ; Events (AsyncAPI 3.0)
contracts/layers.md ; R ; Internal layer contracts
contracts/components.md ; R ; UI component contracts
contracts/vendors.md ; C:the project has third-party integrations ; Third-party contracts
contracts/errors.md ; R ; Error catalog (RFC 9457 types and codes)
contracts/shared/ ; O ; Common types reused by 2 or more contracts
contracts/catalog.md ; R ; Every contract: ID, version, status, owner
contracts/.spectral.yaml ; R ; Style ruleset
contracts/execution/ ; R ; Contract Build records ; closed=true
contracts/execution/{feature-id}-{feature-name}.execution.md ; R ; Build record per feature ; repeat=true
contracts/adr/ ; R ; Contract decisions
contracts/CHANGELOG.md ; R ; Contract changes
contracts/lock-record.md ; R ; Contract lock record
observability/inputs.md ; R ; Observability inputs
observability/telemetry-plan.md ; R ; Telemetry plan
observability/semconv.md ; R ; Telemetry registry
observability/slo/ ; R ; OpenSLO documents ; closed=true
observability/slo/{service}.yaml ; R ; One SLO document per service ; repeat=true
observability/error-budget-policy.md ; R ; Error budget policy
observability/alerts/ ; R ; Alert rules
observability/alerts/{alert-file}.yaml ; R ; Alert rule files ; repeat=true
observability/dashboards/ ; R ; Dashboards
observability/dashboards/{dashboard}.json ; R ; Dashboard definitions ; repeat=true
observability/runbooks/ ; R ; Runbooks, one home ; closed=true
observability/runbooks/{alert-name}.md ; R ; One runbook per alert ; repeat=true
observability/collector.yaml ; R ; Collector configuration
observability/adr/ ; R ; Observability decisions
observability/obs-lock-record.md ; R ; Observability lock record

@implementation
frontend/lib/ ; R ; Flutter source
frontend/lib/main.dart ; R ; App entry point
frontend/lib/core/ ; R ; Shared code; imports nothing from features/
frontend/lib/core/theme/app_theme.dart ; R ; Generated from design/frontend/tokens.json ; generated=true
frontend/lib/core/router/ ; R ; Routing
frontend/lib/core/widgets/ ; R ; Shared widgets
frontend/lib/core/network/ ; R ; Network client
frontend/lib/core/storage/ ; R ; Local storage
frontend/lib/core/constants/ ; R ; Constants
frontend/lib/core/utils/ ; R ; Utilities
frontend/lib/l10n/ ; R ; Translations ; closed=true
frontend/lib/l10n/app_{locale}.arb ; R ; One per locale, read by gen-l10n ; repeat=true
frontend/lib/features/ ; R ; One folder per feature ; closed=true
frontend/lib/features/{feature-name}/ ; R ; One per feature ID ; repeat=true
frontend/lib/features/{feature-name}/data/ ; R ; Repositories, API calls, models ; repeat=true
frontend/lib/features/{feature-name}/domain/ ; R ; Use cases, entities (no Flutter imports) ; repeat=true
frontend/lib/features/{feature-name}/presentation/ ; R ; Pages, widgets, state ; repeat=true
frontend/test/ ; R ; Unit and widget tests, mirrors lib/; goldens/ for screenshot tests
frontend/integration_test/ ; R ; Flutter integration tests
frontend/assets/ ; R ; Assets
frontend/assets/images/ ; O ; Images
frontend/assets/fonts/ ; O ; Fonts
frontend/android/ ; R ; Framework-owned Android project
frontend/android/gradle/verification-metadata.xml ; R ; Gradle dependency verification
frontend/android/app/src/main/res/values/strings.xml ; R ; App name only; all other text in ARB files
frontend/web/ ; R ; Web host files
frontend/web/index.html ; R ; Web entry page
frontend/web/manifest.json ; R ; Web app manifest
frontend/web/robots.txt ; R ; Crawler rules
frontend/web/sitemap.xml ; R ; Sitemap
frontend/web/.well-known/assetlinks.json ; C:Android App Links are not served by the web host ; Android App Links
frontend/store/ ; R ; Store listing text per locale ; closed=true
frontend/pubspec.yaml ; R ; Dependencies
frontend/pubspec.lock ; R ; Lock file
frontend/analysis_options.yaml ; R ; Lint rules
frontend/l10n.yaml ; R ; Localisation generator config
backend/src/ ; R ; Server source
backend/src/features/ ; R ; One folder per feature ; closed=true
backend/src/features/{feature-name}/ ; R ; Controller, service, repository per feature ; repeat=true
backend/src/features/{feature-name}/{feature-id}-{feature-name}.dto.{ext} ; R ; Level 2 contract ; repeat=true
backend/src/features/{feature-name}/{feature-id}-{feature-name}.repository.{ext} ; R ; Level 3 contract ; repeat=true
backend/src/shared/ ; R ; Middleware, error handlers, config, logging, health, metrics
backend/src/shared/config/ ; R ; Configuration loading
backend/src/shared/logging/ ; R ; Logging setup
backend/src/shared/health/ ; R ; Health endpoints
backend/src/shared/metrics/ ; R ; Metrics setup
backend/src/{app-entry-point} ; R ; Server entry point
backend/tests/ ; R ; Back-end tests, mirrors src/features/
backend/{dependency-file} ; R ; Dependency manifest
backend/{lock-file} ; R ; Lock file
db/changelog/ ; R ; Liquibase changelogs ; closed=true
db/changelog/db.changelog-master.yaml ; R ; Includes only, no changesets
db/changelog/{release}/ ; R ; One folder per release ; repeat=true
db/changelog/{release}/{timestamp}-{feature-id}-{feature-name}-{description}.sql ; R ; Level 4 contract ; repeat=true
db/seeds/ ; R ; Seed data
db/seeds/reference/ ; R ; Reference data
db/seeds/test/ ; R ; Test data
db/schema/ ; R ; Generated schema snapshot ; generated=true
db/liquibase.properties ; R ; No credentials; they come from the environment
{generated}/ ; R ; Clients and server stubs generated from contracts/; never hand-edited ; generated=true
config/env/ ; R ; Environment examples ; closed=true
config/env/local.example ; R ; Local example
config/env/staging.example ; R ; Staging example
config/env/production.example ; R ; Production example
config/scripts/ ; R ; setup-local, run-local, backup, restore, release, rollback, smoke-test
docs/stack/ ; R ; Stack records ; closed=true
docs/stack/stack-register.md ; R ; Stack register
docs/stack/decision-matrix.md ; R ; Decision matrix
docs/stack/evaluation-plan.md ; R ; Evaluation plan
docs/stack/compatibility.md ; R ; Compatibility
docs/stack/licences.md ; R ; Licences
docs/stack/lock-record.md ; R ; Stack lock record
docs/foundation.md ; R ; How a feature extends each foundation part
docs/source-policy.md ; R ; Source and branching policy
docs/coding-standards.md ; R ; Coding standards
docs/review-checklist.md ; R ; Code review checklist
docs/contracts/review-checklist.md ; R ; Contract Build pull request checklist
docs/ai/ ; R ; AI-assisted build records ; closed=true
docs/ai/ai-use-policy.md ; R ; AI use policy
docs/ai/tool-register.md ; R ; Tool register
docs/ai/skills.md ; R ; Skills
docs/ai/task-template.md ; R ; Task template
docs/build/ ; R ; Build order records
docs/build/feature-order.md ; R ; Feature order
docs/build/story-map.md ; R ; Story map
docs/build/definition-of-ready.md ; R ; Definition of Ready
docs/build/definition-of-done.md ; R ; Definition of Done
docs/build/slices/{slice-id}/context.md ; R ; Context pack per slice ; repeat=true
docs/security/secrets.md ; R ; Secret inventory: names, owners, rotation, never values
docs/verification/ ; R ; Contract verification records ; closed=true
docs/verification/{feature-name}-{verification-doc}.md ; R ; plan, elements, report, go-no-go per feature ; repeat=true
docs/evidence/ ; R ; Evidence store
docs/evidence/README.md ; R ; Evidence index
docs/evidence/{feature-name}/ ; R ; Evidence per feature ; repeat=true
docs/evidence/release-{version}/ ; R ; Evidence per release: SBOM, provenance, test and scan results, checksums ; repeat=true
docs/implementation/ ; R ; Implementation exit ; closed=true
docs/implementation/exit-criteria.md ; R ; Exit criteria
docs/implementation/exit-review.md ; R ; Exit review

@testing
tests/integration/ ; R ; Integration tests
tests/integration/{feature-name}.{test-ext} ; R ; One file per feature ; repeat=true
tests/e2e/ ; R ; End-to-end tests
tests/e2e/{feature-flow}.{test-ext} ; R ; One user journey per file ; repeat=true
tests/contract/ ; R ; Provider and consumer contract tests
tests/performance/ ; R ; Load scripts and thresholds
tests/accessibility/ ; R ; Automated accessibility checks per page
tests/security/ ; R ; DAST config, abuse cases
tests/characterization/{system}/ ; C:a legacy system is being replaced ; Pins legacy behaviour before replacement ; repeat=true
tests/fixtures/ ; R ; Synthetic test data, factories
tests/helpers/ ; R ; Test helpers
tests/{test-config} ; R ; Test runner configuration
docs/testing/ ; R ; Testing records ; closed=true
docs/testing/plan/ ; R ; Test plans
docs/testing/plan/test-plan-{release}.md ; R ; Release test plan ; repeat=true
docs/testing/plan/test-data-plan.md ; R ; Test data plan
docs/testing/cases/ ; R ; Test cases
docs/testing/cases/{feature-id}.cases.md ; R ; Cases per feature ; repeat=true
docs/testing/reports/{release}/ ; R ; Completion report, defect summary, coverage ; repeat=true
docs/testing/reports/{release}/completion-report.md ; R ; Test completion report ; repeat=true
docs/testing/reports/{release}/defect-summary.md ; R ; Defect summary ; repeat=true
docs/testing/reports/{release}/coverage.md ; R ; Coverage ; repeat=true
docs/testing/defects/ ; R ; Defect records or tracker export
docs/testing/defects/{defect-id}.md ; O ; One file per defect ; repeat=true

@review
docs/reviews/ ; R ; Review records ; closed=true
docs/reviews/README.md ; R ; Index: review, date, decision, record link
docs/reviews/{gate}/ ; R ; One folder per gate ; repeat=true
docs/reviews/{gate}/{date}-{gate}.md ; R ; Entry criteria, findings, decision, signers ; repeat=true
docs/reviews/audits/ ; R ; Configuration audits
docs/reviews/audits/fca-{version}.md ; R ; Functional configuration audit ; repeat=true
docs/reviews/audits/pca-{version}.md ; R ; Physical configuration audit ; repeat=true
docs/reviews/actions.md ; R ; Open actions: owner, due date, status

@release
docs/release/ ; R ; Release records ; closed=true
docs/release/compliance/ ; R ; Published compliance texts ; closed=true
docs/release/compliance/privacy-policy.md ; R ; Published text, version and date
docs/release/compliance/data-safety.md ; R ; Google Play Data safety answers
docs/release/compliance/accessibility-statement.md ; R ; EAA / WCAG conformance statement
docs/release/{version}/ ; R ; One folder per release ; repeat=true
docs/release/{version}/release-notes.md ; R ; Release notes ; repeat=true
docs/release/{version}/release-checklist.md ; R ; Release checklist ; repeat=true
docs/release/{version}/go-no-go.md ; R ; Decision, signers, conditions ; repeat=true
docs/release/{version}/rollback-plan.md ; R ; Rollback plan ; repeat=true
frontend/store/{locale}/ ; R ; Title, descriptions, changelogs, images per locale ; repeat=true
frontend/store/{locale}/changelogs/ ; R ; Store release notes per version code ; repeat=true
frontend/store/{locale}/changelogs/{version-code}.txt ; R ; Release notes for 1 version code ; repeat=true
frontend/store/{locale}/images/ ; R ; Store listing images ; repeat=true
deploy/base/ ; C:deployment manifests are not kept in a separate configuration repository ; Shared manifests
deploy/overlays/ ; C:deployment manifests are not kept in a separate configuration repository ; One overlay per environment
deploy/overlays/staging/ ; C:deployment manifests are not kept in a separate configuration repository ; Staging overlay
deploy/overlays/production/ ; C:deployment manifests are not kept in a separate configuration repository ; Production overlay
deploy/compose.{ext} ; C:deployment manifests are not kept in a separate configuration repository ; Local and staging stack
deploy/README.md ; C:deployment manifests are not kept in a separate configuration repository ; How to release and how to roll back
deploy/{container-file} ; C:deployment manifests are not kept in a separate configuration repository ; Pinned base image, non-root

@maintenance
docs/operations/ ; R ; Operations records ; closed=true
docs/operations/on-call.md ; R ; Rota, escalation, contacts
docs/operations/incidents/ ; R ; Incident records
docs/operations/incidents/INC-{year}-{seq}.md ; R ; Timeline, impact, actions ; repeat=true
docs/operations/postmortems/ ; R ; Blameless postmortems
docs/operations/postmortems/PM-{year}-{seq}.md ; R ; Cause, actions, owners ; repeat=true
docs/operations/problems/ ; R ; Problem records
docs/operations/problems/PRB-{year}-{seq}.md ; R ; Root cause across incidents, known errors ; repeat=true
docs/operations/changes/ ; R ; Change records
docs/operations/changes/CHG-{year}-{seq}.md ; R ; Corrective, adaptive, perfective or preventive change ; repeat=true
docs/operations/vulnerabilities/ ; R ; Vulnerability records
docs/operations/vulnerabilities/VUL-{year}-{seq}.md ; R ; Report, advisory, fix version, disclosure date ; repeat=true
docs/operations/contract-monitoring/ ; R ; Contract monitoring per period
docs/operations/contract-monitoring/{month}.md ; R ; Drift, usage, deprecation progress ; repeat=true
docs/operations/slo-reports/ ; R ; SLO reports per period
docs/operations/slo-reports/{month}.md ; R ; SLO attainment and error budget ; repeat=true
docs/operations/deprecations.md ; R ; Deprecated APIs, features, flags: date, replacement, removal version
docs/operations/backup-restore.md ; R ; Schedule, retention, drill results
docs/operations/retirement-plan.md ; R ; How a feature or the app is retired
docs/migration/{system}/ ; C:a legacy system is being replaced ; Migration records ; repeat=true
docs/migration/{system}/plan.md ; C:a legacy system is being replaced ; Approach, slices, owner ; repeat=true
docs/migration/{system}/slices.md ; C:a legacy system is being replaced ; Each slice: routed to new code, date, rollback ; repeat=true
docs/migration/{system}/decommission.md ; C:a legacy system is being replaced ; Criteria met, data moved, legacy folder deleted ; repeat=true

@restructure
docs/restructure/ ; C:an existing repository is restructured ; Restructure records, one folder per run ; closed=true
docs/restructure/{date}/ ; C:an existing repository is restructured ; One restructure run ; repeat=true
docs/restructure/{date}/inventory.json ; C:an existing repository is restructured ; Every tracked file: path, bytes, SHA-256, last commit ; repeat=true
docs/restructure/{date}/findings.json ; C:an existing repository is restructured ; Checker output before the move: rule, path, action ; repeat=true
docs/restructure/{date}/duplicates.json ; C:an existing repository is restructured ; Identical-file groups: hash, canonical copy, decision ; repeat=true
docs/restructure/{date}/move-map.json ; C:an existing repository is restructured ; Old path to new path, action, reason, batch, approver ; repeat=true
docs/restructure/{date}/verification.json ; C:an existing repository is restructured ; Checker output after the move, counts, hash comparison ; repeat=true
docs/restructure/{date}/restructure-record.json ; C:an existing repository is restructured ; Owner, batches, pull requests, move commits, sign-off ; repeat=true
.git-blame-ignore-revs ; C:an existing repository is restructured ; Move-only commits, 1 SHA per line with a comment

@folder-lock
tools/structure/ ; R ; The standard, copied from the Folders tab ; closed=true
tools/structure/structure.json ; R ; Tailored manifest; tailoredFrom = master version
tools/structure/structure.schema.json ; R ; Validates structure.json
tools/structure/{checker} ; R ; Compares the repository with structure.json, JSON output
docs/adr/ ; R ; Project-level decisions
docs/adr/{adr-number}-folder-structure.md ; R ; Tailoring record: roles kept, renamed, dropped
docs/reviews/folder-lock/ ; R ; Folder Lock reviews
docs/reviews/folder-lock/{date}-folder-lock.md ; R ; Entry, findings, decision, signers ; repeat=true
{platform-folder}/workflows/structure-check ; R ; Pipeline job: fails on any structure error ; pathIsPrefix=true
"""

PLACEHOLDERS = {
  "variables": {
    "feature-name": {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "user-login"},
    "feature-id":   {"pattern": "^FEAT-[0-9]{3,}$", "example": "FEAT-001"},
    "feature-flow": {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "sign-up-to-first-order"},
    "page-id":      {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "home"},
    "provider":     {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "payment-provider"},
    "service":      {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api"},
    "alert-name":   {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api-error-rate-high"},
    "alert-file":   {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api"},
    "dashboard":    {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "api-overview"},
    "topic":        {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "database-engine"},
    "name":         {"pattern": "^[a-z0-9]+([._-][a-z0-9]+)*$", "example": "libfoo"},
    "system":       {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "old-billing"},
    "slice-id":     {"pattern": "^[A-Za-z0-9]+(-[A-Za-z0-9]+)*$", "example": "FEAT-001-S1"},
    "gate":         {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "design-gate"},
    "description":  {"pattern": "^[a-z0-9]+(-[a-z0-9]+)*$", "example": "add-email-index"},
    "verification-doc": {"pattern": "^(plan|elements|report|go-no-go)$", "example": "plan"},
    "adr-number":   {"pattern": "^[0-9]{4}$", "example": "0001"},
    "release":      {"pattern": "^v?[0-9]+\\.[0-9]+\\.[0-9]+$", "example": "1.2.0"},
    "version":      {"pattern": "^v?[0-9]+\\.[0-9]+\\.[0-9]+$", "example": "1.2.0"},
    "locale":       {"pattern": "^[a-z]{2,3}(_[A-Z]{2})?$", "example": "en"},
    "date":         {"pattern": "^[0-9]{4}-[0-9]{2}-[0-9]{2}$", "example": "2026-12-08"},
    "month":        {"pattern": "^[0-9]{4}-[0-9]{2}$", "example": "2026-12"},
    "year":         {"pattern": "^[0-9]{4}$", "example": "2026"},
    "seq":          {"pattern": "^[0-9]{4}$", "example": "0001"},
    "timestamp":    {"pattern": "^[0-9]{14}$", "example": "20261208093000"},
    "defect-id":    {"pattern": "^DEF-[0-9]{4}$", "example": "DEF-0001"},
    "ext":          {"pattern": "^[a-z0-9]+$", "example": "yaml"},
    "version-code": {"pattern": "^[0-9]+$", "example": "42"},
    "test-ext":     {"pattern": "^[a-z0-9]+(\\.[a-z0-9]+)*$", "example": "test.ts"}
  },
  "tailoring": {
    "platform-folder":        {"example": ".github", "description": "Source-platform folder"},
    "toolchain-version-file": {"example": ".fvmrc", "description": "SDK / runtime version pin file"},
    "hooks-config":           {"example": ".pre-commit-config.yaml", "description": "Pre-commit hooks file"},
    "editor-folder":          {"example": ".vscode", "description": "Editor settings folder"},
    "dependency-bot-config":  {"example": ".github/dependabot.yml", "description": "Dependency update bot file"},
    "generated":              {"example": "generated", "description": "Folder for generated clients and stubs"},
    "dependency-file":        {"example": "package.json", "description": "Back-end dependency manifest"},
    "lock-file":              {"example": "package-lock.json", "description": "Back-end lock file"},
    "app-entry-point":        {"example": "main.ts", "description": "Back-end entry point file"},
    "container-file":         {"example": "Containerfile", "description": "Container build file"},
    "test-config":            {"example": "playwright.config.ts", "description": "Test runner configuration file"},
    "checker":                {"example": "check_structure.py", "description": "Structure checker script"}
  }
}

entries, stage = [], None
for raw in SRC.strip().splitlines():
    line = raw.strip()
    if not line: continue
    if line.startswith("@"): stage = line[1:]; continue
    parts = [p.strip() for p in line.split(" ; ")]
    path, pres, purpose, extras = parts[0], parts[1], parts[2], parts[3:]
    e = {"path": path, "kind": "folder" if path.endswith("/") else "file", "stage": stage}
    if pres == "R": e["presence"] = "required"
    elif pres == "O": e["presence"] = "optional"
    else:
        assert pres.startswith("C:"), line
        e["presence"] = "conditional"; e["condition"] = pres[2:]
    e["purpose"] = purpose
    for x in extras:
        k, v = x.split("=", 1)
        e[k] = (v == "true") if v in ("true", "false") else v
    entries.append(e)

# integrity checks before writing
paths = [e["path"] for e in entries]
dups = {p for p in paths if paths.count(p) > 1}
assert not dups, dups
known = set(PLACEHOLDERS["variables"]) | set(PLACEHOLDERS["tailoring"])
used = set(re.findall(r"\{([a-z-]+)\}", " ".join(paths)))
assert used <= known, used - known
folders = {p for p in paths if p.endswith("/")}
for p in paths:  # every parent folder listed (except the root)
    parent = p.rstrip("/").rsplit("/", 1)
    if len(parent) == 2:
        par = parent[0] + "/"
        # walk up until a listed folder
        chain = par
        assert any(chain.startswith(f) or chain == f for f in folders | {""}), p

import html as _h, glob as _g
PAGES = os.path.join(HERE, "..")
def _txt(x): return _h.unescape(re.sub(r"<[^>]+>", "", x)).strip()
def _split(sub):
    """'condition (citation).' -> (condition, citation); citation = last balanced (...) group."""
    t = sub.rstrip()
    if t.endswith("."): t = t[:-1]
    if not t.endswith(")"): return sub.strip(), ""
    depth = 0
    for i in range(len(t) - 1, -1, -1):
        if t[i] == ")": depth += 1
        elif t[i] == "(":
            depth -= 1
            if depth == 0: return t[:i].rstrip(), t[i+1:-1]
    return sub.strip(), ""
def read_tab(path):
    t = open(path, encoding="utf-8").read()
    slug = os.path.basename(os.path.dirname(path))
    tab = {"order": int(slug[:2]), "stage": slug[3:], "page": "Workshop/folders/" + slug + "/" + os.path.basename(path),
           "title": _txt(re.search(r"<h1>(.*?)</h1>", t).group(1)), "lead": _txt(re.search(r'<p class="lead">(.*?)</p>', t, re.S).group(1)),
           "syntax": _h.unescape(re.sub(r"<[^>]+>", "", re.search(r"<pre[^>]*>(.*?)</pre>", t, re.S).group(1))).split("\n"),
           "levels": []}
    for lv in re.split(r'<div class="level-box"', t)[1:]:
        m = re.search(r'<span[^>]*>Level ([0-9]+) — (.*?)</span>', lv)
        note = re.search(r'<p class="muted"[^>]*>(.*?)</p>', lv)
        L = {"level": int(m.group(1)), "title": _txt(m.group(2)), "confirm": _txt(note.group(1)) if note else "", "groups": []}
        for gp in re.split(r'<div class="pill"', lv)[1:]:
            gm = re.search(r'>([0-9]+) &middot; (.*?)</div>', gp)
            G = {"group": int(gm.group(1)), "title": _txt(gm.group(2)), "checkpoints": []}
            for cid, ctitle, csub in re.findall(r'<strong>([0-9]+\.[0-9]+) &middot; (.*?)</strong><div class="sub">(.*?)</div></div></li>', gp, re.S):
                cond, cite = _split(_txt(csub))
                G["checkpoints"].append({"id": cid, "title": _txt(ctitle), "condition": cond, "citation": cite})
            L["groups"].append(G)
        tab["levels"].append(L)
    tab["references"] = [dict(zip(("source", "whatItDoes", "point"), map(_txt, r)))
                         for r in re.findall(r"<tr><td>(.*?)</td><td>(.*?)</td><td>(.*?)</td></tr>", t)]
    sb = re.search(r"Standards basis: (.*?)</p>", t)
    tab["standardsBasis"] = [x.strip() for x in _txt(sb.group(1)).split(" · ")] if sb else []
    return tab
tabs = [read_tab(p) for p in sorted(_g.glob(os.path.join(PAGES, "[0-9][0-9]_*", "01_*.html")))]
cps = [c for tb in tabs for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"]]
nocite = [(tb["stage"], c["id"]) for tb in tabs for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"] if not c["citation"]]
for tb in tabs:  # IDs strictly ascending in page order, gate last
    ids = [tuple(map(int, c["id"].split("."))) for L in tb["levels"] for G in L["groups"] for c in G["checkpoints"]]
    assert ids == sorted(ids) and len(ids) == len(set(ids)), tb["stage"]
stages = [tb["stage"] for tb in tabs]
assert {e["stage"] for e in entries} <= set(stages), {e["stage"] for e in entries} - set(stages)

# Drift check: every file or folder name in the HTML trees has a JSON entry.
# Covered elsewhere: neverCommitted patterns and naming examples matched by placeholder entries.
COVERED = {"FEAT-001.md", "[release]/YYYYMMDDHHMMSS-FEAT-NNN-[feature-name]-[description].sql",
           "verification/[feature]-plan.md", "-elements.md", "-report.md", "-go-no-go.md", "DEF-NNNN.md"}
def _norm(x):
    x = re.sub(r"\[([a-zA-Z-]+)\]", r"{\1}", x)
    for a in ("YYYY-MM-DD", "YYYY-MM", "YYYY", "FEAT-NNN", "NNNN"): x = x.replace(a, "{x}")
    return re.sub(r"\{[a-zA-Z-]+\}", "*", x).strip("/").split("/")[-1]
_have = {_norm(e["path"]) for e in entries}
_never = {_norm(x) for x in ["build/", ".dart_tool/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp", ".DS_Store", "Thumbs.db", ".env", "key.properties", "*.jks", "*.keystore"]}
drift = []
for tb in tabs:
    for line in tb["syntax"]:
        code = re.sub(r"^[│├└─\s]+", "", line.split("#")[0])
        for tok in re.split(r"\s+·\s+|\s+", code):
            tok = tok.strip(" ·,()")
            if not re.search(r"[./]", tok) or tok in COVERED or tok in ("(ignore", "file):", "(generated)"): continue
            n = _norm(tok)
            if n and n not in _have and n not in _never: drift.append((tb["stage"], tok))
assert not drift, drift

manifest = {
  "$schema": "./structure.schema.json",
  "manifestVersion": "1.0.0",
  "title": "Repository folder structure — web + Android full-stack application",
  "source": "Architecture Flow · Workshop/folders/ (10 tab pages) · built by Workshop/folders/html-to-json-converter/html_to_json.py",
  "rules": {
    "unlistedTopLevel": "error",
    "unlistedInClosedFolder": "error",
    "missingRequired": "error",
    "neverCommittedPresent": "error",
    "duplicateContent": "error",
    "folderNameCase": "kebab-case",
    "duplicateHash": "SHA-256",
    "duplicateAllowed": ["**/LICENSE", "**/.gitkeep", "**/README.md"]
  },
  "neverCommitted": ["build/", ".dart_tool/", "coverage/", "tmp/", "*.log", "*.bak", "*.orig", "*.swp",
                     ".DS_Store", "Thumbs.db", ".env", "key.properties", "*.jks", "*.keystore"],
  "placeholders": PLACEHOLDERS,
  "entries": entries,
  "tabs": tabs
}
with open(OUT, "w") as f:
    json.dump(manifest, f, indent=2, ensure_ascii=False); f.write("\n")
from collections import Counter
print(len(entries), "entries ·", len(tabs), "tabs ·", len(cps), "checkpoints · without citation:", nocite)
print(len(entries), "entries"); print(Counter(e["stage"] for e in entries)); print(Counter(e["presence"] for e in entries))
