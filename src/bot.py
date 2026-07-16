"""
Seven of Nine Discord bot.
"""

import logging
from typing import Optional

import discord
from discord import app_commands
from discord.ext import commands
from sqlalchemy import delete, func, select

from src.config import DATABASE_URL, SYNC_SLASH_COMMANDS
from src.database import (
    AllianceBinding,
    Schedule,
    ensure_default_templates,
    get_engine,
    get_session_maker,
    get_template_by_language,
    init_db,
    utc_now,
)
from src.sync import sync_alliance, sync_guild_alliances

logger = logging.getLogger(__name__)


def _has_manage_guild(interaction: discord.Interaction) -> bool:
    perms = getattr(interaction.user, "guild_permissions", None)
    return bool(perms and perms.manage_guild)


async def _deny_if_no_permission(interaction: discord.Interaction) -> bool:
    """Return True if the user was denied (caller should stop)."""
    if interaction.guild is None:
        await interaction.response.send_message(
            "This command can only be used in a server.", ephemeral=True
        )
        return True
    if not _has_manage_guild(interaction):
        await interaction.response.send_message(
            "You need the **Manage Server** permission to use this command.",
            ephemeral=True,
        )
        return True
    return False


def _format_sync_summary(summary: dict) -> str:
    lines = [
        f"**{summary['tag']}** on server **{summary['server']}** ({summary['region']})",
        f"Territories: **{summary['total']}** "
        f"(+{summary['added']} ~{summary['updated']} -{summary['removed']})",
    ]
    if summary.get("skipped"):
        lines.append(f"Skipped (no schedule meta): {summary['skipped']}")
    for t in summary.get("territories", [])[:25]:
        tier = f"T{t['tier']}" if t.get("tier") is not None else "T?"
        lines.append(f"• {tier} **{t['name']}** — {t.get('day') or '???'} {t.get('time') or '??:??'} UTC")
    if len(summary.get("territories", [])) > 25:
        lines.append(f"…and {len(summary['territories']) - 25} more")
    return "\n".join(lines)


