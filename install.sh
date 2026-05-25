#!/usr/bin/env bash
set -Eeuo pipefail

# hermes-meeting installer
#
# Usage:
#   curl -fsSL https://raw.githubusercontent.com/dandacompany/hermes-meeting/main/install.sh | bash
#   curl -fsSL .../install.sh | bash -s -- --uninstall

PLUGIN_NAME="hermes-meeting"
PLUGIN_REPO="dandacompany/hermes-meeting"
PLUGINS_DIR="${HOME}/.hermes/plugins"
TARGET_DIR="${PLUGINS_DIR}/${PLUGIN_NAME}"

UNINSTALL=0
for arg in "$@"; do
  case "$arg" in
    --uninstall) UNINSTALL=1 ;;
  esac
done

err() { echo "ERROR: $*" >&2; }
info() { echo "INFO: $*"; }
ok() { echo "OK: $*"; }

require() {
  command -v "$1" >/dev/null 2>&1 || { err "$1 is required"; exit 1; }
}

require git
require python3

if ! command -v hermes >/dev/null 2>&1; then
  err "hermes CLI not found. Install Hermes Agent first."
  exit 1
fi

if [ "${UNINSTALL}" = "1" ]; then
  info "Uninstalling ${PLUGIN_NAME}..."
  rm -rf "${TARGET_DIR}"
  ok "Removed ${TARGET_DIR}"
  info "Restart your Hermes gateway."
  exit 0
fi

mkdir -p "${PLUGINS_DIR}"
if [ -d "${TARGET_DIR}/.git" ]; then
  info "Updating existing ${PLUGIN_NAME}..."
  git -C "${TARGET_DIR}" pull --ff-only
else
  info "Cloning ${PLUGIN_NAME}..."
  git clone "https://github.com/${PLUGIN_REPO}.git" "${TARGET_DIR}"
fi

info "Installing Python dependencies..."
python3 -m pip install --user -e "${TARGET_DIR}" >/dev/null

info "Running doctor..."
if ! python3 -m hermes_meeting; then
  err "Doctor failed. Plugin may not be compatible with this Hermes version."
  exit 2
fi

ok "${PLUGIN_NAME} installed."
cat <<EOF

Next steps:
  1. In your Slack workspace, enable Interactivity for the moderator app.
  2. Register the /meeting slash command on the moderator app manifest.
  3. Restart your Hermes gateway:
       systemctl --user restart hermes-gateway-*.service
     or stop and restart your foreground gateway.

EOF
