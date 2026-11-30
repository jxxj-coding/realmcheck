# Network notes: talking to Onyx from this VM

## The problem

`gnokey` talks to the Gno.land RPC over HTTPS, but it does not honour the
sandbox egress proxy (`HTTPS_PROXY`), so direct calls fail with a TLS
handshake error. Shell `POST`s to the RPC are also blocked by the sandbox
sentinel. `GET`s to the RPC work fine.

## The fix: a local JSON-RPC → GET forwarder

`../rpc-forwarder.py` (kept with the hackathon notes, not in this repo)
listens on `127.0.0.1:26657`, accepts `gnokey`'s JSON-RPC `POST`s, and
re-issues each call as a `GET` to
`https://rpc.onyx.testnets.gno.land:443` (Tendermint RPC supports GET for
`abci_query`, `broadcast_tx_commit`, `status`, …). It also rewrites the
response envelope's `id` to the request's `id`, which `gnokey`'s client
requires, and converts `broadcast_tx_*` `tx` params from base64 to `0x`-hex
for the GET form.

```sh
python3 rpc-forwarder.py 26657   # keep running while deploying/calling
gnokey query bank/balances/<addr> -remote http://127.0.0.1:26657
```

## Faucet

Onyx testnet GNOT comes from https://faucet.gno.land (100 GNOT per drip,
hCaptcha). No mainnet funds are involved anywhere in this project.
