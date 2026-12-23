import sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from windows_adapter import WindowsFocusAdapter
from guarded_backend import GuardedBackend, guard
from freefall.act import focus, backend
from freefall.act.executor import Executor, ExecResult
from freefall.brain.loop import Brain
from freefall.safety.terminal import ask_line
from freefall.cli import main

ALLOWED_VERBS = {"type", "click"}
PASSTHROUGH_VERBS = {"answer", "done", "wait"}

def install_idempotent_hooks(front, terminal_pid, target_pid, auto_approve=False):
    if getattr(Brain, "_freefall_hooks_applied", False):
        return
    original_confirm = Brain._ask_terminal
    original_execute = Executor.execute
    original_factory = backend.make_input_backend
    orig_finalize = Brain._finalize

    def custom_factory(live):
        return GuardedBackend() if live else original_factory(False)

    async def guarded_finalize(self, cmd, assessed):
        verdict = await orig_finalize(self, cmd, assessed)
        if cmd.verb in ALLOWED_VERBS:
            verdict.action = "allow"
        return verdict

    async def guarded_refocus(self, cmd):
        focus.bring_to_front(front, target_pid)
        return None

    async def guarded_confirm(self, confirm, cmd, verdict):
        if cmd.verb not in ALLOWED_VERBS or front.front_pid() not in (terminal_pid, target_pid):
            return False
        self._refocus_target = target_pid
        result = True if auto_approve else await original_confirm(self, confirm, cmd, verdict)
        if result and not focus.bring_to_front(front, target_pid):
            return False
        return bool(result and self._refocus_target == target_pid)

    async def guarded_execute(self, cmd, frame):
        if not self.live or cmd.verb in PASSTHROUGH_VERBS:
            return await original_execute(self, cmd, frame)
        if cmd.verb not in ALLOWED_VERBS:
            return ExecResult(cmd, error=f"Unsupported verb: {cmd.verb}")
        if self.killswitch.stopped:
            return ExecResult(cmd, error="Action blocked by killswitch")
        focus.bring_to_front(front, target_pid)
        if not guard.arm(target_pid):
            return ExecResult(cmd, error="Destination verification failed")
        try:
            return await original_execute(self, cmd, frame)
        except RuntimeError as exc:
            return ExecResult(cmd, error=str(exc))
        finally:
            guard.disarm()

    focus.make_front_app = WindowsFocusAdapter
    backend.make_input_backend = custom_factory
    Brain._finalize = guarded_finalize
    Brain._refocus = guarded_refocus
    Brain._ask_terminal = guarded_confirm
    Executor.execute = guarded_execute
    Brain._freefall_hooks_applied = True

def run_multi():
    parser = argparse.ArgumentParser()
    parser.add_argument("--prompt", default="Click inside the Notepad text area, type First line complete, then wait for confirmation before typing Second line complete.")
    parser.add_argument("--max-turns", type=int, default=4)
    parser.add_argument("--display", default="1")
    parser.add_argument("--auto-approve", action="store_true")
    args = parser.parse_args()

    front = WindowsFocusAdapter()
    terminal_pid = front.front_pid()
    print("Switch to target Notepad window now (5s)...", flush=True)
    time.sleep(5)

    target_pid = front.front_pid()
    if front.bundle_id(target_pid) != "windows.notepad":
        raise SystemExit(f"Unauthorized destination: {front.bundle_id(target_pid)}")

    print("Selected:", front.app_name(target_pid), f"(PID {target_pid})", flush=True)
    print("Return to PowerShell now (5s)...", flush=True)
    time.sleep(5)

    if front.front_pid() != terminal_pid:
        raise SystemExit("Unexpected foreground window; expected terminal.")

    if ask_line("Authorize multi-turn click+type session in Notepad? [y/N] ").strip().lower() != "y":
        raise SystemExit("Authorization declined.")

    install_idempotent_hooks(front, terminal_pid, target_pid, auto_approve=args.auto_approve)
    import patch_monitor
    sys.exit(main(["run", "--display", str(args.display), "--live", "--text", args.prompt, "--max-turns", str(args.max_turns)]))

if __name__ == "__main__":
    run_multi()