class SevenOfNineBot(commands.Bot):
    """Seven of Nine Discord bot for territory defense reminders."""

    def __init__(self):
        intents = discord.Intents.default()
        intents.message_content = True
        intents.members = True
        intents.guilds = True

        super().__init__(
            command_prefix="7of9!",
            intents=intents,
            help_command=None,
        )

    async def setup_hook(self):
        """Called when the bot is setting up."""
        engine = get_engine(DATABASE_URL)
        await init_db(engine)
        SessionLocal = get_session_maker(engine)
        async with SessionLocal() as session:
            await ensure_default_templates(session)
        await engine.dispose()

        @self.tree.command(name="info", description="Get information about Seven of Nine")
        async def info_command(interaction: discord.Interaction):
            embed = discord.Embed(
                title="🛸 Seven of Nine — Territory Defense Scheduler",
                description="Resistance is futile. Efficiency is paramount.",
                color=discord.Color.blue(),
            )
            embed.add_field(
                name="Purpose",
                value=(
                    "Automatically fetches alliance territories and schedules "
                    "weekly defense reminders for Star Trek Fleet Command."
                ),
                inline=False,
            )
            embed.add_field(
                name="Commands",
                value=(
                    "`/config` — add or update an alliance\n"
                    "`/remove` — remove an alliance\n"
                    "`/alliances` — list configured alliances\n"
                    "`/sync` — refresh territories now\n"
                    "`/info` — this message"
                ),
                inline=False,
            )
            embed.add_field(
                name="Sync",
                value="Territories refresh daily, and immediately on `/config` or `/sync`.",
                inline=False,
            )
            embed.set_footer(text="Seven of Nine, Tertiary Adjunct of Unimatrix 01")
            await interaction.response.send_message(embed=embed, ephemeral=True)

        @self.tree.command(
            name="config",
            description="Add or update an alliance territory defense config",
        )
        @app_commands.describe(
            server="STFC server number",
            tag="Alliance tag (e.g. DTB)",
            region="Game region",
            channel="Channel for this alliance's reminders",
            role="Role to mention",
            early_notice="Minutes before defense to send the reminder",
            template="Message language",
        )
        @app_commands.choices(
            region=[
                app_commands.Choice(name="US", value="US"),
                app_commands.Choice(name="EU", value="EU"),
                app_commands.Choice(name="APAC", value="APAC"),
            ],
            early_notice=[
                app_commands.Choice(name="At defense time", value=0),
                app_commands.Choice(name="5 minutes early", value=5),
                app_commands.Choice(name="10 minutes early", value=10),
            ],
            template=[
                app_commands.Choice(name="English", value="English"),
                app_commands.Choice(name="German", value="German"),
            ],
        )
        async def config_command(
            interaction: discord.Interaction,
            server: app_commands.Range[int, 1, 9999],
            tag: str,
            region: app_commands.Choice[str],
            channel: discord.TextChannel,
            role: discord.Role,
            early_notice: app_commands.Choice[int],
            template: app_commands.Choice[str],
        ):
            if await _deny_if_no_permission(interaction):
                return

            await interaction.response.defer(ephemeral=True)
            tag_u = tag.strip().upper()
            if not tag_u:
                await interaction.followup.send("Tag cannot be empty.", ephemeral=True)
                return

            engine = get_engine(DATABASE_URL)
            SessionLocal = get_session_maker(engine)
            try:
                async with SessionLocal() as session:
                    tmpl = await get_template_by_language(session, template.value)
                    if not tmpl:
                        await interaction.followup.send(
                            "Message templates are not initialized. Restart the bot.",
                            ephemeral=True,
                        )
                        return

                    result = await session.execute(
                        select(AllianceBinding).where(
                            AllianceBinding.guild_id == interaction.guild_id,
                            AllianceBinding.server == int(server),
                            AllianceBinding.tag == tag_u,
                        )
                    )
                    binding = result.scalar_one_or_none()
                    created = binding is None
                    if binding is None:
                        binding = AllianceBinding(
                            guild_id=interaction.guild_id,
                            server=int(server),
                            tag=tag_u,
                            region=region.value,
                            channel_id=channel.id,
                            role_id=role.id,
                            template_id=tmpl.id,
                            advance_notice_minutes=int(early_notice.value),
                        )
                        session.add(binding)
                    else:
                        binding.region = region.value
                        binding.channel_id = channel.id
                        binding.role_id = role.id
                        binding.template_id = tmpl.id
                        binding.advance_notice_minutes = int(early_notice.value)
                        binding.updated_at = utc_now()

                    await session.commit()
                    await session.refresh(binding)
                    summary = await sync_alliance(session, binding)
            except Exception as e:
                logger.error("Config/sync failed: %s", e, exc_info=True)
                await interaction.followup.send(
                    f"Config saved, but sync failed: `{e}`", ephemeral=True
                )
                return
            finally:
                await engine.dispose()

            action = "Configured" if created else "Updated"
            if summary["total"] == 0:
                msg = (
                    f"{action} **{tag_u}** on server **{server}** → {channel.mention}\n"
                    f"No territories found for this server/tag. "
                    f"Check the values, or wait until the alliance holds territory."
                )
            else:
                msg = f"{action}.\n{_format_sync_summary(summary)}"
            await interaction.followup.send(msg, ephemeral=True)

        @self.tree.command(name="remove", description="Remove an alliance from this server")
        @app_commands.describe(server="STFC server number", tag="Alliance tag")
        async def remove_command(
            interaction: discord.Interaction,
            server: app_commands.Range[int, 1, 9999],
            tag: str,
        ):
            if await _deny_if_no_permission(interaction):
                return

            tag_u = tag.strip().upper()
            engine = get_engine(DATABASE_URL)
            SessionLocal = get_session_maker(engine)
            try:
                async with SessionLocal() as session:
                    result = await session.execute(
                        select(AllianceBinding).where(
                            AllianceBinding.guild_id == interaction.guild_id,
                            AllianceBinding.server == int(server),
                            AllianceBinding.tag == tag_u,
                        )
                    )
                    binding = result.scalar_one_or_none()
                    if not binding:
                        await interaction.response.send_message(
                            f"No alliance **{tag_u}** on server **{server}** is configured here.",
                            ephemeral=True,
                        )
                        return

                    await session.execute(
                        delete(Schedule).where(Schedule.alliance_id == binding.id)
                    )
                    await session.delete(binding)
                    await session.commit()
            finally:
                await engine.dispose()

            await interaction.response.send_message(
                f"Removed **{tag_u}** (server **{server}**) and its schedules.",
                ephemeral=True,
            )

        @self.tree.command(name="alliances", description="List configured alliances")
        async def alliances_command(interaction: discord.Interaction):
            if interaction.guild is None:
                await interaction.response.send_message(
                    "This command can only be used in a server.", ephemeral=True
                )
                return

            engine = get_engine(DATABASE_URL)
            SessionLocal = get_session_maker(engine)
            try:
                async with SessionLocal() as session:
                    result = await session.execute(
                        select(AllianceBinding)
                        .where(AllianceBinding.guild_id == interaction.guild_id)
                        .order_by(AllianceBinding.server, AllianceBinding.tag)
                    )
                    bindings = list(result.scalars().all())
                    if not bindings:
                        await interaction.response.send_message(
                            "No alliances configured. Use `/config` to add one.",
                            ephemeral=True,
                        )
                        return

                    lines = []
                    for b in bindings:
                        count_result = await session.execute(
                            select(func.count())
                            .select_from(Schedule)
                            .where(Schedule.alliance_id == b.id)
                        )
                        count = count_result.scalar_one()
                        lines.append(
                            f"• **{b.tag}** server **{b.server}** ({b.region}) → "
                            f"<#{b.channel_id}> <@&{b.role_id}> — "
                            f"{b.advance_notice_minutes}m early, "
                            f"{count} territor{'y' if count == 1 else 'ies'}"
                        )
            finally:
                await engine.dispose()

            embed = discord.Embed(
                title="Configured Alliances",
                description="\n".join(lines),
                color=discord.Color.blue(),
            )
            await interaction.response.send_message(embed=embed, ephemeral=True)

        @self.tree.command(name="sync", description="Refresh territory schedules now")
        @app_commands.describe(
            server="Optional: only sync this STFC server",
            tag="Optional: only sync this alliance tag",
        )
        async def sync_command(
            interaction: discord.Interaction,
            server: Optional[app_commands.Range[int, 1, 9999]] = None,
            tag: Optional[str] = None,
        ):
            if await _deny_if_no_permission(interaction):
                return

            await interaction.response.defer(ephemeral=True)
            tag_u = tag.strip().upper() if tag else None
            try:
                summaries = await sync_guild_alliances(
                    interaction.guild_id,
                    server=int(server) if server is not None else None,
                    tag=tag_u,
                )
            except Exception as e:
                logger.error("Manual sync failed: %s", e, exc_info=True)
                await interaction.followup.send(f"Sync failed: `{e}`", ephemeral=True)
                return

            if not summaries:
                await interaction.followup.send(
                    "No matching alliances to sync.", ephemeral=True
                )
                return

            parts = [_format_sync_summary(s) for s in summaries]
            await interaction.followup.send("\n\n".join(parts), ephemeral=True)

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
        message_content: Optional[str] = None,
    ) -> bool:
        """Send a territory defense reminder."""
        try:
            channel = self.get_channel(channel_id)
            if not channel:
                logger.error(f"Channel {channel_id} not found")
                return False

            role_mention = f"<@&{role_id}>" if role_id else "@everyone"

            if message_content:
                message = message_content.format(
                    system_name=territory_name,
                    role_mention=role_mention,
                    timestamp=timestamp,
                )
            else:
                message = (
                    f"**🛸 Territory Defense Notification: {territory_name}**\n\n"
                    f"{role_mention}\n\n"
                    f"A Territory Defense is scheduled for **<t:{timestamp}:F>** (<t:{timestamp}:R>).\n\n"
                    f"— Transmission complete."
                )

            sent_message = await channel.send(message)

            if isinstance(channel, discord.TextChannel) and channel.is_news():
                try:
                    await sent_message.publish()
                    logger.info(f"Published message in announcement channel {channel_id}")
                except discord.Forbidden:
                    logger.warning(
                        f"Cannot publish message in channel {channel_id} - missing permissions"
                    )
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
