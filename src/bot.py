"""
Seven of Nine Discord bot.
"""

import logging
from typing import Optional

import discord
from discord.ext import commands

from src.config import TOKEN, SYNC_SLASH_COMMANDS, BASE_URL

logger = logging.getLogger(__name__)


class SevenOfNineBot(commands.Bot):
    """Seven of Nine Discord bot for territory defense reminders."""
    
    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.guilds = True
        
        super().__init__(
            command_prefix="7of9!",  # Prefix not really used since we only have slash commands
            intents=intents,
            help_command=None,
        )
        
    async def setup_hook(self):
        """Called when the bot is setting up."""
        # Register slash commands
        @self.tree.command(name="info", description="Get information about Seven of Nine bot")
        async def info_command(interaction: discord.Interaction):
            """Display bot information and dashboard link."""
            embed = discord.Embed(
                title="🛸 Seven of Nine - Territory Defense Scheduler",
                description="Resistance is futile. Efficiency is paramount.",
                color=discord.Color.blue()
            )
            embed.add_field(
                name="Dashboard",
                value=f"Access the admin panel: {BASE_URL}",
                inline=False
            )
            embed.add_field(
                name="Purpose",
                value="This unit schedules territory defense reminders for Star Trek Fleet Command.",
                inline=False
            )
            embed.add_field(
                name="Configuration",
                value="All schedules are managed through the web dashboard. Use the link above to access it.",
                inline=False
            )
            embed.set_footer(text="Seven of Nine, Tertiary Adjunct of Unimatrix 01")
            
            await interaction.response.send_message(embed=embed, ephemeral=True)
        
        # Sync commands if enabled
        if SYNC_SLASH_COMMANDS:
            logger.info("Syncing slash commands...")
            await self.tree.sync()
            logger.info("Slash commands synced.")
    
    async def on_ready(self):
        """Called when the bot is ready."""
        logger.info(f"Bot logged in as {self.user} (ID: {self.user.id})")
        logger.info(f"Connected to {len(self.guilds)} guilds")
        
    async def on_guild_join(self, guild: discord.Guild):
        """Called when bot joins a guild."""
        logger.info(f"Joined guild: {guild.name} (ID: {guild.id})")
        
    async def on_guild_remove(self, guild: discord.Guild):
        """Called when bot leaves a guild."""
        logger.info(f"Left guild: {guild.name} (ID: {guild.id})")
        
    async def send_territory_reminder(
        self, 
        channel_id: int, 
        territory_name: str, 
        role_id: Optional[int],
        timestamp: int,
        message_content: Optional[str] = None
    ) -> bool:
        """
        Send a territory defense reminder.
        
        Args:
            channel_id: Discord channel ID
            territory_name: Name of the territory
            role_id: Role ID to mention (optional)
            timestamp: Unix timestamp for the event
            message_content: Custom message template (optional)
            
        Returns:
            True if successful, False otherwise
        """
        try:
            channel = self.get_channel(channel_id)
            if not channel:
                logger.error(f"Channel {channel_id} not found")
                return False
            
            # Build the message
            role_mention = f"<@&{role_id}>" if role_id else "@everyone"
            
            if message_content:
                # Use custom template
                message = message_content.format(
                    system_name=territory_name,
                    role_mention=role_mention,
                    timestamp=timestamp
                )
            else:
                # Use default template
                message = (
                    f"**🛸 Territory Defense Notification: {territory_name}**\n\n"
                    f"{role_mention}\n\n"
                    f"A Territory Defense is scheduled for **<t:{timestamp}:F>** (<t:{timestamp}:R>).\n\n"
                    f"— Transmission complete."
                )
            
            # Send the message
            sent_message = await channel.send(message)
            
            # If it's an announcement channel, publish the message
            if isinstance(channel, discord.TextChannel) and channel.is_news():
                try:
                    await sent_message.publish()
                    logger.info(f"Published message in announcement channel {channel_id}")
                except discord.Forbidden:
                    logger.warning(f"Cannot publish message in channel {channel_id} - missing permissions")
                except Exception as e:
                    logger.error(f"Error publishing message: {e}")
            
            logger.info(f"Sent territory reminder for {territory_name} to channel {channel_id}")
            return True
            
        except discord.Forbidden:
            logger.error(f"Missing permissions to send message to channel {channel_id}")
            return False
        except Exception as e:
            logger.error(f"Error sending territory reminder: {e}")
            return False


async def start_bot(bot: SevenOfNineBot):
    """Start the Discord bot."""
    try:
        await bot.start(TOKEN)
    except KeyboardInterrupt:
        await bot.close()
