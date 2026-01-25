# Seven of Nine - Recent Changes Summary

## Changes Made

### 1. Message Template Support (English & German)
- **Added**: `MessageTemplate` model to database (`src/database.py`)
  - Fields: id, name, content, created_at
  - Two default templates: "English Default" and "German Default"
  
- **Added**: Template selection in schedule creation form (`templates/guild.html`)
  - Users can now choose which language template to use when creating a schedule
  - Template selection is now **required** (removed duplicate "Default English Template" option)
  
- **Modified**: Schedule model to include `template_id` field
  - Schedules can now reference a specific message template
  
- **Modified**: Bot message sending (`src/bot.py`)
  - Now supports custom message templates with placeholders: {system_name}, {role_mention}, {timestamp}
  
- **Modified**: Scheduler (`src/scheduler.py`)
  - Fetches and uses the appropriate message template when sending reminders

### 2. Advance Notice Feature ⏰ NEW!
- **Added**: `advance_notice_minutes` field to Schedule model
  - Options: 0 minutes (send at defense time), 5 minutes, or 10 minutes before
  
- **Added**: Advance notice selector in schedule creation form
  - Users can choose when to send the announcement before the defense starts
  
- **Modified**: Scheduler logic (`src/scheduler.py`)
  - Calculates send time by subtracting advance notice from event time
  - **Important**: The timestamp shown in Discord still shows the ACTUAL defense time
  - Example: If defense is at 14:00 and advance notice is 5 mins, message sends at 13:55 but shows "Defense at 14:00"

### 3. Favicon Added
- **Created**: SVG favicon at `/static/favicon.svg`
  - Features a green "7" on black background (matching Seven of Nine theme)
  
- **Modified**: Base template (`templates/base.html`)
  - Added favicon link in HTML head
  
- **Modified**: Web app (`src/web.py`)
  - Added static files mounting to serve favicon and other static assets

### 4. Updated UTC Time Hint
- **Modified**: Guild dashboard (`templates/guild.html`)
  - Changed from: "Times are in UTC. Discord will automatically show the timestamp in each user's local timezone."
  - Changed to: "Territory times in Star Trek Fleet Command are shown in UTC. Please enter the time in UTC to match the in-game schedule. Discord will automatically show the timestamp in each user's local timezone."
  - This clarifies WHY UTC is used (game territory times) rather than just stating it

### 5. Database Migration
- **Updated**: Migration script (`migrate_db.py`)
  - Safely adds new tables and columns to existing databases
  - Initializes default templates
  - Now includes advance_notice_minutes column

## For Developers

### New Database Table
```sql
message_templates (id, name, content, created_at)
```

### Modified Table
```sql
schedules - added: template_id, advance_notice_minutes
```

## How Advance Notice Works

When you set an advance notice (e.g., 5 minutes):
1. **Defense Time**: 14:00 UTC (entered in the form)
2. **Advance Notice**: 5 minutes
3. **Message Sends At**: 13:55 UTC
4. **Timestamp in Discord**: Still shows 14:00 UTC (the actual defense time)

This way, users get notified early but the message clearly shows when the defense actually starts!

## Template Examples

### English Default Template:
```
**🛸 Territory Defense Notification: {system_name}**

{role_mention}

A Territory Defense is scheduled for **<t:{timestamp}:F>** (<t:{timestamp}:R>).

— Transmission complete.
```

### German Default Template:
```
**🛸 Benachrichtigung zur Gebietsverteidigung: {system_name}**

{role_mention}

Eine Gebietsverteidigung ist geplant für **<t:{timestamp}:F>** (<t:{timestamp}:R>).

— Übertragung beendet.
```

## Files Modified

1. `src/database.py` - Added MessageTemplate model, template_id to Schedule
2. `src/web.py` - Added template loading, static files support
3. `src/scheduler.py` - Added template fetching and usage
4. `src/bot.py` - Added custom message template support
5. `templates/base.html` - Added favicon
6. `templates/guild.html` - Added template selector, updated UTC hint
7. `static/favicon.svg` - New file
8. `migrate_db.py` - New migration script

## Deployment Notes

The migration has already been run on the current database. The changes are backward compatible:
- Existing schedules without a template_id will use the default English template
- New schedules can optionally select a template (defaults to English if none selected)

## Testing Recommendations

1. Create a new schedule with English template
2. Create a new schedule with German template  
3. Verify both templates send correctly
4. Verify favicon appears in browser tab
5. Verify UTC hint is clear and helpful
