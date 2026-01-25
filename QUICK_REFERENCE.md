# Quick Reference - What Changed

## 🎯 New Features

### 1. Multi-Language Templates
**Location**: Guild Dashboard → "Create Territory Defense Schedule" → "Message Template" dropdown

**Available Templates**:
- English Default (original format)
- German Default (new German translation)

**How to Use**:
1. Select territory
2. **NEW:** Choose template (English or German)
3. Select channel, day, time
4. Create schedule

### 2. Favicon
**What**: Green "7" icon appears in browser tab
**Where**: All pages automatically

### 3. Better UTC Explanation
**What**: Clearer explanation about why UTC is used
**Where**: Guild Dashboard → Time input field
**Says**: "Territory times in Star Trek Fleet Command are shown in UTC..."

## 📊 Visual Changes

### Schedule Table Now Shows Template
```
Territory | Template        | Channel | Day | Time | ...
------------------------------------------------------
Astrida   | English Default | #war   | Mon | 14:00| ...
Corvus    | German Default  | #alerts| Tue | 18:00| ...
```

## 🔧 For Developers

### New Database Table
```sql
message_templates (id, name, content, created_at)
```

### Modified Table
```sql
schedules - added: template_id
```

### Template Variables
- `{system_name}` → Territory name
- `{role_mention}` → @role or @everyone  
- `{timestamp}` → Unix timestamp

## 📁 Important Files

- `migrate_db.py` - Run once to upgrade database
- `IMPLEMENTATION_COMPLETE.md` - Full technical details
- `UPGRADE_GUIDE.md` - User documentation
- `TEST_CHECKLIST.md` - Testing procedures

## 🚀 Restart Instructions

```bash
# If running in Docker
docker-compose restart

# If running manually
# Stop the current process (Ctrl+C)
source venv/bin/activate
python main.py
```

## ✅ Quick Test

1. Open dashboard in browser
2. Check favicon appears (green "7")
3. Go to a guild
4. Look for "Message Template" dropdown
5. Create a test schedule with German template
6. Verify it appears with "German Default" in table

---
**Version**: 2.0 (Template Edition)
**Date**: January 25, 2026
