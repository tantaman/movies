#!/bin/sh
# Run interactively in Terminal. Both sign-ins use the browser.
set -eu
cd "$(dirname "$0")/.."
for tool in npm npx codex; do
    command -v "$tool" >/dev/null || { echo "Missing $tool in PATH" >&2; exit 1; }
done

prefix=$(npm prefix -g)
if [ ! -w "$prefix/lib/node_modules" ] || [ ! -w "$prefix/bin" ]; then
    export npm_config_prefix="$HOME/.local"
    prefix=$npm_config_prefix
    echo "Installing under $prefix. Keep $prefix/bin in your shell PATH."
fi
export PATH="$prefix/bin:$PATH"
npm i -g @elevenlabs/cli
elevenlabs --version
elevenlabs auth login
npx skills add elevenlabs/skills

url=https://api.elevenlabs.io/v1/mcp
if codex mcp get elevenlabs >/dev/null 2>&1; then
    if ! codex mcp get elevenlabs | grep -Fq "url: $url"; then
        echo "An existing ElevenLabs MCP entry has a different URL. Leaving it untouched." >&2
        exit 1
    fi
    codex mcp login elevenlabs
else
    codex mcp add elevenlabs --url "$url"
fi
codex mcp get elevenlabs >/dev/null
echo "MCP entry registered. If Codex did not open the ElevenLabs authorization page, run codex mcp login elevenlabs."
echo "Reopen Codex to load the new tools."
