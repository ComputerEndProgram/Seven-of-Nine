Your task is to use the code in message-scheduler-old for reference. Use it to create a new bot that only allows adding schedules via the admin panel. You could do that by using the old discord bot code but remove the /commmands and all other commands except /info, where it provides the dashboard link.

The Bot is named after the Star Trek Voyager Character named Seven of Nine, the (Ex-) Borg. therefore, we should keep the dahsboard and everything simple, and blunt.
The panel should show the available guilds (which are only the ones where the Bot is a member AND the user who authorized with oauth2 has the Manage Server Permission).

The Bot will be used only for sending reminders for Star Trek Fleet Command (Game) Alliance Territory takeovers. they are always every 7 days on a specific day and a specific time. There should be presets available, like the example has. A preset would be (only within the ""):

"**🛸 Territory Defense Notification: [System Name]**

<@&[RoleID]>

A Territory Defense is scheduled for **[Timestamp, example: <t:1763564400:t>]**.

— Transmission complete."

The System Name will be set via the admin panel, there should be a preset list, which can be edited easily from the bot code, maybe use a json file.

The role ID will be configured in a Tab e.g. "Configuration", similar to the example.
The day should be selected using a simple dropdown list, Monday to Sunday.
Time will be selected by a 24hr selector, however, we must be careful, because there users that schedule remindes are from different timezones. Maybe the standard timezone is UTC, and the panel recognizes the users timezone using the browser for example. The timestamp is updating automatically to the users timezone within the discord app.

Within the discord app, ensure that the bot publishes the message if it is sent in an announcement channel.

Ensure compatibility with reverse proxy (Caddy), that the app is ONE, and not bot and dashbaord separate/option as in the example. Ensure that buttons work, i often have CSP issues. And the main goal: Keep it simple.

For documentation, Screenshots are not needed, text only is sufficient. Create a simple README that contains all steps necessary for bringing the app alive.