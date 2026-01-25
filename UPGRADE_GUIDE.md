# Upgrade Guide - Template & Favicon Features

## What's New

This update adds three major improvements to Seven of Nine:

### 1. 🌍 Multi-language Message Templates
You can now send territory defense notifications in multiple languages! The bot comes with:
- **English Default** - The original English template
- **German Default** - A new German (Deutsch) template

When creating a schedule, simply select your preferred template from the dropdown.

### 2. 🎨 Custom Favicon  
The web dashboard now has a custom favicon (the little icon in your browser tab) featuring the number "7" in Seven of Nine's signature green color.

### 3. 📝 Improved UTC Time Hint
The time input field now clearly explains that territory times in Star Trek Fleet Command are shown in UTC, helping users understand why they need to enter times in UTC format.

## How to Use

### Creating a Schedule with a Template

1. Go to your guild's dashboard
2. In the "Create Territory Defense Schedule" section:
   - Select your territory
   - **NEW:** Choose a message template (English or German)
   - Select the channel, day, and time
3. Click "Create Schedule"

The bot will now send messages in your chosen language!

### Template Placeholders

Templates use these placeholders:
- `{system_name}` - The territory name (e.g., "Astrida")
- `{role_mention}` - The role mention or @everyone
- `{timestamp}` - Discord timestamp (shows in user's local time)

## Migration

If you're upgrading from an older version:

1. Stop the bot/web app
2. Run the migration script:
   ```bash
   source venv/bin/activate
   python migrate_db.py
   ```
3. Restart the bot/web app

The migration is **backward compatible**:
- Existing schedules will continue to work
- Schedules without a template will use English by default

## For Developers

### Database Changes

**New Table: `message_templates`**
```sql
CREATE TABLE message_templates (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name VARCHAR NOT NULL,
    content VARCHAR NOT NULL,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
)
```

**Modified Table: `schedules`**
```sql
ALTER TABLE schedules ADD COLUMN template_id INTEGER
```

### Code Changes

Key files modified:
- `src/database.py` - New MessageTemplate model
- `src/web.py` - Template loading and static file serving
- `src/scheduler.py` - Template usage in message sending
- `src/bot.py` - Custom template support
- `templates/guild.html` - Template selector UI
- `templates/base.html` - Favicon link

## Future Enhancements

Potential future additions:
- Custom template creation through the web UI
- More language templates (French, Spanish, etc.)
- Template preview before scheduling
- Template variables for more customization

## Support

If you encounter any issues after upgrading:
1. Check that the migration ran successfully
2. Verify templates exist in the database
3. Check logs for any error messages
4. Ensure static files are being served correctly

Resistance is futile. Efficiency is paramount. 🛸
