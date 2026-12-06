# OpenClaw 2026.11.13 edition 17

WhatsApp connections now request the current Web protocol version during setup. This restores the native connection path when the service retires the bundled version. The change retains the existing account credentials and disconnect handling. [Source and regression tests](patches/343-restore-native-whatsapp-after-web-version-retirement.patch)

The first 342 topics are identical to [edition 16](../2026.11.13-public.16/README.md). Applying all 343 topics reconstructs Git tree `91b5d2792aa3ce17110236b7217127b50ca8efab`.

From the control-plane checkout, reconstruct the gateway in a clean upstream checkout.

```sh
git clone --depth 1 --branch v2026.11.13 https://github.com/openclaw/openclaw.git ../openclaw-november-17
python3 scripts/reconstruct_runtime.py ../openclaw-november-17 --package-dir runtime/releases/2026.11.13-public.17 --apply
```

The Darwin distribution and companion use source `646cb4bb6eb6`. Add `--native-distribution --native-companion` to include both.
