#!/usr/bin/env bash
set -euo pipefail
ROOT="$(git rev-parse --show-toplevel)"
cd "$ROOT"

echo "➡️ app_streamlit/: migrando para layout src/"

mkdir -p src
touch src/__init__.py

# mover main.py para src/, se existir
[ -f "main.py" ] && mv -v "main.py" "src/main.py"

# limpar artefatos de build (egg-info) de dentro de src/
if [ -d "src/app_streamlit.egg-info" ]; then
  rm -rf "src/app_streamlit.egg-info"
fi

# garantir ignore de egg-info
if ! grep -q '^*.egg-info/?$' .gitignore 2>/dev/null; then
  echo -e "\n*.egg-info/\n" >> .gitignore
fi

# VS Code: resolver imports via src/
mkdir -p .vscode
cat > .vscode/settings.json <<'JSON'
{
  "python.analysis.extraPaths": ["src"],
  "terminal.integrated.env.linux": { "PYTHONPATH": "${workspaceFolder}/src" },

  "editor.formatOnSave": true,
  "editor.defaultFormatter": null,
  "[json]":     { "editor.defaultFormatter": "esbenp.prettier-vscode" },
  "[jsonc]":    { "editor.defaultFormatter": "esbenp.prettier-vscode" },
  "[yaml]":     { "editor.defaultFormatter": "esbenp.prettier-vscode" },
  "[toml]":     { "editor.defaultFormatter": "esbenp.prettier-vscode" },
  "[markdown]": { "editor.defaultFormatter": "esbenp.prettier-vscode" },
  "[python]":   { "editor.defaultFormatter": "ms-python.black-formatter" },

  "ruff.enable": true
}
JSON

# pyproject.toml: garantir Ruff e Pytest apontando para src
if [ -f pyproject.toml ]; then
  cp pyproject.toml pyproject.toml.bak_migrate_src
  add_block_if_missing () {
    local header="$1"
    local block="$2"
    if ! grep -q "^\[$header\]" pyproject.toml; then
      printf "\n[%s]\n%s\n" "$header" "$block" >> pyproject.toml
    fi
  }
  add_block_if_missing "tool.ruff" $'line-length = 88\ntarget-version = "py312"'
  add_block_if_missing "tool.ruff.lint" $'select = ["E","F","I"]\nignore = []'
  add_block_if_missing "tool.pytest.ini_options" $'pythonpath = ["src"]\naddopts = "-q"\ntestpaths = ["tests"]'
fi

echo "✅ app_streamlit/: migração concluída."
echo "▶️ para rodar: streamlit run src/main.py"
