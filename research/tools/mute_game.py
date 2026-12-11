"""Mutes the running game's audio session - and nothing else on the machine.

The user works beside the tests and asked for the game to be silent when a
tool starts it ("klidně si to spusť, jen to mutni"). This sets the mute flag
of soa.exe's own session in the Windows volume mixer, which is per process:
the game keeps playing its sounds into a muted session, every other
application keeps its sound, and the flag is gone with the process. The
game's own sliders are not touched, so a game the user starts is as loud as
before.

    python mute_game.py            mute soa.exe (waits up to 30 s for its session)
    python mute_game.py --unmute

launch_game.ps1 runs this once the game is up. Needs pycaw (pip install pycaw).
"""
import sys
import time

from pycaw.pycaw import AudioUtilities


def sessions_of(name):
    return [s for s in AudioUtilities.GetAllSessions()
            if s.Process and s.Process.name().lower() == name]


def main():
    mute = '--unmute' not in sys.argv
    for _ in range(60):
        found = sessions_of('soa.exe')
        if found:
            for s in found:
                s.SimpleAudioVolume.SetMute(1 if mute else 0, None)
            print('soa.exe %s (%d session%s)' % ('muted' if mute else 'unmuted', len(found), '' if len(found) == 1 else 's'))
            return 0
        time.sleep(0.5)
    print('soa.exe has no audio session yet')
    return 1


if __name__ == '__main__':
    sys.exit(main())
