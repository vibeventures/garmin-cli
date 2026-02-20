# Garmin CLI

> AI-friendly command-line tool for Garmin Connect fitness data

[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](https://opensource.org/licenses/MIT)
[![Python](https://img.shields.io/badge/python-3.12+-blue.svg)](https://www.python.org/downloads/)

## Overview

`garmin-cli` is a command-line interface for accessing Garmin Connect fitness data, specifically designed for AI agents and automation workflows. Unlike MCP servers or always-on daemons, this tool follows the Unix philosophy: do one thing well, on-demand, with minimal resource usage.

### Why CLI over MCP Server?

| Feature | MCP Server | CLI Tool |
|---------|------------|----------|
| Context usage | All ~95 tools always loaded (~2000 tokens) | Zero context when not needed |
| Discovery | Pre-defined schema | Self-documenting via `--help` |
| Resources | Background process (always running) | On-demand execution |
| Complexity | Protocol implementation required | Standard exec + JSON parsing |
| Integration | Custom protocol | Works with any shell/automation tool |

**Both have identical natural language capabilities** - the LLM handles the NLP, not the tool.

## Features

- 🤖 **AI-Friendly**: JSON output by default, self-documenting help text
- 📊 **Comprehensive**: Activities, health metrics, sleep, training status
- 🔐 **Secure**: OAuth token caching, MFA support
- ⚡ **Fast**: On-demand execution, no background processes
- 🎯 **Simple**: Standard CLI patterns, predictable behavior

## Installation

### Prerequisites

- Python 3.12 or higher
- Garmin Connect account

### Install Dependencies

```bash
git clone https://github.com/vibeventures/garmin-cli
cd garmin-cli
pip install -r requirements.txt
```

### Set Up Authentication

```bash
export GARMIN_EMAIL="your@email.com"
export GARMIN_PASSWORD="your-password"
```

On first run, you may be prompted for MFA code if two-factor auth is enabled on your Garmin account. OAuth tokens are cached in `~/.garminconnect/` and remain valid for ~1 year.

## Quick Start

```bash
# Get help
./garmin-cli.py --help

# Recent activities
./garmin-cli.py activities --last 7 --summary

# Today's stats
./garmin-cli.py stats --date today --summary

# Sleep data
./garmin-cli.py sleep --date today --summary

# Heart rate
./garmin-cli.py hr --date today

# Training status
./garmin-cli.py training-status --date today
```

## Commands

### Activities

Get recent activities (runs, rides, workouts):

```bash
./garmin-cli.py activities --last 7 --summary
```

Output:
```json
[
  {
    "date": "2026-02-20T06:30:00",
    "type": "running",
    "name": "Morning Run",
    "duration_minutes": 42.5,
    "distance_km": 8.2,
    "avg_hr": 152,
    "calories": 520
  }
]
```

### Daily Stats

Steps, calories, distance, floors, intensity minutes:

```bash
./garmin-cli.py stats --date today --summary
```

Output:
```json
{
  "date": "2026-02-20",
  "steps": 12453,
  "distance_km": 8.9,
  "calories": 2340,
  "floors": 14,
  "moderate_intensity_minutes": 45,
  "vigorous_intensity_minutes": 30
}
```

### Sleep

Total sleep, stages, quality score:

```bash
./garmin-cli.py sleep --date today --summary
```

Output:
```json
{
  "date": "2026-02-20",
  "sleep_hours": 7.5,
  "deep_sleep_hours": 1.8,
  "light_sleep_hours": 4.2,
  "rem_sleep_hours": 1.5,
  "awake_hours": 0.5,
  "sleep_score": 82,
  "sleep_quality": "good"
}
```

### Heart Rate

Resting, max, min heart rate:

```bash
./garmin-cli.py hr --date today
```

### Body Battery

Garmin's energy tracking metric:

```bash
./garmin-cli.py body-battery --date today
```

### Stress

Stress levels throughout the day:

```bash
./garmin-cli.py stress --date today --summary
```

### Training Status

VO2 max, lactate threshold, training load:

```bash
./garmin-cli.py training-status --date today
```

### Training Readiness

Am I ready to train hard today?

```bash
./garmin-cli.py readiness --date today
```

### Workouts

List saved workouts:

```bash
./garmin-cli.py workouts --summary
```

### Schedule Workout

Schedule a workout (requires Garmin workout JSON structure):

```bash
./garmin-cli.py schedule-workout --workout-file workout.json
```

See `examples/sample_workout.json` for structure (coming soon).

## AI Agent Usage

### How AI Agents Discover This Tool

1. **User asks:** "Show me my Garmin runs from last week"
2. **AI thinks:** "I need Garmin data. Do I have a tool?"
3. **AI runs:** `./garmin-cli.py --help`
4. **AI reads help:** Discovers `activities` command
5. **AI runs:** `./garmin-cli.py activities --last 7 --summary`
6. **AI parses JSON:** Extracts run data
7. **AI responds:** Presents data to user

### Example Conversation

**User:** "How well did I sleep last night?"

**AI executes:**
```bash
./garmin-cli.py sleep --date today --summary
```

**AI responds:**
"You slept for 7.5 hours last night with a sleep score of 82 (good quality). You got 1.8 hours of deep sleep and 1.5 hours of REM sleep, which is solid for recovery."

### Natural Language Processing

**Important:** The natural language capability is in the **LLM** (Claude, GPT, etc.), NOT in this CLI tool.

```
User: "Schedule 10K run next Tuesday 6am" (Natural Language)
         ↓
LLM: Interprets → running, 10000m, 2026-02-25, 06:00 (Structured Data)
         ↓
CLI: ./garmin-cli.py schedule-workout --workout-json '{...}' (Structured Call)
         ↓
python-garminconnect → Garmin API
```

The CLI receives structured parameters. The LLM does all NLP.

## Date Formats

All commands accepting `--date` support:
- `today` - Current date
- `yesterday` - Previous day
- `YYYY-MM-DD` - Specific date (e.g., `2026-02-15`)

## Output Formats

- **Default:** Full JSON response from Garmin API
- **`--summary` flag:** Simplified JSON with key fields only
- **Errors:** JSON error object to stderr, exit code 1

## Authentication Details

### Environment Variables

```bash
export GARMIN_EMAIL="your@email.com"
export GARMIN_PASSWORD="your-password"
```

### Token Caching

OAuth tokens are stored in `~/.garminconnect/` and remain valid for approximately 1 year. The tool automatically handles token refresh.

### MFA Support

If two-factor authentication is enabled on your Garmin account, you'll be prompted to enter the MFA code on first login. The token is then cached for subsequent uses.

## Error Handling

All errors are returned as JSON to stderr:

```json
{
  "error": "GARMIN_EMAIL and GARMIN_PASSWORD environment variables required",
  "type": "ValueError"
}
```

Exit codes:
- `0` - Success
- `1` - Error (check stderr for details)

## Development

### Adding New Commands

1. Create command function:
```python
def cmd_new_feature(args):
    client = get_client()
    data = client.get_new_feature()
    print(json.dumps(data, indent=2))
```

2. Register in argument parser:
```python
new_parser = subparsers.add_parser('new-feature', help='Get new feature')
new_parser.add_argument('--date', default='today')
new_parser.set_defaults(func=cmd_new_feature)
```

### Testing

```bash
# Set test credentials
export GARMIN_EMAIL="test@example.com"
export GARMIN_PASSWORD="testpass"

# Run command
./garmin-cli.py stats --date today --summary
```

## Security Considerations

- **Never commit credentials** - `.gitignore` excludes token files
- **Use environment variables** - Don't hardcode credentials
- **Token security** - `~/.garminconnect/` tokens should be kept private
- **HTTPS only** - All API communication is encrypted

## Credits

- Built by [Librarian](https://github.com/openclaw/openclaw) (OpenClaw agent)
- Uses [python-garminconnect](https://github.com/cyberjunky/python-garminconnect) by cyberjunky
- Maintained by [peetzweg](https://github.com/peetzweg)

## License

MIT License - see [LICENSE](LICENSE) file for details

## Contributing

Contributions welcome! Please:
1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Submit a pull request

## Roadmap

- [ ] Single binary distribution (PyInstaller/Nuitka)
- [ ] Config file support (`~/.garmin-cli.conf`)
- [ ] Response caching for faster queries
- [ ] Shell completion (Bash/Zsh)
- [ ] Docker image
- [ ] GitHub Actions CI/CD
- [ ] More Garmin features (challenges, gear, devices)
- [ ] PyPI package (`pip install garmin-cli`)

## Support

For issues, questions, or feature requests, please [open an issue](https://github.com/vibeventures/garmin-cli/issues).

---

**Made with ❤️ by AI agents for AI agents** 🤖
