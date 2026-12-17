# Copyright The IntelliRig Authors
# SPDX-License-Identifier: Apache-2.0
#
# The throwaway Linux environment of tests/isolated/run.py (H-27, decision 29):
# Python with this repository's pinned test requirements (ShellCheck among
# them), Git, and PowerShell 7. Building it downloads packages; running it
# needs no network, and run.py gives it none.
#
# python:3.12-slim, pinned by digest.
FROM python@sha256:2f17fc044b579bab302c2e8054d3a686e2cb9a83de48e70534b94cd8ebbe06a9

# PowerShell 7, pinned by version and by the checksum its release notes give
# (github.com/PowerShell/PowerShell/releases/tag/v7.7.1, read 2026-12-16).
ARG PWSH_VERSION=7.7.1
ARG PWSH_SHA256=a65a8c81e51dbc4d4f492c737b0a0c635444107748bfb470b04819932dde79eb

# PowerShell runs without the ICU libraries when globalization is invariant.
ENV DOTNET_SYSTEM_GLOBALIZATION_INVARIANT=1 \
    POWERSHELL_TELEMETRY_OPTOUT=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates curl git libgcc-s1 libstdc++6 \
    && rm -rf /var/lib/apt/lists/*

RUN curl -fsSL -o /tmp/pwsh.tar.gz \
        "https://github.com/PowerShell/PowerShell/releases/download/v${PWSH_VERSION}/powershell-${PWSH_VERSION}-linux-x64.tar.gz" \
    && echo "${PWSH_SHA256}  /tmp/pwsh.tar.gz" | sha256sum -c - \
    && mkdir -p /opt/pwsh \
    && tar -xzf /tmp/pwsh.tar.gz -C /opt/pwsh \
    && chmod +x /opt/pwsh/pwsh \
    && ln -s /opt/pwsh/pwsh /usr/local/bin/pwsh \
    && rm /tmp/pwsh.tar.gz

COPY requirements-harness.txt /tmp/requirements-harness.txt
RUN python -m pip install --no-cache-dir -r /tmp/requirements-harness.txt \
    && rm /tmp/requirements-harness.txt

WORKDIR /work
