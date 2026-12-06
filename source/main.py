
import threading
import time

from display import (
    initMatrix,
    loadFonts,
    drawClock,
    drawGame,
    drawUpcoming,
    drawStandings
)

from scores import dataLoop, getScores
from settings import refreshSettings, standingsRotationSettings
from standings import standingsLoop, getStandings


def main():
    matrix = initMatrix()
    fonts = loadFonts()
    canvas = matrix.CreateFrameCanvas()

    stop_event = threading.Event()

    # Load refresh settings
    scores_interval, display_interval, rotation_interval = (
        refreshSettings()
    )

    standings_rotation = standingsRotationSettings()

    # Scores update thread
    data_thread = threading.Thread(
        target=dataLoop,
        args=(stop_event, scores_interval),
        daemon=True
    )

    # Standings update every 5 minutes
    standings_thread = threading.Thread(
        target=standingsLoop,
        args=(stop_event, 300),
        daemon=True
    )

    data_thread.start()
    standings_thread.start()

    screen_index = 0
    last_rotation = time.monotonic()

    try:
        while not stop_event.is_set():

            scores = getScores()
            standings = getStandings()

            today = scores["today"]
            upcoming = scores["upcoming"]
            previous = scores["previous"]

            # Build list of available screens
            screens = [("clock", None)]

            for game in today:
                screens.append(("game", game))

            for game in upcoming:
                screens.append(("upcoming", game))

            for game in previous:
                screens.append(("game", game))

            # Add standings screens
            for group in standings:

                teams = group["teams"]

                for i in range(0, len(teams), 4):

                    page = {
                        "league": group["league"],
                        "name": group["name"],
                        "teams": teams[i:i + 4]
                    }

                    screens.append(("standings", page))

            # Ensure screen index is valid
            screen_index %= len(screens)

            screen_type, data = screens[screen_index]

            # Determine rotation duration
            if screen_type == "standings":
                rotation_time = standings_rotation
            else:
                rotation_time = rotation_interval

            # Rotate screens
            now = time.monotonic()

            if now - last_rotation >= rotation_time:

                screen_index = (
                    screen_index + 1
                ) % len(screens)

                last_rotation = now

            screen_type, data = screens[screen_index]

            # Draw current screen
            canvas.Clear()

            if screen_type == "clock":
                drawClock(canvas, fonts)

            elif screen_type == "game":
                drawGame(canvas, fonts, data)

            elif screen_type == "upcoming":
                drawUpcoming(canvas, fonts, data)

            elif screen_type == "standings":
                drawStandings(canvas, fonts, data)

            canvas = matrix.SwapOnVSync(canvas)

            stop_event.wait(display_interval)

    except KeyboardInterrupt:
        print("Shutting down")

    finally:
        stop_event.set()

        data_thread.join(timeout=2)
        standings_thread.join(timeout=2)

        matrix.Clear()


if __name__ == "__main__":
    main()
