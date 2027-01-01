# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
#
# The throwaway Linux environment of tests/live/codex_isolated.py (H-41,
# decision 16): Python, Git, node and the Codex CLI, for tier 3's Codex
# sessions. Nothing of the repository is copied in here; the runner hands the
# test code to the running container, and removes this image after the run.
#
# python:3.12-bookworm, pinned by digest (read 2026-12-31). It carries Git.
FROM python@sha256:1881c05f01b230414fa4b1fc23f0ac4890a34d1ebdfddbf8e06324dc0bf02ff3

# node, pinned by version and by the checksum nodejs.org gives for it
# (nodejs.org/dist/v26.15.1/SHASUMS256.txt, read 2026-12-31).
ARG NODE_VERSION=26.15.1
ARG NODE_SHA256=382e7f8a496c242fcfa2063d23d7904cb5b0629a6cb059e26548f047511e41ae
ARG CODEX_VERSION
ARG PACKAGES

ENV PIP_DISABLE_PIP_VERSION_CHECK=1

# bubblewrap is what Codex's own sandbox uses on Linux.
RUN apt-get update \
    && apt-get install -y --no-install-recommends bubblewrap=0.12.0-1~deb12u1 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /tmp/node.tar.xz \
        "https://nodejs.org/dist/v${NODE_VERSION}/node-v${NODE_VERSION}-linux-x64.tar.xz" \
    && echo "${NODE_SHA256}  /tmp/node.tar.xz" | sha256sum -c - \
    && tar -xJf /tmp/node.tar.xz -C /usr/local --strip-components=1 \
    && rm /tmp/node.tar.xz

RUN npm install --global "@openai/codex@${CODEX_VERSION}" \
    && python -m pip install --no-cache-dir ${PACKAGES}

RUN useradd --create-home codex
USER codex
WORKDIR /home/codex
