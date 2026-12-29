"""Starts all services on this computer and reads commands from the terminal."""

from launcher import Launcher


def main() -> None:
    launcher = Launcher()
    launcher.start_all()
    for name, port in launcher.ports.items():
        print(f"  {name:<10} http://localhost:{port}/docs")
    print("\n  Open the game: http://localhost:8000")
    print("  Commands: stop <service>, start <service>, status, quit\n")
    try:
        while True:
            words = input("> ").lower().split()
            if words == ["quit"]:
                break
            if words == ["status"]:
                for name, port in launcher.ports.items():
                    print(f"  {name:<10} {'on ' if launcher.is_running(name) else 'off'}  port {port}")
            elif len(words) == 2 and words[0] in ("start", "stop") and words[1] in launcher.ports:
                action = launcher.start if words[0] == "start" else launcher.stop
                print("  done" if action(words[1]) else "  nothing to do")
            elif words:
                print("  Try: stop battle, start battle, status, quit")
    except (KeyboardInterrupt, EOFError):
        pass
    finally:
        launcher.stop_all()


if __name__ == "__main__":
    main()
