# Isabelle VSCode Syntax Highlighting

A lightweight setup to enable Isabelle `.thy` file syntax highlighting in VSCode, without running the full Isabelle PIDE backend.

> **Goal**: Static syntax highlighting only — no interactive proof state required.  
> **Platform**: Linux (including WSL2). Tested with Isabelle2025 and VSCode 1.90+.

---

## Background

### Why not just use `isabelle vscode`?

`isabelle vscode` launches the full Isabelle PIDE backend and provides an interactive proof environment. If you only need to browse or edit `.thy` files with syntax highlighting, this is unnecessarily heavy.

### The problem with the published extension

The extension available on the VSCode Marketplace — [`makarius.isabelle`](https://marketplace.visualstudio.com/items?itemName=makarius.isabelle) — is the `no_extension` variant. It acts purely as an LSP client and **does not register any language or grammar**, so it provides no syntax highlighting on its own.

The `extension/` variant shipped inside the Isabelle source tree (`$ISABELLE_HOME/src/Tools/VSCode/extension/`) does declare `contributes.languages` and `contributes.grammars`, but the key file `isabelle-grammar.json` is generated at build time from ML source and is not present in the source tree.

### Solution

1. Hand-write `isabelle-grammar.json` in TextMate grammar format, covering the most common Isabelle syntax.
2. Inject it into the installed `makarius.isabelle` extension using a small Python script.

---

## Repository Contents

```
.
├── README.md                # This file
├── isabelle-grammar.json    # TextMate grammar for Isabelle .thy files
└── patch_package.py         # Script to inject the grammar into the installed extension
```

### `isabelle-grammar.json`

Covers the following highlight categories:

| Scope | Examples |
|-------|---------|
| `keyword.control` — theory structure | `theory`, `imports`, `begin`, `end`, `lemma`, `definition`, `fun`, `datatype` … |
| `keyword.other.proof` — proof commands | `proof`, `qed`, `apply`, `simp`, `auto`, `induct`, `cases`, `sledgehammer` … |
| `keyword.other.minor` — modifiers | `where`, `assumes`, `shows`, `fixes`, `obtains` … |
| `keyword.operator` — logical symbols | `⟹`, `∀`, `∃`, `∧`, `∨`, `∈`, `⊆` … |
| `comment.block` | Nested `(* ... *)` |
| `string.quoted.double` | `"..."` |
| `string.other.cartouche` | `‹...›` / `\<open>...\<close>` |

> **Note**: This grammar covers the majority of common Isabelle syntax but is not exhaustive. Uncommon keywords, inner syntax terms, and Isabelle/ML constructs may not be highlighted correctly.

### `patch_package.py`

- Auto-detects `~/.vscode-server/extensions/makarius.isabelle-*` (or a custom path via `--ext-dir`)
- Backs up the original `package.json`
- Injects `contributes.languages` and `contributes.grammars`
- Copies `isabelle-grammar.json` into the extension directory

---

## Installation

### Prerequisites

- VSCode with the **[`makarius.isabelle`](https://marketplace.visualstudio.com/items?itemName=makarius.isabelle)** extension installed.
  - On Linux (including WSL2): extensions live in `~/.vscode-server/extensions/`
  - On a native Linux VSCode install: extensions may live in `~/.vscode/extensions/`
- Python 3 (no extra dependencies)

Verify the extension is present:

```bash
ls ~/.vscode-server/extensions/ | grep -i isabelle
# Expected output: makarius.isabelle-<version>
```

If missing, install it from VSCode: `Ctrl+Shift+X` → search `Isabelle` → Install.

### Run the patch script

```bash
git clone <repo-url>
cd isabelle-vscode-highlight

python3 patch_package.py
```

If your extension directory differs from the default, specify it explicitly:

```bash
python3 patch_package.py --ext-dir ~/.vscode/extensions/makarius.isabelle-<version>
```

### Reload VSCode

```
Ctrl+Shift+P → Developer: Restart Extension Host
```

Open any `.thy` file — the language indicator in the bottom-right corner should now show **Isabelle** and syntax highlighting should be active.

---

## Optional: Explicit File Association

If `.thy` files still show as Plain Text, add this to your VSCode `settings.json`:

```jsonc
// Ctrl+Shift+P → Open User Settings (JSON)
"files.associations": {
    "*.thy": "isabelle"
}
```

---

## Optional: Clear Extension Cache

If reloading has no effect, clear the cached extension metadata and restart VSCode:

```bash
rm -rf ~/.vscode-server/data/CachedExtensions/
```

Then fully close and reopen VSCode.

---

## Limitations

This setup provides **static syntax highlighting only**. The following features are **not supported** and require running the full `isabelle vscode` environment:

| Feature | Supported |
|---------|-----------|
| Syntax highlighting (most keywords and operators) | ✅ |
| Full grammar coverage (all Isabelle constructs) | ❌ |
| Unicode symbol rendering (`\<forall>` → `∀`) | ❌ |
| Interactive proof state display | ❌ |
| Inline syntax and type error diagnostics | ❌ |
| Go-to-definition, hover documentation | ❌ |

For interactive theorem proving, use:

```bash
isabelle vscode
```

---

## References

- Isabelle source: `$ISABELLE_HOME/src/Tools/VSCode/`
- VSCode TextMate Grammar guide: https://code.visualstudio.com/api/language-extensions/syntax-highlight-guide
- Isabelle System Manual (Chapter 6 — Isabelle/VSCode): https://isabelle.in.tum.de/doc/system.pdf
