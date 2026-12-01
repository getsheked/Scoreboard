import threading

from scores import dataLoop, getScores
from display import initMatrix


def main():

    matrix = initMatrix()
    stop_event = threading.Event()

    data_thread = threading.Thread(
        target=dataLoop,
        args=(stop_event, 10),
        daemon=True
    )

    data_thread.start()

    try:
        while not stop_event.is_set():

            scores = getScores()

            today = scores["today"]
            upcoming = scores["upcoming"]
            previous = scores["previous"]

            # Your display functions go here

            stop_event.wait(0.1)

    except KeyboardInterrupt:
        print("Shutting down")

    finally:
        stop_event.set()
        matrix.Clear()


if __name__ == "__main__":
    main()