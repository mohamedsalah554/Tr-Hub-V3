FROM mcr.microsoft.com/devcontainers/python:1-3.12-bookworm

# GitHub Codespaces may need its standard home path even when the
# selected devcontainer user is "vscode". Pre-create it with writable
# ownership so container setup can create its internal config directory.
RUN mkdir -p /home/codespace \
    && chown vscode:vscode /home/codespace
