# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project Overview

This is an MCP (Model Context Protocol) ToolKit project focused on building a containerized AI tool ecosystem. The project follows a documentation-driven development approach with comprehensive architectural guidelines provided in `Instructions.md`.

## System Architecture

The MCP ToolKit is designed around a multi-layered architecture:

```
Context Layers (Hierarchical):
├── Infrastructure: Docker + Private Container Registries
├── Protocol: MCP (Model Context Protocol) via JSON-RPC over HTTP
├── Orchestration: Python CLI Toolkit acting as a Gateway Proxy
└── Integration: LLM Client Configuration Management (e.g., Claude, Cursor)
```

### Core Components

The system consists of two main components:

1. **MCP Catalog**: A GitHub-hosted repository of verified, versioned MCP servers packaged as Docker images
2. **MCP Toolkit**: A Python-based CLI that manages the lifecycle of containerized MCP servers

Expected module structure (to be implemented):
```
mcp_toolkit/
├── cli.py              # ArgumentParser/Click command interface
├── gateway.py          # Flask proxy server with request filtering
├── docker_manager.py   # Container lifecycle management
├── security.py         # Runtime controls and sensitive data filtering
├── config_templates/   # Client-specific JSON configurations
└── utils.py            # Logging, error handling, validation
```

## Development Guidelines

### Agent-Optimized Patterns

This project uses three main development patterns as defined in `Instructions.md`:

1. **Tool Use Pattern**: For server development with dynamic external resource interaction
2. **Reflection Pattern**: For multi-component debugging with self-correction and learning
3. **Planning Pattern**: For breaking down large, long-horizon tasks into manageable sub-tasks

### Security Requirements

All development must follow these security principles:
- Runtime controls with Docker resource limits (`--cpus=1`, `--memory=2g`)
- Data filtering using regex-based interception to block sensitive data
- No logging of sensitive content (API keys, tokens, ticket content)
- All secrets must be passed via environment variables
- Container security scanning with no HIGH/CRITICAL vulnerabilities

### Quality Standards

- All endpoints must return valid JSON-RPC 2.0 responses
- All Python code must include type hints and be formatted with Black
- Comprehensive exception management and structured JSON-RPC error responses
- Schema-based validation for all configuration files

## Current State

This repository currently contains only documentation (`Instructions.md`) with no implemented code. The project is in the planning/design phase, ready for implementation following the architectural guidelines provided.

## Context Engineering Principles

When working on this project, remember that context engineering is not just about what you ask, but about what the AI knows when you ask it. The structure is designed to optimize situational awareness through layered, hierarchical information that maximizes clarity within the model's context window.