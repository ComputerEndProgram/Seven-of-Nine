# Testing Checklist

## Before Testing
- [x] Database migration completed
- [x] Default templates created (English & German)
- [x] Favicon created and placed in /static/
- [x] All Python files compile without errors

## Manual Testing Steps

### 1. Test Favicon
- [ ] Open the web dashboard in a browser
- [ ] Check browser tab shows green "7" favicon
- [ ] Refresh page and verify favicon persists

### 2. Test Template Selection
- [ ] Log into the dashboard
- [ ] Navigate to a guild
- [ ] Open "Create Territory Defense Schedule" section
- [ ] Verify "Message Template" dropdown appears
- [ ] Verify dropdown shows:
  - "Default English Template" (empty value)
  - "English Default"
  - "German Default"

### 3. Test Creating Schedule with English Template
- [ ] Select a territory
- [ ] Select "English Default" template
- [ ] Select a channel
- [ ] Set day and time
- [ ] Click "Create Schedule"
- [ ] Verify schedule appears in table
- [ ] Verify "Template" column shows "English Default"

### 4. Test Creating Schedule with German Template
- [ ] Select a territory
- [ ] Select "German Default" template
- [ ] Select a channel
- [ ] Set day and time
- [ ] Click "Create Schedule"
- [ ] Verify schedule appears in table
- [ ] Verify "Template" column shows "German Default"

### 5. Test UTC Hint
- [ ] Check "Create Territory Defense Schedule" section
- [ ] Verify UTC time hint reads:
  "Territory times in Star Trek Fleet Command are shown in UTC. Please enter the time in UTC to match the in-game schedule. Discord will automatically show the timestamp in each user's local timezone."
- [ ] Verify current UTC time displays and updates

### 6. Test Message Sending (Integration Test)
- [ ] Create a test schedule set to trigger in 2 minutes
- [ ] Wait for the schedule to trigger
- [ ] Verify message is sent to Discord channel
- [ ] For English template, verify message format:
  ```
  **🛸 Territory Defense Notification: [Territory]**
  
  @role
  
  A Territory Defense is scheduled for **[timestamp]** ([relative]).
  
  — Transmission complete.
  ```
- [ ] For German template, verify message format:
  ```
  **🛸 Benachrichtigung zur Gebietsverteidigung: [Territory]**
  
  @role
  
  Eine Gebietsverteidigung ist geplant für **[timestamp]** ([relative]).
  
  — Übertragung beendet.
  ```

### 7. Test Backward Compatibility
- [ ] Existing schedules without template_id should work
- [ ] They should show "Default" in the Template column
- [ ] They should send English messages

### 8. Test Static File Serving
- [ ] Access http://[your-domain]/static/favicon.svg directly
- [ ] Verify SVG displays correctly
- [ ] Verify no 404 errors in browser console

## Expected Results

All tests should pass. If any fail:
1. Check application logs
2. Verify migration completed successfully
3. Check database contains templates
4. Verify static files directory is mounted correctly

## Performance Notes

- Template lookup is done once per schedule execution
- Minimal overhead added to schedule processing
- Static files served efficiently by FastAPI

## Security Notes

- No new security vulnerabilities introduced
- Templates are stored in database (not user input directly)
- Static file serving is restricted to /static/ directory
- No XSS risk as templates are pre-defined
