# DevLog CLI - Snap Package

[![Get it from the Snap Store](https://snapcraft.io/static/images/badges/en/snap-store-black.svg)](https://snapcraft.io/devlog-cli)

A CLI tool for tracking daily coding progress, packaged as a snap for easy installation on Linux systems.

## Installation

```bash
sudo snap install devlog-cli
```

## Features

- **Daily Logging**: Track your coding accomplishments, challenges, and goals
- **SQLite Storage**: Persistent local storage with no external dependencies
- **Rich Output**: Beautiful terminal output with colors and formatting
- **Search & Filter**: Find logs by date, category, or keywords
- **Export Options**: Export your logs to JSON, CSV, or Markdown

## Usage

```bash
# Add a new log entry
devlog add "Implemented user authentication module"

# Add with category
devlog add "Fixed pagination bug" --category bugfix

# View recent logs
devlog list

# View logs for a specific date
devlog list --date 2025-01-15

# Search logs
devlog search "authentication"

# Export logs
devlog export --format json > my-logs.json
```

## Snap Confinement

This snap uses **strict confinement** for security:

- `home` plug: Access to read/write files in your home directory
- `network` plug: Optional network access for future cloud sync features

Your logs are stored in `~/snap/devlog-cli/current/devlog.db`.

## Building from Source

```bash
# Install snapcraft
sudo snap install snapcraft --classic

# Clone the repository
git clone https://github.com/yourusername/devlog-cli.git
cd devlog-cli

# Build the snap
snapcraft

# Install locally
sudo snap install devlog-cli_1.0.0_amd64.snap --dangerous
```

## Development

### Prerequisites

- Ubuntu 20.04+ or compatible Linux distribution
- Snapcraft installed
- LXD or Multipass for clean builds

### Building

```bash
# Clean build using LXD
snapcraft --use-lxd

# Or using Multipass
snapcraft
```

### Testing

```bash
# Install the locally built snap
sudo snap install ./devlog-cli_*.snap --dangerous

# Run tests
devlog --help
devlog add "Test entry"
devlog list
```

## Publishing to Snap Store

```bash
# Login to Snapcraft
snapcraft login

# Register the snap name (first time only)
snapcraft register devlog-cli

# Upload and release
snapcraft upload devlog-cli_1.0.0_amd64.snap --release=stable
```

## License

MIT License - see [LICENSE](LICENSE) for details.

## Author

Built with ❤️ for the developer community.
