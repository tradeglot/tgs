# TGS-3: Product package, `.glotpkg` v1

Status: **1.0** · 2026-12 · Schema: [manifest.schema.json](manifest.schema.json) · Examples: [source package](example-source-manifest.json), [compiled package](example-manifest.json) · Signed test vector: [test-vector.json](test-vector.json)

> **What exists today.** Glot Studio and the Glot engine build and sign *source packages* (§2a). Compiled packages are defined here so that the format does not change when the compiler ships; no released tool builds them yet.

A `.glotpkg` is the only runnable unit of Glot code. The run contract is "package hash + compiler version + inputs + data + seed" ([spec](https://github.com/tradeglot/glot-spec/blob/main/spec/glot-spec-1.0.md) §17). Packages are built and signed locally (Engine Protocol `package/pack` builds the manifest and entries, the front end writes the ZIP and signs); marketplace distribution, buyer binding and encryption come in a later version.

## 1. Container

- A ZIP archive (APPNOTE 6.3.x subset): no ZIP64 below 4 GiB, no encryption at ZIP level, no comments, no extra fields.
- Entries are written sorted by path (byte order), modification time fixed at 1980-01-01 00:00, method `STORE` for `manifest.json` and `signatures/*`, `DEFLATE` allowed for the rest.
- The package identity never depends on the ZIP bytes. It is the hash of the canonical manifest (§4), and the manifest lists the SHA-256 of every other entry. Two packers may produce different ZIP bytes for the same package hash.
- Paths are relative, use `/`, contain no `..`, no absolute paths, no symlinks; maximum 255 bytes; maximum 4,096 entries; maximum uncompressed size 256 MiB.

## 2. Entries

| Path | Required | Content |
| --- | --- | --- |
| `manifest.json` | Yes | §3 |
| `bytecode/<module>.glbc` | Compiled packages | Compiled modules; `<module>` is the module path with `/` replaced by `.` |
| `models/<name>.glotml` | When `ml.load` is used | Model packages ([`ml-and-testing.md`](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/ml-and-testing.md) §1.1) |
| `source/**` | Source packages; optional in compiled ones | Glot source |
| `debug/sourcemap.json` | Optional | Bytecode offset to source line map for the debugger and error locations |
| `tests/results.json` | Optional | Results of `glot test` at pack time (count, passed, run contract) |
| `signatures/developer.sig` | To be shown as signed, and in every registry | §5 |
| `signatures/tradeglot.sig` | No | Registry countersignature, reserved for a later version |

The bytecode format itself (`.glbc`) is not part of this standard; it is versioned by `bytecodeVersion` in the manifest.

### 2a. Source packages

A source package carries Glot source and no bytecode, so a project can be saved, signed and shared as one file before it is compiled:

- `compiler.bytecodeVersion` is `0`, there is no `bytecode/` entry, and `source/<entry>` carries the entry module. `tests/results.json` is added when the file has `test` blocks.
- `compiler.tzdata` and `compiler.currencyTable` are `none`. `cost` and `portability` are left out, because the compiler measures them; a reader never shows a missing value as zero.
- `entry` is the path of the source file under `source/`.
- The package hash (§4) and the signature (§5) are made as for compiled packages.
- A source package runs from its source. A registry may refuse `bytecodeVersion` 0.

## 3. Manifest

`manifest.json` is UTF-8 JSON valid against [manifest.schema.json](manifest.schema.json). Main fields:

| Field | Meaning |
| --- | --- |
| `format` | Always `glotpkg/1` |
| `name`, `version` | Package name (`owner/name`) and semantic version |
| `kind` | `indicator`, `strategy`, `expert`, `library` ([spec](https://github.com/tradeglot/glot-spec/blob/main/spec/glot-spec-1.0.md) §3) |
| `glot` | Language version the source declares (`1.0`; `0.3` and `0.2` are accepted with the same meaning) |
| `compiler` | `version` (the compiler release), `bytecodeVersion` (`0` in a source package, §2a), `tzdata` (for example `2026a`, [`core.md`](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/core.md) §5), `currencyTable` (pinned currency table) |
| `entry` | Entry module |
| `declaration` | Values from the program header: `fill`, `processOnClose`, `account`, `calcOn`, `timeframe`, `overlay` |
| `inputs` | One entry per `input`: name, type, default, `optimize`, `choices`, bounds |
| `requires` | `universe` size, distinct `data.series` count, history depth used, ML operators used |
| `cost` | Compiled packages only: `steps_per_bar_p95`, `memory_peak`, `min_level` (the smallest resource level, 1 to 3, whose limits the package fits in) |
| `portability` | Compiled packages only: score 0–100 and the items that cost points ([spec](https://github.com/tradeglot/glot-spec/blob/main/spec/glot-spec-1.0.md) §19) |
| `dependencies` | Imported libraries with exact version and package hash (from `glot.lock`) |
| `models` | `.glotml` files with their hashes ([`ml-and-testing.md`](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/ml-and-testing.md) §1.1) |
| `entries` | Every entry except `manifest.json` and `signatures/*`, with SHA-256 and size |
| `converted` | Optional: source language and converter version when the code came from a converter, and whether AI-assisted lines are present |
| `tests` | Number of `test` blocks (a listing needs at least 3) |
| `license` | SPDX identifier or `LicenseRef-<name>` |

The manifest holds no build timestamp, host name or user name, so the same source and compiler give the same package hash.

## 4. Package hash

1. Serialize the manifest with the JSON Canonicalization Scheme (RFC 8785).
2. `packageHash = "sha256:" + hex(SHA-256(canonical bytes))`.

Because `entries` and `models` list the hash of every file, the package hash covers the whole package. This is the hash in the run contract, the replay log header ([`ml-and-testing.md`](https://github.com/tradeglot/glot-spec/blob/main/spec/stdlib/ml-and-testing.md) §5.2) and the Glot MCP package handle (`pkg:sha256:...`).

## 5. Signatures

- `signatures/developer.sig` is JSON: `{ "alg": "ed25519", "keyId": "<base64url of the SHA-256 of the raw public key>", "publicKey": "<base64url>", "signature": "<base64url>" }`, signing the 32 bytes of the package hash (the bytes, not the hex text). base64url is written without padding. [test-vector.json](test-vector.json) holds a manifest, its canonical form, its hash and a signature made with a published test key.
- Keys are created locally and stay on the device.
- A package with a missing or invalid signature still runs locally but shows "unsigned" in the Studio; a registry (extensions now, the marketplace later) refuses it.
- A later version adds `signatures/tradeglot.sig` (registry countersignature) and an `encryption` block for buyer-bound bytecode. v1 readers must reject a manifest whose `encryption` is anything other than `none`.

## 5a. Run packages for closed sharing

A service that shares a compiled package without its source builds a run package: the same manifest with the `source/**` and `debug/sourcemap.json` entries removed from `entries`, then hashed (§4) and signed (§5) again. Run packages stay on the service that runs them and are never sent to a client. Visibility is not a manifest field, so changing it never changes a package hash.

## 6. Loading rules

The VM refuses a package (error before the first bar) when: the format is not `glotpkg/1`; an entry hash or size does not match; `compiler.bytecodeVersion` is newer than the VM; a dependency hash does not match; a model file uses an operator not on the allowed list ([spec](https://github.com/tradeglot/glot-spec/blob/main/spec/glot-spec-1.0.md) §10). A different `compiler.version` with the same `bytecodeVersion` loads, but the run contract names the package's compiler version and results are compared as [spec](https://github.com/tradeglot/glot-spec/blob/main/spec/glot-spec-1.0.md) §1 requires.

## 7. Versions

`glotpkg/1` is fixed. A later 1.x of this standard may add optional manifest fields and entries. A reader refuses a manifest field it does not know, because the field may change how the package must be read; the reader says that a newer version is needed.

Decided for 1.0: identity comes from the canonical manifest, not from the archive bytes, so two packers agree; signatures are Ed25519 with keys that stay with the developer; the manifest has no timestamp, so the same source and compiler give the same hash; visibility is not a manifest field, so changing who may see a package never changes its hash.
