# Naming and historical compatibility

The repository and canonical checkout folder are `LocalHarness`. Use
`manage_models.py`, `setup_localharness.sh/.ps1` and
`start_localharness.sh/.ps1`. These resolve runtime/model paths from the checkout;
there is no second Qwen-only runtime to configure.

Old `setup_qwen.*` / `start_qwen.*` scripts remain forwarding wrappers.
`QWEN_*` environment overrides remain supported legacy configuration keys, not
a requirement to use a Qwen-family model. Existing model preset names describe
actual model families and should not be renamed.

An existing workspace may retain `qwen-local -> LocalHarness` for running
servers and saved client/runtime configuration. New IDE configuration should
use `LocalHarness`. Restart a server normally after migrating its configuration;
do not stop or reinstall models merely to change a folder name.
