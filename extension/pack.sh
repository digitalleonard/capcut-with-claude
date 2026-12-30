#!/bin/bash
# Builds dist/capcut-with-claude.mcpb (Claude desktop app) and dist/capcut-with-claude-skill.zip
set -e; cd "$(dirname "$0")/.."; T=$(mktemp -d); mkdir -p dist; X=(--exclude node_modules --exclude __pycache__ --exclude .DS_Store)
cp extension/server.mjs extension/manifest.json .claude-plugin/icon.png LICENSE "$T/"; rsync -a "${X[@]}" skills/capcut-with-claude/ "$T/skill/"
npx -y @anthropic-ai/mcpb validate "$T/manifest.json"; npx -y @anthropic-ai/mcpb pack "$T" "$PWD/dist/capcut-with-claude.mcpb"
Z=$(mktemp -d); rsync -a "${X[@]}" skills/capcut-with-claude "$Z/"; rm -f dist/capcut-with-claude-skill.zip; (cd "$Z" && zip -qr "$OLDPWD/dist/capcut-with-claude-skill.zip" capcut-with-claude); ls -la dist
