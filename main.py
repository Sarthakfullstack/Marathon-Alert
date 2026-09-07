import argparse
import sys
from notifier import notifier


def main():
    parser = argparse.ArgumentParser(description="LectureBreakGuard - Marathon Lecture Break Monitor")
    parser.add_argument("--test-phone", action="store_true", help="Send a test phone notification via ntfy.sh and exit")
    parser.add_argument("--test-pc", action="store_true", help="Play the PC alert chime & voice announcement and exit")
    args = parser.parse_args()

    if args.test_phone:
        print("Sending test notification to phone...")
        success = notifier.test_phone_alert()
        print("Result:", "Success" if success else "Failed")
        sys.exit(0)

    if args.test_pc:
        print("Playing PC alert chime and speech...")
        notifier.play_pc_chime()
        notifier.speak_tts("Teacher is back! Break ended.")
        import time
        time.sleep(2)
        sys.exit(0)

    # Launch GUI
    from gui import run_app
    run_app()


if __name__ == "__main__":
    main()
