# Agentic Drop Zone - Containerized Version
FROM node:20-slim

# Install system dependencies
RUN apt-get update && apt-get install -y \
    git \
    procps \
    sudo \
    curl \
    jq \
    python3 \
    python3-pip \
    python3-venv \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

# Install uv (Python package manager)
RUN curl -LsSf https://astral.sh/uv/install.sh | sh
ENV PATH="/root/.cargo/bin:$PATH"

# Install Claude Code CLI - specific version that works on host
RUN npm install -g @anthropic-ai/claude-code@1.0.109

# Install GitHub CLI (needed for project management)
RUN curl -fsSL https://cli.github.com/packages/githubcli-archive-keyring.gpg | dd of=/usr/share/keyrings/githubcli-archive-keyring.gpg \
    && chmod go+r /usr/share/keyrings/githubcli-archive-keyring.gpg \
    && echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/githubcli-archive-keyring.gpg] https://cli.github.com/packages stable main" | tee /etc/apt/sources.list.d/github-cli.list > /dev/null \
    && apt-get update \
    && apt-get install gh -y

# Create user and directories
RUN useradd -m -s /bin/bash dropzone && \
    mkdir -p /workspace /home/dropzone/.claude /home/dropzone/.config && \
    chown -R dropzone:dropzone /workspace /home/dropzone

# Switch to dropzone user
USER dropzone
WORKDIR /workspace

# Set environment variables
ENV CLAUDE_CONFIG_DIR=/home/dropzone/.claude
ENV SHELL=/bin/bash
ENV PATH="/home/dropzone/.cargo/bin:$PATH"

# Install uv for dropzone user
RUN curl -LsSf https://astral.sh/uv/install.sh | sh

# Copy the dropzone script and configuration
COPY --chown=dropzone:dropzone sfs_agentic_drop_zone.py /workspace/
COPY --chown=dropzone:dropzone drops.yaml /workspace/
COPY --chown=dropzone:dropzone .claude/ /workspace/.claude/

# Copy environment file if it exists
COPY --chown=dropzone:dropzone .env* /workspace/

# Install Python dependencies required by the dropzone script
RUN python3 -m pip install --break-system-packages --no-cache-dir \
    "pydantic>=2.0.0" \
    "pydantic-core>=2.0.0" \
    "watchdog>=3.0.0" \
    "pyyaml>=6.0" \
    "rich>=13.0.0" \
    "anthropic>=0.25.0" \
    "python-dotenv>=1.0.0"

# Create dropzone directories
RUN mkdir -p /workspace/agentic_drop_zone/echo_zone \
    /workspace/test_dropzone \
    /workspace/specs \
    /workspace/work \
    /workspace/processed

# Health check
HEALTHCHECK --interval=30s --timeout=10s \
    CMD claude --help || exit 1

# Expose volume for authentication
VOLUME ["/home/dropzone/.claude"]

# Default command
CMD ["bash", "-c", "uv run sfs_agentic_drop_zone.py"]