# Luminate Online Secure Uploader

🔒 **PRIVATE REPOSITORY** - Contains secure credentials and upload functionality for Luminate Online PageBuilders.

## Overview

This is the private companion to the [luminate_decomposer](https://github.com/yourusername/luminate_decomposer) public repository. It provides secure browser automation to upload PageBuilder content back to Luminate Online with your login credentials.

## Features

- 🔐 **Secure Authentication** - Credentials stored in gitignored config file
- 💾 **Automatic Backups** - Creates timestamped backups before each upload
- 📊 **Progress Tracking** - Visual progress bars and detailed logging
- 🔄 **Batch Operations** - Upload multiple PageBuilders at once
- ⚠️ **Error Handling** - Robust error handling with retry logic
- 🧪 **Dry Run Mode** - Test uploads without making changes
- 📋 **Manifest-Based** - Works with manifest files from the decomposer

## Security Features

- ✅ All sensitive files are gitignored
- ✅ Credentials never appear in code or logs
- ✅ Automatic backup before any changes
- ✅ Session cleanup after operations
- ✅ Secure browser automation with minimal permissions

## Setup

### 1. Install Dependencies

```bash
pip install -r requirements.txt
```

### 2. Configure Credentials

```bash
# Create config file from template
python secure_upload.py setup

# Edit config.json with your credentials
nano config.json
```

Required configuration:
```json
{
  "luminate": {
    "base_url": "https://danafarber.jimmyfund.org",
    "username": "your_actual_username",
    "password": "your_actual_password"
  }
}
```

### 3. Test Authentication

```bash
python secure_upload.py test-auth
```

## Usage

### Basic Upload

Upload all PageBuilders from a decomposer manifest:

```bash
python secure_upload.py upload /path/to/manifest.json
```

### Advanced Options

```bash
# Dry run (preview without uploading)
python secure_upload.py upload manifest.json --dry-run

# Upload specific PageBuilders only
python secure_upload.py upload manifest.json --include "header" --include "footer"

# Exclude certain PageBuilders
python secure_upload.py upload manifest.json --exclude "backup_"

# Verbose output
python secure_upload.py upload manifest.json --verbose
```

### Complete Workflow

1. **Decompose** (in public repo):
   ```bash
   cd /path/to/luminate_decomposer
   python luminate_pagebuilder_decomposer.py imaginedisplay_cancer
   ```

2. **Copy files** to private repo:
   ```bash
   cp -r imaginedisplay_cancer_hierarchical_workflow /path/to/private/repo/
   ```

3. **Upload** (in private repo):
   ```bash
   cd /path/to/private/repo
   python secure_upload.py upload imaginedisplay_cancer_hierarchical_workflow/upload_manifest.json
   ```

## Commands

| Command | Description |
|---------|-------------|
| `upload` | Upload PageBuilders from manifest file |
| `test-auth` | Test authentication with Luminate |
| `setup` | Create config.json from template |
| `validate-config` | Validate configuration file |

## File Structure

```
luminate_decomposer_private/
├── .gitignore                 # Protects sensitive files
├── config.json.template       # Template for credentials
├── config.json               # Your actual credentials (GITIGNORED)
├── requirements.txt           # Python dependencies
├── luminate_uploader.py       # Core uploader class
├── secure_upload.py           # Command-line interface
├── backups/                   # Automatic backups (GITIGNORED)
├── logs/                      # Upload logs (GITIGNORED)
└── README.md                  # This file
```

## Configuration Options

### Upload Settings
```json
{
  "upload_settings": {
    "delay_between_uploads": 2,     // Seconds between uploads
    "max_retries": 3,               // Retry failed uploads
    "backup_before_upload": true,   // Create backups
    "headless_browser": true,       // Run browser in background
    "browser_timeout": 30           // Browser timeout in seconds
  }
}
```

### Security Settings
```json
{
  "security": {
    "enable_backups": true,         // Enable automatic backups
    "backup_directory": "./backups", // Backup location
    "log_uploads": true,            // Log upload activities
    "verify_upload_success": true   // Verify uploads completed
  }
}
```

## Backup System

The uploader automatically creates backups before any upload:
- **Location**: `./backups/` directory
- **Format**: `{pagebuilder_name}_backup_{timestamp}.html`
- **Retention**: Manual cleanup (review and delete old backups as needed)

## Logging

Upload activities are logged to:
- **Console**: Real-time progress and status
- **File**: `luminate_upload.log` (detailed logs)

## Troubleshooting

### Authentication Issues
```bash
# Test your credentials
python secure_upload.py test-auth

# Validate config file
python secure_upload.py validate-config
```

### Browser Issues
- Ensure Chrome is installed
- Check your network connection
- Try disabling headless mode in config.json

### Upload Failures
- Check the backup files to see what was there before
- Review logs in `luminate_upload.log`
- Try uploading individual PageBuilders to isolate issues

## Best Practices

1. **Always test first**: Use `--dry-run` before actual uploads
2. **Regular backups**: The system creates automatic backups, but consider manual backups for critical changes
3. **Credential security**: Never commit config.json or share credentials
4. **Network stability**: Ensure stable internet connection for uploads
5. **Monitor logs**: Check logs for any warnings or errors

## Security Considerations

⚠️ **IMPORTANT SECURITY NOTES**:

1. **Never commit config.json** - Contains your login credentials
2. **Keep this repo private** - Contains sensitive upload functionality
3. **Use strong passwords** - Your Luminate account should have a strong password
4. **Regular credential rotation** - Change passwords periodically
5. **Monitor upload logs** - Review logs for unauthorized activity

## Support

For issues with:
- **Public decomposer**: Open issue in the public luminate_decomposer repo
- **Private uploader**: Review logs and troubleshooting section above
- **Luminate Online**: Contact your organization's Luminate administrator

## Version History

- **v1.0.0**: Initial release with secure upload functionality

---

🔒 **Remember**: This repository contains sensitive credentials. Keep it private and secure! 