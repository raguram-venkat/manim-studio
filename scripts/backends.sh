# Switch the model behind Claude Code per command, without editing config files.
# Source it from ~/.bashrc (or your cc profile script):
#
#   source ~/path/to/manim-studio/scripts/backends.sh
#
# Then prefix any command:
#   ai-claude claude            your Claude subscription (strips gateway variables)
#   ai-or claude                OpenRouter
#   ai-ds claude                DeepSeek's Anthropic-compatible API
#   ai-or cc loop               works with your own launcher functions too
#   ai-which                    show which backend the current shell would use
#
# Each wrapper sets variables only for that one command, so backends never leak into
# each other. OpenRouter/DeepSeek also get their own CLAUDE_CONFIG_DIR so your claude.ai
# login in ~/.claude is never touched (no /logout dance). Run `ai-link-config` once to
# share your ~/.claude settings, skills, agents and CLAUDE.md with those dirs.
#
# Put your keys and model choices in ~/.bashrc BEFORE sourcing this file:
#   export OPENROUTER_API_KEY="sk-or-..."
#   export OR_MAIN_MODEL="<openrouter id, must support tools>"      # used for opus + sonnet aliases
#   export OR_FAST_MODEL="<cheaper openrouter id, tools>"           # haiku alias + background tasks
#   export DEEPSEEK_API_KEY="sk-..."
# Pick OpenRouter models from https://openrouter.ai/models filtered by tool-calling support.

_ai_require() {
  local missing=0 v
  for v in "$@"; do
    if [ -z "${!v:-}" ]; then echo "ai: set $v in ~/.bashrc first" >&2; missing=1; fi
  done
  return $missing
}

ai-claude() {
  env -u ANTHROPIC_BASE_URL -u ANTHROPIC_AUTH_TOKEN -u ANTHROPIC_API_KEY -u ANTHROPIC_MODEL \
      -u ANTHROPIC_DEFAULT_OPUS_MODEL -u ANTHROPIC_DEFAULT_SONNET_MODEL -u ANTHROPIC_DEFAULT_HAIKU_MODEL \
      -u CLAUDE_CODE_SUBAGENT_MODEL "$@"
}

ai-or() {
  _ai_require OPENROUTER_API_KEY OR_MAIN_MODEL OR_FAST_MODEL || return 1
  CLAUDE_CONFIG_DIR="${AI_OR_CONFIG_DIR:-$HOME/.claude-openrouter}" \
  ANTHROPIC_BASE_URL="https://openrouter.ai/api" \
  ANTHROPIC_AUTH_TOKEN="$OPENROUTER_API_KEY" \
  ANTHROPIC_API_KEY="" \
  ANTHROPIC_DEFAULT_OPUS_MODEL="$OR_MAIN_MODEL" \
  ANTHROPIC_DEFAULT_SONNET_MODEL="$OR_MAIN_MODEL" \
  ANTHROPIC_DEFAULT_HAIKU_MODEL="$OR_FAST_MODEL" \
  CLAUDE_CODE_SUBAGENT_MODEL="$OR_FAST_MODEL" \
  "$@"
}

ai-ds() {
  # DeepSeek maps claude-opus* to its pro model and sonnet/haiku to its flash model itself.
  _ai_require DEEPSEEK_API_KEY || return 1
  CLAUDE_CONFIG_DIR="${AI_DS_CONFIG_DIR:-$HOME/.claude-deepseek}" \
  ANTHROPIC_BASE_URL="https://api.deepseek.com/anthropic" \
  ANTHROPIC_AUTH_TOKEN="$DEEPSEEK_API_KEY" \
  ANTHROPIC_API_KEY="" \
  "$@"
}

ai-which() {
  case "${ANTHROPIC_BASE_URL:-}" in
    "") echo "claude.ai subscription (no gateway set)";;
    *openrouter*) echo "OpenRouter (exported in this shell)";;
    *deepseek*) echo "DeepSeek (exported in this shell)";;
    *) echo "custom gateway: $ANTHROPIC_BASE_URL";;
  esac
}

ai-link-config() {
  # Share your normal ~/.claude settings/skills/agents/CLAUDE.md with the gateway config dirs.
  local d item
  for d in "${AI_OR_CONFIG_DIR:-$HOME/.claude-openrouter}" "${AI_DS_CONFIG_DIR:-$HOME/.claude-deepseek}"; do
    mkdir -p "$d"
    for item in settings.json skills agents commands CLAUDE.md; do
      if [ -e "$HOME/.claude/$item" ] && [ ! -e "$d/$item" ]; then
        ln -s "$HOME/.claude/$item" "$d/$item" && echo "linked $d/$item"
      fi
    done
  done
}
