# Update Notes - v2.1 (Advance Notice Edition)

## 🎉 What's New

### ✅ Fixed: Duplicate Template Issue
**Before**: Dropdown showed "Default English Template", "English Default", and "German Default" (confusing!)
**Now**: Only shows "English Default" and "German Default" - clean and clear!

### ⏰ NEW: Advance Notice Feature
Send announcements **before** the defense starts while the timestamp still shows the actual defense time!

**How it works:**
- Select "5 minutes before defense" → Message sends at 13:55 for a 14:00 defense
- Select "10 minutes before defense" → Message sends at 13:50 for a 14:00 defense  
- Select "At defense time" → Message sends at 14:00 (original behavior)

**Why this is awesome:**
- Give your guild members time to prepare
- Message still shows the CORRECT defense time in Discord
- Perfect for last-minute reminders!

## 📋 Creating a Schedule (Updated)

1. **Territory Name**: Select from the list
2. **Message Template**: Choose English or German (REQUIRED - no more "Default" confusion!)
3. **Channel**: Where to send the message
4. **Day & Time**: When the defense occurs (in UTC)
5. **⭐ NEW: Send Announcement**: Choose when to send
   - At defense time (no advance)
   - 5 minutes before
   - 10 minutes before

## 🔍 Example Scenarios

### Scenario 1: Standard Notification
- Defense Time: Monday 14:00 UTC
- Advance Notice: At defense time
- **Result**: Message sends Monday 14:00 UTC showing "Defense at 14:00"

### Scenario 2: 5-Minute Warning
- Defense Time: Monday 14:00 UTC  
- Advance Notice: 5 minutes before
- **Result**: Message sends Monday 13:55 UTC showing "Defense at 14:00"

### Scenario 3: Early Alert (German)
- Defense Time: Wednesday 18:00 UTC
- Template: German Default
- Advance Notice: 10 minutes before
- **Result**: German message sends Wednesday 17:50 UTC showing "Defense at 18:00"

## 🛠️ Technical Details

### Database Changes
- Added `advance_notice_minutes` column to schedules table
- Default value: 0 (no advance notice)
- Values: 0, 5, or 10

### Migration
The migration has been run automatically. Existing schedules have `advance_notice_minutes = 0`.

### Backward Compatibility
✅ All existing schedules continue to work
✅ They will send at the defense time (0 advance notice)
✅ No action needed for existing schedules

## 🎯 Best Practices

**For Important Defenses:**
- Use 10-minute advance notice
- Gives members time to get online

**For Routine Defenses:**
- Use 5-minute advance notice
- Quick reminder without too much lead time

**For Organized Guilds:**
- Use no advance notice (at defense time)
- If members are already coordinated

## 📊 Schedule Table Updates

The schedule table now shows all the details:

```
Territory | Template        | Channel | Day | Time  | Notice  | Next Send
------------------------------------------------------------------------
Astrida   | English Default | #war    | Mon | 14:00 | 5 mins  | 2026-01-27 13:55
Corvus    | German Default  | #war    | Wed | 18:00 | 10 mins | 2026-01-29 17:50
```

## 🔄 Upgrade Instructions

The database has already been migrated! Just restart your application:

```bash
# If using Docker
docker-compose restart

# If running manually
# Stop the app (Ctrl+C), then:
source venv/bin/activate
python main.py
```

## ✨ Quality of Life Improvements

1. **No More Template Confusion**: Single, clear template dropdown
2. **Required Template Selection**: Can't accidentally skip it
3. **Flexible Timing**: Choose the perfect moment to notify
4. **Accurate Timestamps**: Discord always shows the real defense time

---

**Version**: 2.1
**Release Date**: January 25, 2026
**Status**: Ready for Production

Resistance is futile. Efficiency is paramount. 🛸
