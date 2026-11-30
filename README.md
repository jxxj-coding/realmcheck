# RealmCheck

Audit any [Gno.land](https://gno.land) realm and publish the report on-chain.
Built for the [Gnome Tavern hackathon](https://dorahacks.io/hackathon/gnome-tavern/detail)
on the Gno.land Onyx testnet.

## What it does

Most realms are unaudited black boxes. RealmCheck runs a small set of
automated checks against any realm and writes the result to a public
on-chain registry, so anyone can see at a glance whether a realm is
alive, documented, tested, and free of banned imports.

**Checks** (score = 100 × passed / total):

| Check | Meaning |
|---|---|
| `page_ok` | the realm's gnoweb page loads |
| `render_nonempty` | the page shows `Render` output |
| `has_source` | the `$source` tab lists `.gno` files |
| `has_tests` | a `_test.gno` file exists |
| `has_crossing_funcs` | at least one crossing function (`func X(... realm)`) |
| `has_render` | source defines `func Render(` |
| `no_banned_imports` | no `os` / `net/http` / `syscall` / `runtime` / `unsafe` imports |

## Demo video

[`realmcheck-demo.mp4`](realmcheck-demo.mp4) (72 s, 1280×720) walks through
the real Onyx testnet run: auditing the counter realm (score 100),
deploying the registry realm (height 1534906), publishing Report #0
(height 1534923), and verifying it on the registry page. Frames are
rendered from the verified transcript by `scripts/make_video.py`.

## Live deployment (Onyx testnet)

- Registry realm: [`gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/realmcheck`](https://latest.testnets.gno.land/r/g17l82yg3lddxgaufnls053wv8qdhs54cxwr5zzr/realmcheck)
- View reports in the browser (the realm's `Render` lists the newest 10),
  or call `ReportString(<id>)` / `ReportCount()` / `Latest()`.

## Audit a realm

```sh
python3 auditor/audit.py gno.land/r/<address>/<name>
```

Publish the report on-chain (Onyx testnet only, costs testnet GNOT from
the faucet — no real funds):

```sh
python3 auditor/audit.py gno.land/r/<address>/<name> --submit
```

`--submit` shells out to `gnokey maketx call` and needs the local RPC
forwarder (`rpc-forwarder.py` in this repo's tooling notes) on
`127.0.0.1:26657`, because `gnokey` does not follow the sandbox egress
proxy when talking to the public RPC directly. See `docs/NETWORK.md`.

## The registry realm

`realm/` holds the Gno code (`realmcheck.gno`, `realmcheck_test.gno`):

- `SubmitReport(cur realm, target, score, passed, failed) int` — records a
  report and returns its ID. The auditor address comes from the live
  crossing frame (`cur.Previous().Address()`), never from a parameter,
  so it cannot be spoofed. Score must be 0–100.
- `ReportCount() int`, `ReportString(id int) string`, `Latest() string`
- `Render(path string) string` — lists the newest reports.

```sh
cd realm
gno fmt ./... && gno lint ./... && gno test ./...
```

Deploy (Onyx testnet):

```sh
gnokey maketx addpkg \
  -pkgpath "gno.land/r/<your-g1-address>/realmcheck" \
  -pkgdir . -gas-fee 5000ugnot -gas-wanted 5000000 \
  -chainid onyx-1 -remote http://127.0.0.1:26657 <key-name>
```

## Project status

Built during the Gnome Tavern hackathon (Nov 23 – Dec 18, 2026).
Testnet only — nothing here touches mainnet or real funds.
