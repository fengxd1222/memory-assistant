# Changelog

All notable changes to the Memory Assistant Plugin will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.0.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [1.0.0] - 2026-02-03

### Added
- Auto-detect memory triggers ("请记住", "我强调", "重要", "记住", "注意")
- Smart project vs global memory detection
- Intelligent search mode selection (vector/keyword/hybrid)
- Cross-platform support (macOS, Linux, Windows)
- Zero-configuration installation
- SessionStart/SessionEnd hooks for memory system integration
- Project memory directories (.claude-memory/)
- Remember skill for automatic memory saving
- Recall skill for smart memory search
- Comprehensive test suite (41 tests, all passing)
- User documentation (README, USER_GUIDE, ARCHITECTURE)

### Changed
- Migrated from MCP-based to Skill-based architecture
- No per-project .mcp.json configuration needed
- Global installation via hooks instead of per-project setup
- Uses SHA-256 instead of MD5 for project ID hashing

### Fixed
- Memories not saving without explicit configuration
- Search mode requiring manual specification
- Platform detection issues on Windows
- Path handling inconsistencies across platforms

## [Unreleased]

### Added
- Initial plugin architecture
