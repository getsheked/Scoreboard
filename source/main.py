
import threading
import time

from display import (
    initMatrix,
    loadFonts,
    drawClock,
    drawGame,
    drawUpcoming
)

from scores import dataLoop, getScores


def main():
    matrix = initMatrix()
    fonts = loadFonts()
    canvas = matrix.CreateFrameCanvas()

    stop_event = threading.Event()

    data_thread = threading.Thread(
        target=dataLoop,
        args=(stop_event, 10),
        daemon=True
    )

    data_thread.start()

    screen_index = 0
    last_rotation = time.monotonic()
    rotation_interval = 5

    try:
        while not stop_event.is_set():

            scores = getScores()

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

            # Rotate screens every 5 seconds
            if time.monotonic() - last_rotation >= rotation_interval:
                screen_index += 1
                last_rotation = time.monotonic()

            screen_index %= len(screens)

            screen_type, game = screens[screen_index]

            # Clear the offscreen canvas
            canvas.Clear()

            # Draw the selected screen
            if screen_type == "clock":
                drawClock(canvas, fonts)

            elif screen_type == "game":
                drawGame(canvas, fonts, game)

            elif screen_type == "upcoming":
                drawUpcoming(canvas, fonts, game)

            # Send the canvas to the physical display
            canvas = matrix.SwapOnVSync(canvas)

            stop_event.wait(0.1)

    except KeyboardInterrupt:
        print("Shutting down")

    finally:
        stop_event.set()
        data_thread.join(timeout=2)
        matrix.Clear()


if __name__ == "__main__":
    main()

