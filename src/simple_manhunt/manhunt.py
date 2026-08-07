"""
SimpleManhunt — Endstone Plugin
One Runner, all other players are Hunters with tracking compasses.
"""

from endstone.plugin import Plugin
from endstone.command import CommandSender
from endstone import ColorFormat, Player
from endstone.event import (
    event_handler,
    PlayerDeathEvent,
    PlayerRespawnEvent,
)
from endstone.inventory import ItemStack


class SimpleManhuntPlugin(Plugin):
    api_version = "0.11"
    name = "simple_manhunt"
    description = "A simple Manhunt mini-game — Hunters track the Runner with compasses"

    # ── Commands ──────────────────────────────────────────────────────
    commands = {
        "manhunt": {
            "description": "Manhunt game management",
            "usages": [
                "/manhunt setrunner <player_name: str>",
                "/manhunt start",
                "/manhunt stop",
            ],
            "permissions": ["manhunt.admin"],
        }
    }

    permissions = {
        "manhunt.admin": {
            "description": "Allows access to all manhunt commands",
            "default": "op",
        }
    }

    # ── Init ──────────────────────────────────────────────────────────
    def __init__(self):
        super().__init__()
        self.game_active = False
        self.runner_name: str | None = None

        # Tracking tasks
        self._tracking_task = None
        self._actionbar_tick = 0  # counter inside the tracking loop

        # Runner's last-known position per dimension  {dim_name: (x, y, z)}
        self._runner_last_pos: dict[str, tuple[int, int, int]] = {}

        # Original world spawn saved before game start
        self._original_spawn: tuple[int, int, int] | None = None

    # ── Lifecycle ─────────────────────────────────────────────────────
    def on_enable(self) -> None:
        self.register_events(self)
        self.logger.info(f"{ColorFormat.GREEN}SimpleManhunt enabled!{ColorFormat.RESET}")

    def on_disable(self) -> None:
        if self.game_active:
            self._stop_game(silent=True)

    # ── Command router ────────────────────────────────────────────────
    def on_command(self, sender: CommandSender, command, args: list[str]) -> bool:
        if command.name != "manhunt":
            return False

        if not args:
            sender.send_message(f"{ColorFormat.YELLOW}Usage: /manhunt <setrunner|start|stop>{ColorFormat.RESET}")
            return True

        sub = args[0].lower()

        if sub == "setrunner":
            return self._cmd_setrunner(sender, args)
        elif sub == "start":
            return self._cmd_start(sender)
        elif sub == "stop":
            return self._cmd_stop(sender)
        else:
            sender.send_message(f"{ColorFormat.RED}Unknown sub-command: {sub}{ColorFormat.RESET}")
            return True

    # ── /manhunt setrunner <player_name> ─────────────────────────────
    def _cmd_setrunner(self, sender: CommandSender, args: list[str]) -> bool:
        if len(args) < 2:
            sender.send_message(f"{ColorFormat.RED}Usage: /manhunt setrunner <player_name>{ColorFormat.RESET}")
            return True

        target_name = args[1]
        target = self.server.get_player(target_name)
        if not target:
            sender.send_message(f"{ColorFormat.RED}Player '{target_name}' not found!{ColorFormat.RESET}")
            return True

        self.runner_name = target.name
        sender.send_message(
            f"{ColorFormat.GREEN}Runner set to {ColorFormat.AQUA}{target.name}{ColorFormat.RESET}"
        )
        return True

    # ── /manhunt start ────────────────────────────────────────────────
    def _cmd_start(self, sender: CommandSender) -> bool:
        if self.game_active:
            sender.send_message(f"{ColorFormat.RED}A game is already running! Use /manhunt stop first.{ColorFormat.RESET}")
            return True

        if not self.runner_name:
            sender.send_message(f"{ColorFormat.RED}Set a runner first with /manhunt setrunner <player>{ColorFormat.RESET}")
            return True

        runner = self.server.get_player(self.runner_name)
        if not runner:
            sender.send_message(f"{ColorFormat.RED}Runner '{self.runner_name}' is not online!{ColorFormat.RESET}")
            return True

        self._start_game(runner)
        return True

    # ── /manhunt stop ─────────────────────────────────────────────────
    def _cmd_stop(self, sender: CommandSender) -> bool:
        if not self.game_active:
            sender.send_message(f"{ColorFormat.YELLOW}No game is currently running.{ColorFormat.RESET}")
            return True
        self._stop_game()
        sender.send_message(f"{ColorFormat.GREEN}Manhunt stopped.{ColorFormat.RESET}")
        return True

    # ── Game start / stop ─────────────────────────────────────────────
    def _start_game(self, runner: Player) -> None:
        self.game_active = True
        self._runner_last_pos.clear()
        self._actionbar_tick = 0

        # Endstone does not expose the world-spawn location directly; use the
        # runner's starting position so the temporary compass target can be restored.
        spawn = runner.location
        self._original_spawn = (int(spawn.x), int(spawn.y), int(spawn.z))

        # Heal everyone and hand out compasses to hunters
        for player in self.server.online_players:
            try:
                player.health = player.max_health
                self.server.dispatch_command(
                    self.server.command_sender,
                    f'effect "{player.name}" saturation 1 255 true',
                )
            except Exception:
                pass

            if player.name != runner.name:
                self._give_compass(player)

        # Start the tracking loop (every 20 ticks = 1 second)
        self._tracking_task = self.server.scheduler.run_task(
            self, self._tracking_tick, delay=0, period=20
        )

        self.server.broadcast_message(
            f"{ColorFormat.GOLD}{ColorFormat.BOLD}══════════════════════════════{ColorFormat.RESET}"
        )
        self.server.broadcast_message(
            f"{ColorFormat.GREEN}{ColorFormat.BOLD}  MANHUNT HAS BEGUN!{ColorFormat.RESET}"
        )
        self.server.broadcast_message(
            f"{ColorFormat.YELLOW}  Runner: {ColorFormat.AQUA}{runner.name}{ColorFormat.RESET}"
        )
        self.server.broadcast_message(
            f"{ColorFormat.GOLD}{ColorFormat.BOLD}══════════════════════════════{ColorFormat.RESET}"
        )

    def _stop_game(self, silent: bool = False) -> None:
        self.game_active = False

        # Cancel tracking task
        if self._tracking_task:
            try:
                self._tracking_task.cancel()
            except Exception:
                pass
            self._tracking_task = None

        # Restore original world spawn
        if self._original_spawn:
            try:
                ox, oy, oz = self._original_spawn
                self.server.dispatch_command(
                    self.server.command_sender,
                    f"setworldspawn {ox} {oy} {oz}",
                )
            except Exception:
                pass
            self._original_spawn = None

        self._runner_last_pos.clear()
        self.runner_name = None

        if not silent:
            self.server.broadcast_message(
                f"{ColorFormat.YELLOW}Manhunt has been stopped. World spawn restored.{ColorFormat.RESET}"
            )

    # ── Tracking loop (runs every 1 second / 20 ticks) ────────────────
    def _tracking_tick(self) -> None:
        if not self.game_active:
            return

        try:
            runner = self.server.get_player(self.runner_name) if self.runner_name else None
            if not runner:
                return

            # Record runner's position for cross-dimension fallback
            try:
                rloc = runner.location
                dim_name = self._safe_dim_name(runner)
                self._runner_last_pos[dim_name] = (
                    int(rloc.x), int(rloc.y), int(rloc.z)
                )
            except Exception:
                pass

            # Update compass target for every hunter holding a compass
            for player in self.server.online_players:
                if player.name == self.runner_name:
                    continue
                try:
                    self._update_compass_for(player, runner)
                except Exception:
                    pass

            # Action-bar feedback to the Runner every 5 seconds (every 5th tick of this loop)
            self._actionbar_tick += 1
            if self._actionbar_tick >= 5:
                self._actionbar_tick = 0
                try:
                    runner.send_tip("§cYou are being tracked!")
                except Exception:
                    pass

        except Exception:
            pass  # Never crash the scheduler

    def _update_compass_for(self, hunter: Player, runner: Player) -> None:
        """Set the world spawn (compass target) based on the Runner's position."""
        # Check if the hunter is holding a compass in their main hand
        try:
            held = hunter.inventory.item_in_main_hand
            if not held or "compass" not in str(held.type).lower():
                return
        except Exception:
            return

        hunter_dim = self._safe_dim_name(hunter)
        runner_dim = self._safe_dim_name(runner)

        if hunter_dim == runner_dim:
            # Same dimension — point directly to the runner
            rloc = runner.location
            tx, ty, tz = int(rloc.x), int(rloc.y), int(rloc.z)
        else:
            # Different dimension — use runner's last known position in the
            # hunter's dimension, or fall back to the original world spawn
            last = self._runner_last_pos.get(hunter_dim)
            if last:
                tx, ty, tz = last
            elif self._original_spawn:
                tx, ty, tz = self._original_spawn
            else:
                return  # nothing sensible to point at

        # Update the world spawn so the compass needle moves
        self.server.dispatch_command(
            self.server.command_sender,
            f"setworldspawn {tx} {ty} {tz}",
        )

    # ── Events ────────────────────────────────────────────────────────
    @event_handler
    def on_player_death(self, event: PlayerDeathEvent) -> None:
        if not self.game_active:
            return

        try:
            dead = event.player
            if dead.name == self.runner_name:
                self.server.broadcast_message(
                    f"{ColorFormat.RED}{ColorFormat.BOLD}══════════════════════════════{ColorFormat.RESET}"
                )
                self.server.broadcast_message(
                    f"{ColorFormat.GREEN}{ColorFormat.BOLD}  HUNTERS WIN!{ColorFormat.RESET}"
                )
                self.server.broadcast_message(
                    f"{ColorFormat.YELLOW}  The Runner {ColorFormat.AQUA}{dead.name}{ColorFormat.YELLOW} has been eliminated!{ColorFormat.RESET}"
                )
                self.server.broadcast_message(
                    f"{ColorFormat.RED}{ColorFormat.BOLD}══════════════════════════════{ColorFormat.RESET}"
                )
                self._stop_game(silent=True)
        except Exception:
            pass

    @event_handler
    def on_player_respawn(self, event: PlayerRespawnEvent) -> None:
        if not self.game_active:
            return

        try:
            player = event.player
            # If a Hunter respawns, give them a compass after a short delay
            # (inventory isn't fully ready in the respawn event itself)
            if player.name != self.runner_name:
                self.server.scheduler.run_task(
                    self,
                    lambda p=player: self._give_compass(p),
                    delay=5,
                )
        except Exception:
            pass

    # ── Helpers ────────────────────────────────────────────────────────
    def _give_compass(self, player: Player) -> None:
        """Give a compass to the player."""
        try:
            player.inventory.add_item(ItemStack("minecraft:compass", 1))
            player.send_message(
                f"{ColorFormat.GREEN}You received a tracking compass!{ColorFormat.RESET}"
            )
        except Exception as e:
            self.logger.warning(f"Could not give compass to {player.name}: {e}")

    @staticmethod
    def _safe_dim_name(player: Player) -> str:
        """Safely extract a normalized dimension name."""
        try:
            name = str(player.dimension.name).lower()
            if ":" in name:
                name = name.split(":")[-1]
            return name
        except Exception:
            return "overworld"
