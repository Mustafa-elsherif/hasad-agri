# Security

Report a problem privately through **Security → Report a vulnerability** on this repository.

- **Pinned data.** The three source files are downloaded from a fixed commit of Our World in Data's dataset repository and must match SHA-256 checksums. A changed file is deleted, not used.
- **No code in data.** Models are retrained from the data, not loaded from files, and nothing is unpickled.
- **A local page.** The dashboard loads two JSON files from its own site under a content policy that blocks other scripts and connections. Country and crop names are inserted as text, never as markup.
- **Command line.** `hasad` only reads the JSON file it is given and prints text.

These are estimates for understanding trends, not advice for farm decisions.
